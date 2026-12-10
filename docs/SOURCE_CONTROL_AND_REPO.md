# Source control — repo layout, Rojo pipeline, and how to refresh the source tree

Written 2026-12-09 (continuation 39) after setting up the remote and Rojo. Read this before touching
`src/`, `default.project.json` or `.rojo/`.

## What this repo is (and is not)

`galactic-force` on disk is **not** the game. It is the audit harness + ledger + evidence record:

| Path | What it holds |
|---|---|
| `REQUIREMENT_COVERAGE.csv` | 815-row implementation/verification ledger — the project's source of truth for status |
| `evidence/v###-*/EVIDENCE.md` | One folder per batch: what was measured, what failed, what is still open |
| `.goal/` | Goal text, loop state, pause marker, handoff |
| `.audit/` | Python ledger updaters and probes |
| `WORK_STATE.md` | Resume point — read this first |
| `src/` | **New**: Rojo source tree extracted from the place (scripts only) |
| `default.project.json` | Maps `src/` back onto the DataModel |

The Roblox place itself (`Playtest1`, placeId `120646942844931`, universeId `10778576038`) lives in
Roblox cloud version history, currently **place version 554**. Every `last_verified_build` value in
the ledger refers to that numbering.

**Remote:** `https://github.com/tnguyen0362/galactic-force-ledger` (private).

## Why source is extracted rather than live-synced

Rojo's normal direction is disk → Studio. To get *existing* Studio code onto disk you need to read
the DataModel, and Studio offers no scriptable file export:

- assistant-executed code is restricted to an HTTP allowlist (`HttpService request denied: domain
  127.0.0.1:8745 is not in the Assistant HTTP allowlist`), so a localhost receiver cannot be used;
- a real in-game `Script` is blocked too (`HTTP 403 (Forbidden)` — Roblox refuses local/private
  addresses from game servers).

So the pipeline is: **one manual save produces XML, and a parser does the rest.**

## Refreshing `src/` (do this after any significant Studio change)

1. In Studio: **File → Save to File As…** → `C:\Users\tnguy\gf-place\Playtest1.rbxlx`
   (`.rbxlx` = XML; `.rbxl` binary will not parse).
2. Extract:

   ```
   cd C:\Users\tnguy\galactic-force
   py .rojo\extract.py "C:\Users\tnguy\gf-place\Playtest1.rbxlx"
   ```

   `--dry-run` lists what would be written without touching disk.
3. Review with `git status` / `git diff` — the extract rewrites whole files.
4. Commit. Message convention: `Sync source tree from place v554`.

`.rojo/extract.py` maps services to directories: `ServerScriptService → src/server`,
`ReplicatedStorage → src/shared`, `ServerStorage → src/server_storage`, `StarterGui → src/startergui`,
`StarterPlayer → src/client/<StarterPlayerScripts|StarterCharacterScripts|StarterCharacter>`. Class
suffixes follow Rojo convention: `Script → .server.luau`, `LocalScript → .client.luau`,
`ModuleScript → .luau`.

## What the extraction does *not* capture

Scripts only. Instances that are not `LuaSourceContainer` — RemoteEvents, Configurations, models,
the art kit folders — are not written to disk, so `rojo build` produces a place containing scripts
and folder structure but **not a playable place**. Do not treat a `rojo build` output as a backup of
the game; the place version is the backup.

## Editing rules

- Studio remains the editing surface of record for the running game. This chat edits scripts through
  the Roblox MCP `execute_luau` with exact-string anchors and a `loadstring` compile check.
- Rojo is installed (`7.7.1`, winget `Rojo.Rojo`) for future use: `rojo build`, `rojo sourcemap`.
  The Rojo **Studio plugin is not installed**, so `rojo serve` is not live yet. Installing it enables
  disk → Studio sync; do not connect it until `src/` has been extracted at least once, or it will
  push an empty tree over the real scripts.
- Never hand-edit `src/` as the primary workflow while Studio is also editing the same scripts —
  the next extraction silently overwrites local edits. Extract, then edit, then commit, or move the
  edit into Studio.

## Secrets / hygiene

- No secrets are tracked. Local absolute paths were scrubbed from `.goal/ACTIVE_GOAL`, `.goal/LOOP.log`
  and `DECISIONS.md` before the first push (`<local>` substitution).
- `.gitignore` excludes place binaries (`*.rbxl`, `*.rbxlx`), build output, logs, `node_modules`,
  `.env`.
- `.audit/context-gc.log` was untracked (98 KB of tooling noise).

## Goal-loop state

The loop is **paused** (`.goal/PAUSE` exists). While that file exists the extension waits instead of
continuing. Loop state at pause: `active=false`, `iteration=0`, owner session `01a2309e…`.
