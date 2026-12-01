---
type: engineering
title: Studio deployment and agent bridge workflow
description: The four channels that connect the repository, a live Roblox Studio session, and an automated agent — MCP deploy, Studio-to-disk bridge, disk-to-Studio file server, and the in-game dev command bridge.
tags: [deployment, studio, mcp, bridge, tooling]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-6d4b4e707b8d60b6ccfa3425
    resource: repo://.github/workflows/openwiki-update.yml
  - id: openwiki-source-99836ad0e31d880bdd3485a9
    resource: repo://.rojo/bridge.py
  - id: openwiki-source-45ba643b63a243900e45ee64
    resource: repo://game-mirror/gf_deploy.py
  - id: openwiki-source-e5e87c8342315583d8421218
    resource: repo://game-mirror/gf-deploy-beta.py
  - id: openwiki-source-cd5fd5a13950aa679dba5254
    resource: repo://game-mirror/gf-deploy-win.py
  - id: openwiki-source-1f7a3c58bd325dd8b72f46a7
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/GFDevBridge.server.luau
  - id: openwiki-source-47db8530cf6e1e02424d840e
    resource: repo://tools/studio_inject_server.py
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Studio deployment and agent bridge workflow

Roblox has no build step here: the place is a live DataModel, and the repository holds text copies of its scripts. Everything in this page exists to move source in one direction or the other **without** a Rojo build and without dragging megabytes of Luau or binary assets through an agent's context.

## Channel overview

| Channel | Direction | Transport | Purpose |
|---|---|---|---|
| MCP deploy scripts | repo → Studio | JSON-RPC over stdio to `StudioMCP.exe` | Push mirror files, per-file compile check, optionally run a probe in Play mode |
| `.rojo/bridge.py` | Studio → repo | HTTP POST to `127.0.0.1:8745` | Receive script sources and write them into a Rojo-shaped `src/` tree |
| `tools/studio_inject_server.py` | repo → Studio | HTTP GET to `127.0.0.1:8471` | Serve large files (terrain chunks, scripts) that Studio fetches directly |
| `GFDevBridge.server.luau` | agent → game VM | Workspace attributes | Execute experiment verbs inside the true server VM |

## MCP deploy: file-by-file with compile validation

`gf-deploy-win.py` (and its macOS ancestor `gf_deploy.py`) speak the Studio MCP server protocol directly:

1. Send `initialize`, then `notifications/initialized`.
2. Call `list_roblox_studios` and take the first studio id.
3. For each file in an explicit `FILES` list, build a Luau snippet that walks the dot/slash path from `game`, creates a `ModuleScript` if the leaf is missing, assigns `target.Source`, and then runs `loadstring` on that source.
4. Read the tool result: `ok` means the file compiled; anything else prints the first 160 characters of the error.

The important property is that **every file is syntax-checked in the live engine as it lands**, so a broken deploy fails at a named file instead of surfacing as a runtime error later. The script prints a `deployed ok: N / M` summary.

Two variants exist because deploys have different risk profiles:

- `gf-deploy-beta.py` holds a curated file list (shared UI, war model, contracts, client surfaces, the server systems they depend on), applies deletions (for example `TouchControls`), and its header is explicit: **NEVER saves the place**.
- `gf_deploy.py` ships a tarball and can run a probe script in Play mode, polling console output for a marker and then stopping play. Saving is opt-in: it calls `save_place` only when `NOSAVE != 1`.

The split is deliberate: streaming source into the Edit DataModel is reversible; saving is not.

## Studio → disk: the Rojo-shaped bridge

`.rojo/bridge.py` exists because Studio cannot write files and pulling hundreds of KB of Luau through an agent is wasteful. Studio POSTs each script to the bridge, which writes it under `src/` using a fixed service map (`src/server`, `src/shared`, `src/client`, `src/server_storage`, `src/startergui`) and class-based suffixes (`.server.luau`, `.client.luau`, `.luau`).

Safety properties are explicit in the code:

- The server binds **localhost only** (`127.0.0.1`).
- If `GF_BRIDGE_TOKEN` is set, a request without the matching `X-GF-Token` header is denied with 403.
- Path segments are validated: `.`, `..`, `/`, and `\` are rejected before any filesystem write.
- Unknown services and unknown endpoints are denied.
- `/done` reports how many files were written, so a transfer has a countable completion signal.

This direction is historical/occasional: the mirror under `game-mirror/playtest1_current` is maintained as the source of truth, and `src/` is empty.

## Disk → Studio: the file server

`tools/studio_inject_server.py` serves repo files over `127.0.0.1` so Studio (whose plugin context can `HttpGet` localhost) can fetch heavy payloads directly. It exposes `/health` and `/file?path=<repo-relative>`, resolves the path against the repository root, and rejects anything that escapes the root or is not a file. The same traversal guard is the security boundary; the server is otherwise read-only.

## The two-VM problem and GFDevBridge

The Studio MCP `execute_luau` channel runs inside the Assistant plugin sandbox, which has **its own module registry**. Anything spawned there never registers in the game VM's module state — the file records the discovery concretely: MCP-spawned enemies never ticked because actor tables are per-VM. Grep is also unreliable across DataModel boundaries (the evals note that `script_grep` silently skips `ServerScriptService`).

`GFDevBridge.server.luau` solves this by living inside the game VM:

- It returns immediately unless `RunService:IsStudio()` is true, so it is inert in production.
- A 0.25-second loop reads the `GF_DevCmd` workspace attribute, clears it, splits on `|`, and dispatches a verb.
- The result is written to `GF_DevResult` as `OK|...`, `ERR|...` (truncated to 250 characters), or `BADVERB|...`.
- Commands may carry a `SEQ<n>` first argument, which is echoed in the result so a caller can correlate responses despite transport lag.

The verb set is a lab bench rather than gameplay API: `ping`, `noise` (inject a gunfire auditory event), `spawn`, `spawnring`, `boss`, `clearenemies`, `teleport`, `holdat`/`holdoff`, `healon`/`healoff`, `movepattern`, `platform`, `difficulty`, `drain`, `costprobe`, `memoryprobe`, `actorprobe`, `hitnear`, `networkown`, `unanchor`, and more. Because the bridge is a real `Script`, extending the vocabulary requires redeploying it between sessions.

## Scheduled documentation update

`.github/workflows/openwiki-update.yml` is unrelated to the game runtime: it runs daily (`0 8 * * *`) or on dispatch, installs `openwiki@0.9.0`, runs `openwiki code --update --print` with a full-history checkout (so the diff base exists), removes the transient `openwiki/.run.json`, and opens a pull request containing `openwiki/`, `AGENTS.md`, and the workflow itself. It is the mechanism that keeps this wiki refreshed after source changes.

## Practical rules

- Deploy from the mirror, never edit scripts directly in Studio if the change must persist.
- Add new files to the deploy script's `FILES` list; the scripts are explicit on purpose.
- Use `NOSAVE=1` or the beta script while iterating; only save when the owner intends to publish.
- Prefer `GFDevBridge` verbs over MCP-spawned objects when the experiment must interact with real AI or combat state.
- Treat bridge ports, tokens, and path guards as the trust boundary — they are localhost-only by design.
