---
type: architecture
title: Repository layout and source-of-truth rules
description: What each top-level directory is for, which artifacts are generated, and which copy of the game is authoritative when the mirror, staging directory, and generated data disagree.
tags: [repository, layout, mirror, tooling, provenance]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-ea70eb6c045047448e446296
    resource: repo://.gitignore
  - id: openwiki-source-99836ad0e31d880bdd3485a9
    resource: repo://.rojo/bridge.py
  - id: openwiki-source-45ba643b63a243900e45ee64
    resource: repo://game-mirror/gf_deploy.py
  - id: openwiki-source-cd5fd5a13950aa679dba5254
    resource: repo://game-mirror/gf-deploy-win.py
  - id: openwiki-source-78f70524ec9447b543e5d87f
    resource: repo://game-mirror/playtest1_current/manifest.json
  - id: openwiki-source-66c8a3bd15606818d256f55d
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Bake/Data/bfh_d00.luau
  - id: openwiki-source-9c476d85045e04241228a265
    resource: repo://geo-pipeline/export_modules.py
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Repository layout and source-of-truth rules

This repository holds one Roblox experience plus the offline pipelines that feed it. The single most important rule is that **the Roblox place mirror under `game-mirror/playtest1_current/` is the authoritative source**. Everything else either produces input for it, documents it, or records evidence about it.

## The game source

```
game-mirror/playtest1_current/
  ReplicatedStorage/GF/Shared/      shared modules: configs, remotes, types, UI kit
  ServerScriptService/GF/           server boot, mission controller, 97 services, tests
  ServerScriptService/GF/Bake/      heightfield decoder + generated terrain chunks
  ServerStorage/GF/Art/             authored rig assets stored inside the place
  StarterPlayer/                    client scripts and character animator
  ReplicatedFirst/                  pre-replication cover geometry
  manifest.json                     generated instance inventory snapshot
```

The tree mirrors the Roblox DataModel service-by-service. Of the 675 `.luau` files, only about **207 are hand-written code**; the remaining **468 are generated heightfield data modules** under `Bake/Data` (about 26 MB of base85 chunk strings, each file header saying `generated - do not edit`). Confusing the two inflates any measurement of the codebase by an order of magnitude.

`manifest.json` is a snapshot, not a source of truth. Each entry records an instance path (`ReplicatedStorage.GF.Shared.Configs.Abilities`), a class (`ModuleScript`, `LocalScript`, `Script`), the mirror file, and line/character counts. It covers 517 entries and is already stale: newer files (deploy contract, war model, weapon visuals, battlefield modules, bake data) are absent, and one entry points at a file no longer on disk. Treat it as a convenience index for locating instances, never as the file list.

## Staging and deployment

`src/` exists and is empty. It is the output root of `.rojo/bridge.py`, which receives script sources POSTed from Studio and writes them into a Rojo-compatible layout:

| Roblox service | Staging directory |
|---|---|
| `ServerScriptService` | `src/server` |
| `ReplicatedStorage` | `src/shared` |
| `StarterPlayer` | `src/client` |
| `ServerStorage` | `src/server_storage` |
| `StarterGui` | `src/startergui` |

There is no `default.project.json` and no Rojo build in the loop; the `.rojo/` directory is historical naming for a Studio→disk bridge, not an active Rojo project. The mirror-to-Studio direction is handled by the deploy scripts (`gf-deploy-win.py`, `gf-deploy-beta.py`, `gf_deploy.py`), which stream individual files into a live Edit DataModel through the Studio MCP bridge and validate each one with `loadstring`. See [[openwiki/engineering/studio-deploy.md]] for that workflow.

Because the mirror is the source of truth and the place is a separately versioned binary, the two can drift. `.gitignore` deliberately excludes place files (`*.rbxl`, `*.rbxlx`, `*.rbxm`), build output, and Python caches, so git only ever tracks text.

## Offline pipelines

| Directory | Role | Shape |
|---|---|---|
| `geo-pipeline/` | Terrain foundation acquisition, scanning, cropping, and Luau chunk export | Python scripts + `luau/` copies of the runtime decoder, `out_full/`, `out_half/`, `tilecache/` |
| `gf-art-build/` | Blender generators for the human arsenal, Ascendancy soldiers, biomes, and kit pieces | 422 files, mostly `.py` and `.blend`; `roblox/` holds the one Luau rig |
| `tools/art/` | Luau installers and data modules that place Blender output into the place | `arsenal/`, `hero/`, `kit/`, `player/`, `vegetation/` |
| `tools/verification/` | Studio MCP harness and per-feature verification runners | Python, one runner per behavior under test |
| `tools/luau_qa.py` | Static QA for the mirror | Token/regex checks plus real `luau.exe` parse |
| `battlefield-prototype/` | Earlier standalone prototype of the battlefield generator | Luau modules, Lua experiment scripts, `render.py`, `sync.py` |

The `geo-pipeline` Python code and `Bake/HeightfieldCodec.luau` share a byte-format contract; `out_full/` and `Bake/Data/` are two outputs of the same exporter at different resolutions. `gf-art-build/blender` is the producer side of the arsenal that `tools/art/arsenal/install_arsenal.luau` installs and `WeaponVisuals` consumes at runtime.

## Documentation, evidence, and ledgers

| Path | Contents |
|---|---|
| `docs/` | Design and milestone documents (hybrid procedural architecture, operation architecture, battlefield program, art/arsenal audits) plus reference renders and study material |
| `evidence/` | Archived measurement sessions (`EVIDENCE.md` per build) with the numbers and frames that justified a change |
| `.goal/` | Goal contract, method, loop state, and paste-in eval scripts (`evals/`) |
| `.audit/` | Batch audit scripts and their outputs |
| `gf-research/` | Reference research: HD2 fortress layouts, terrain grids, tactical analysis |
| Root ledgers | `REQUIREMENT_COVERAGE.csv/.md`, `BUILD_MANIFEST.md`, `DECISIONS.md`, `WORK_STATE.md`, `VISUAL_REVIEW.md`, `BACKLOG.md`, `BLOCKED.md`, `HANDOFF.md`, `PROGRESS.md`, `RETRO.md`, `SELF.md` |

Those root ledgers are operational memory, not architecture: they record what was attempted, what was measured, and what is deliberately incomplete. Several explicitly contradict each other over time (for example, `BUILD_MANIFEST.md` still says git is deliberately unused). Prefer the current source and the most recent evidence over any ledger statement about process.

## Generated and archival directories

- `Bake/Data/*.luau` — generated by `geo-pipeline/export_modules.py`; never hand-edit.
- `geo-pipeline/out_full`, `out_half`, `tilecache`, `*.npy` — generated terrain artifacts.
- `evidence/` — append-only measurement archive.
- `gf-research/` — reference material, not deployed code.
- `.github/workflows/openwiki-update.yml` — scheduled documentation update, unrelated to the game runtime.

## Where to start

- Runtime and boot: [[openwiki/architecture/runtime-topology.md]]
- Mission flow: [[openwiki/systems/mission-lifecycle.md]]
- Terrain data path: [[openwiki/systems/world-generation.md]]
- Deploying a change: [[openwiki/engineering/studio-deploy.md]]
