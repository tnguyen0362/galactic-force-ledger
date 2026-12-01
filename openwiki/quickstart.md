---
type: "Reference"
title: "Quickstart: navigating Galactic Force"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-76edabe431063dce2da763cb
    resource: repo://BUILD_MANIFEST.md
  - id: openwiki-source-9b4c459b1eb415a14340f1b7
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/DeployContract.luau
  - id: openwiki-source-14fd271a51526871c4278ce4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Main.luau
  - id: openwiki-source-9de10b7a5c983de725b232b4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Mission.luau
  - id: openwiki-source-7e0e21cc0e8bd1b841b7f990
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/ExtractionService.luau
  - id: openwiki-source-6a1fb85c2d68193ab961fbf1
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/OperationService.luau
  - id: openwiki-source-589f10db043aa8add4728c6c
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Test/CheckRunner.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Quickstart: navigating Galactic Force

**What this is:** `GALACTIC FORCE: COUNTEROFFENSIVE`, a multiplayer tactical shooter built in Roblox Luau. The documented place is `Playtest1` (placeId `120646942844931`, universeId `10778576038`). The repo also holds the Python/Blender pipelines that generate terrain foundations, weapon meshes, and architecture kits.

**Where the source lives:** `game-mirror/playtest1_current/` is the authoritative Roblox place mirror. `src/` is an empty Rojo-compatible staging directory used by a Studio→disk bridge; it is not the game. Of the 675 `.luau` files in the mirror, about 207 are hand-written and 468 are generated heightfield chunks under `Bake/Data`.

**What is authoritative when documents disagree:** current source and tests. Root ledgers (`WORK_STATE.md`, `DECISIONS.md`, `BUILD_MANIFEST.md`, etc.) are operational memory and can be stale — `BUILD_MANIFEST.md` still says git is unused, which is no longer true.

## The 30-second mental model

```
STATION (lobby, Y=760)
  pods / terminals → squad + operation choice
        │  deploy (contract: seed, difficulty, template, region)
        ▼
MISSION SERVER
  seed → foundation → terrain → biome → anchors → arrival
        │
        ▼
OBJECTIVE DAG  (Locked → Available → Active → Completed)
  capture / destroy / recover / defend / eliminate
        │
        ▼
EXTRACTION  (strict-majority vote → validated LZ → boarding)
        │
        ▼
SETTLEMENT  (payout → profile → ledger → teleport home)
```

Two execution modes are first-class: **place-split** (lobby and mission in separate places, intent crossing via `DeployContract`) and **single-place fallback** (station above the mission region, deploy by in-region teleport). A direct Studio run is a third, self-generated path.

## Invariants that hold everywhere

1. **The server decides.** Clients send intent; the server recomputes fire legality, damage, ammo, tickets, extraction, and purchases. See [[openwiki/architecture/remote-contract.md]].
2. **Config drives gameplay.** Weapons, enemies, abilities, missions, economy, and campaign data live in `ReplicatedStorage.GF.Shared.Configs` with stable ids. See [[openwiki/architecture/shared-config.md]].
3. **Workspace attributes are the cross-VM truth.** `GF_TerrainReady`, `GF_ObjectiveComplete`, `GF_ExtractionState`, `GF_ArrivalState`, `GF_WarState_*`, and `GF_NetGuard_*` are read by probes and clients because MCP-executed code cannot see module state.
4. **Seeds are provenance.** `GF_GeneratorVersion` + `GF_MissionSeed` + `GF_GeoSeed` reproduce a world; every generator stream is independent.
5. **Settlement is durable before transport.** Rewards are granted and persisted before any return teleport is attempted.
6. **Evidence over assertion.** `GF.Check` runs at boot; evals and Studio runners exist for what static checks cannot prove. See [[openwiki/engineering/verification.md]].

## Task routing

| I want to… | Read |
|---|---|
| Understand the tree and what is generated | [[openwiki/architecture/repository-layout.md]] |
| Know how a server boots and which place is which | [[openwiki/architecture/runtime-topology.md]] |
| Add or change a remote / defend an input | [[openwiki/architecture/remote-contract.md]] |
| Change balance, add a weapon/enemy/mission | [[openwiki/architecture/shared-config.md]] |
| Trace deploy → objective → extraction | [[openwiki/systems/mission-lifecycle.md]] |
| Understand the objective DAG and families | [[openwiki/systems/operation-generation.md]] |
| Work on terrain or world seeds | [[openwiki/systems/world-generation.md]] |
| Work on the battlefield plan / routing | [[openwiki/systems/battlefield-planning.md]] |
| Change shooting, damage, or downing | [[openwiki/systems/combat.md]] |
| Change enemy behavior or spawning | [[openwiki/systems/enemy-ai.md]] |
| Change extraction, rewards, or settlement | [[openwiki/systems/extraction-and-settlement.md]] |
| Change profiles, currency, augments, shop | [[openwiki/systems/progression-economy.md]] |
| Change the station, pods, squads, matchmaking | [[openwiki/systems/station-and-squads.md]] |
| Change the strategic war layer | [[openwiki/systems/galactic-war.md]] |
| Change input, camera, or HUD | [[openwiki/systems/client-runtime.md]] |
| Change menus, tokens, or components | [[openwiki/systems/ui-system.md]] |
| Change animation, VFX, audio, dressing | [[openwiki/systems/presentation.md]] |
| Produce or install art assets | [[openwiki/content/art-pipeline.md]] |
| Run checks / understand what is proven | [[openwiki/engineering/verification.md]] |
| Deploy edits into Studio | [[openwiki/engineering/studio-deploy.md]] |

## Entry points to read first

- `ServerScriptService/GF/Main.luau` — infrastructure boot: `ActiveActors`, remotes, config check, service order, station fallback.
- `ServerScriptService/GF/Mission.luau` — role gate, deploy contract, seed/region/biome chain, terrain wait, anchors, objective activation.
- `ReplicatedStorage/GF/Shared/Remotes.luau` — the channel registry.
- `ReplicatedStorage/GF/Shared/Configs/Missions.luau` — mission families and the optional objective-depth schema.
- `ServerScriptService/GF/Services/OperationService.luau` — the operation DAG.
- `ServerScriptService/GF/Test/CheckRunner.luau` — what "working" means at boot.

## Verification commands

- In Studio: `require(game.ServerScriptService.GF.Test.CheckRunner).run()`.
- Static: `python tools/luau_qa.py game-mirror/playtest1_current`.
- Paste-in evals: `.goal/evals/seed_determinism.luau`, `mission_geometry.luau`, `wire_matrix.luau`.
- Runtime runners: `tools/verification/run_*_verify.py` against a live Studio session.

## Practical cautions

- `GF_BattlefieldGen`, `GF_BakedTerrain`, and `GF_PlaceSplitLive` change which world path runs; check them before diagnosing generation bugs.
- Many "dead" values are deliberate prototype constraints (disabled monetization, placeholder audio, blockout art). The source comments usually say so.
- `luau_qa.py` and `CheckRunner` catch different classes of bugs; run both when changing config or UI.
