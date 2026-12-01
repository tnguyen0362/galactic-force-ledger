---
type: architecture
title: Runtime topology and boot sequence
description: How a Galactic Force server comes up in either place role, which invariants the boot enforces, how services are started and isolated, and why workspace attributes are the cross-VM truth channel.
tags: [boot, topology, places, streaming, attributes, services]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-14fd271a51526871c4278ce4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Main.luau
  - id: openwiki-source-9de10b7a5c983de725b232b4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Mission.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Runtime topology and boot sequence

Galactic Force runs as a Roblox place that can behave as either of two roles: an **orbital station lobby** or a **planetary mission server**. The same mirror boots both. Role is decided at runtime from three workspace attributes — `GF_PlaceSplitLive`, `GF_LobbyPlaceId`, and `GF_MissionPlaceId` — plus the actual `game.PlaceId`.

## The two boot scripts

`ServerScriptService.GF.Main` is the entry script. `ServerScriptService.GF.Mission` is the mission controller, and it *also* contains the lobby half of boot.

### Main: infrastructure first

Main establishes the contracts every other module assumes:

1. **`workspace.ActiveActors` must exist before any service places an actor.** If it is missing, nothing later works — `ArtService.place` errors and aborts the boot. Main creates the folder first.
2. **Remotes are created from the shared registry**, and the created count is printed.
3. **The config check runs immediately** (`GF.Test.CheckRunner.run()`). Failure is loud (`warn` plus every error line) but not fatal: the server continues so a config drift can be diagnosed in a running session rather than producing an empty place.
4. **Services start in an explicit order.** Dependency-bearing services (`ProfileService`, `MonetizationService`, `VitalsService`, `CombatService`, `MovementService`, `EnemyService`) start directly; optional or heavy ones are wrapped in `task.defer` + `pcall` so one failure cannot take down the rest.
5. **A station presence check fires six seconds after boot.** If no `Station` exists and this is not a mission place, Main calls `StationService.build()` again — a safety net for the boot where `Mission` errored before its own station build.
6. **`_G.GF` is published** with `EnemyService`, `PlayerService`, `State`, and `Check` for studio-side probes.

### Mission: role gate, then world

`Mission.luau` evaluates two gates at module load:

- **Lobby gate.** When `GF_PlaceSplitLive` is true and the configured mission place id differs from this place, the server is provably the lobby. Mission then starts only the lobby-facing services (`StationService`, `AppearanceService`, `SquadService` with join hooks) and **returns before generating any world**. The comment is explicit that skipping 5000 studs of terrain and thousands of vegetation instances is the entire point of the split.
- **Arrival gate.** When this server *is* the mission place and the split is live, `MissionServer` is required. `MissionServerInit` begins its arrival hold at module evaluation and watches `GF_TerrainReady`; players stay cargo above the write volume until terrain is verifiable. In the single-place configuration the legacy flow is untouched.

Everything else in Mission is the mission boot, in order: workspace attribute reset, streaming, persistence, loot/objective/boundary telemetry, deploy-contract read, timer, extraction, downed, terrain build, dressing, anchors, optional activation.

## Boot invariants worth knowing

| Invariant | Enforced where | Consequence if violated |
|---|---|---|
| `ActiveActors` folder exists | `Main` lines 7-13 | `ArtService.place` throws, boot aborts |
| Remotes exist and are registered | `RemoteService.ensureRemotes` + `CheckRunner` §13 | Handlers bind to nil |
| `GF_GeneratorVersion` is published | `Mission` line 118-119 | Same seed no longer identifies the same world |
| `GF_ReinforcementTickets` starts at 0 | `Mission` line 111 | Lobby deaths read as an active operation |
| No untagged boss residue survives boot | `Mission` line 121-129 | Stale cloud artifacts appear in non-boss missions |
| `GF_TerrainReady` before placement | `Mission` wait loop, 35 s cap | Props and anchors raycast into unfinished terrain |
| Station exists in lobby mode | `Mission` build + Main 6 s fallback | Player spawns into empty space |

## Streaming is set at the earliest possible line

`Mission` enables `workspace.StreamingEnabled` with `StreamingMinRadius = 512` and `StreamingTargetRadius = 1024`, inside a `pcall`, before the heavier boot work. The comment records the measured reason: without streaming, every client downloaded and held the entire world (3.4 GB+ in Studio). Mission-critical models are expected to replicate regardless of distance.

## Workspace attributes are the cross-VM contract

Roblox MCP `execute_luau` runs in a separate plugin module registry, so module state created there never enters the game VM. The project therefore uses **workspace attributes as the shared, readable state channel** for both diagnostics and tests: `GF_ObjectiveComplete`, `GF_ExtractionState`, `GF_MissionTimer`, `GF_TerrainReady`, `GF_Biome`, `GF_GeneratorVersion`, `GF_AmMissionPlace`, `GF_NetGuard_*`, boss flags, and anchor coordinates. Services publish there; probes read there; the in-game dev bridge even uses a `GF_DevCmd` / `GF_DevResult` string pair as a command channel.

Two publishing rules recur: attributes are written on the authoritative transition (not polled), and names are attribute-safe — `NetGuard` strips characters such as `:` because Roblox attribute names reject them.

## Place-split versus single-place fallback

The deploy contract (`DeployContract`) is JSON inside `TeleportOptions` join data, schema version 1, with `seed`, `difficulty`, `template`, `squadUserIds`, and `lobbyPlaceId`, plus optional operation and region bindings. On the mission side `Mission` reads it from the first arriving player:

- Players already present are checked before the `PlayerAdded` hook, because the server exists *because* they teleported.
- The wait is bounded at **10 seconds**; if nothing arrives, the server warns and falls back to self-generated intent so a direct Studio run is still playable.
- The contract's `lobbyPlaceId` becomes authoritative for return teleports.
- Operation and region ids are published as attributes because contribution crediting reads exactly those tags.

When no place ids are configured, `TeleportFlowService` reports `single-place-fallback` and missions run in-instance. Both paths are live, and both are expected to keep working.

## Service start graph (condensed)

```
Main
 ├ ActiveActors → remotes → config check
 ├ ProfileService → Monetization → Vitals → Combat → Movement → Enemy
 ├ GFTelemetry, Hacking, Cache, BastionTank, LeviathanWalker,
 │  EliteOperations, EncounterTestHarness, TroopVisuals
 ├ Ability → Player
 ├ [defer] TacticalMap, StationPods
 ├ [6s] Station rebuild if missing (lobby only)
 ├ [defer] Crew build, WarState
 ├ Dispatch → [pcall] Matchmaking → GalacticWar
 ├ Settings → Tutorial → Supply → OperationService
 └ [defer] StationWarTable (lobby only)

Mission
 ├ [lobby gate] StationService, Appearance, SquadService → return
 ├ attributes, streaming, Profile, Loot, Objective, Boundary, PerfTelemetry
 ├ [mission gate] MissionServerInit (contract arrivals only)
 ├ deploy contract (bounded 10s) → timer → Extraction → Downed → Appearance
 ├ TerrainService.build → wait GF_TerrainReady (35s) → Environment/biome
 ├ Wildlife, Weather, Doors, WorldRegen props
 ├ anchors (plan nodes win) → direct-run landing if no contract
 ├ State mission context → [contract only] ObjectiveService.setup
 ├ WorldDressing → Telemetry → TeleportFlow → Matchmaking → BossReplay
 └ [contract only] EncounterDirector.beginMission
```

The asymmetry at the end matters: **deployment is what activates a mission.** A station-first boot generates the world as backdrop but does not set up the objective or begin encounter pressure until a squad actually deploys, because `State.getMission()` already exists and `ObjectiveService.setup` is contract-gated.
