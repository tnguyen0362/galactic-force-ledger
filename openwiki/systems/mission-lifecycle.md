---
type: "Reference"
title: "Mission lifecycle: contract, world, objective, extraction"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-9b4c459b1eb415a14340f1b7
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/DeployContract.luau
  - id: openwiki-source-9de10b7a5c983de725b232b4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Mission.luau
  - id: openwiki-source-415a2c51eb9b462442b78ecc
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/MissionServer/MissionServerInit.luau
  - id: openwiki-source-352515ed89b93225019276ff
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/WorldRegenService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Mission lifecycle: contract, world, objective, extraction

A mission can begin in two ways, and the difference is visible in every stage that follows:

- **Contract-driven** — a place-split mission server receives a squad by teleport, reads their deploy intent, and generates exactly the world they were promised.
- **Station-first / direct run** — no contract exists; the server generates a backdrop world and waits for a squad to deploy at the war table (or, in a bare Studio run, activates a self-generated mission).

This page traces the contract-driven path and marks where the fallback diverges.

## 1. The deploy contract

`DeployContract` is shared by both places so the writer and reader cannot drift. Schema version 1 is additive-only, JSON (not binary) for debuggability, and flat because join data is size-limited:

```lua
DeployIntent = {
  v = 1,
  seed, difficulty, template,
  squadUserIds,
  lobbyPlaceId,   -- where extraction returns the squad
}
```

Decoding fails closed: a non-string, empty, malformed, or unknown-version payload returns `nil`, and the mission server falls back to pinned/random intent. `fromPlayer` tolerates missing join data because a Studio local test has none.

Operationally, `Mission` also reads optional `operationId` and `region` fields from the contract when present. Those are read defensively and are not declared in `DeployIntent`, so the contract's static type and its actual use have a small, documented-by-behaviour gap.

## 2. Reading intent on the mission server

The mission place reads the contract from the **first arriving player**:

- Already-present players are checked before connecting `PlayerAdded`, because the server exists because they teleported.
- The wait is bounded at **10 seconds**.
- If nothing arrives, the server warns and falls back to self-generated intent, so direct Studio runs remain playable.
- The contract's `lobbyPlaceId` becomes authoritative for return teleports.
- `operationId` and `region` are published as `GF_OperationId` / `GF_RegionId` because contribution crediting reads exactly those tags.

## 3. Template, difficulty, seed, and region

The order here is deliberate, and the comments explain why: **template and difficulty are resolved before the geo seed** so operation-family terrain weighting cannot diverge between biome derivation and generation.

```
contract.template (or "SABOTAGE_RELAY")
  → publish GF_OperationTemplate
contract.difficulty (or "Normal")
  → publish GF_OperationDifficulty
geo seed:
  dev pin (GF_PinGeoSeed + GF_GeoSeed) or generated
  → publish GF_PinGeoSeed / GF_GeoSeed
region:
  contract.region → GF_RegionPin → random territory
  → WorldRegenService.publishBinding(region)
  → publish GF_FoundationPool (+ biome override)
```

`WorldRegenService.publishBinding` is the single write site for `GF_FoundationPool`, and it writes an empty string when a region has no binding. `GeographyService` reads that same attribute for both `specFromSeed` and `foundationPoolFromAttribute`, which is why a territory-keyed world cannot produce one landform and a mismatched biome.

Biome derivation is pure math on the spec:

```lua
local spec = geo.specFromSeed(geoSeed, missionTemplate, geo.foundationPoolFromAttribute())
biome = geo.biomeForSpec(spec)
-- GF_BiomeOverride wins when a dev/owner pin is set
workspace:SetAttribute("GF_Biome", biome)
```

Then the mission applies the biome's lighting/atmosphere (`Environment.apply("mission")`), because the mission place never ran the lobby's deploy-time apply and would otherwise show the place file's cold grey defaults. `WeatherService.setBiome(biome)` follows after the world is built.

## 4. Terrain readiness

`TerrainService.build(missionSeed)` dispatches runtime geography generation asynchronously and returns immediately (0 columns in that path). `Mission` then waits for `GF_TerrainReady` with a **35-second cap**; a timeout warns and proceeds rather than hanging forever, because every later construction step grounds itself by raycast and a hung boot is worse than an incomplete world.

## 5. Anchors

Anchors resolve in three tiers, each overriding the previous:

1. **Legacy compact layout** — LZ at `(0, 0, 120)`, objective at `(0, 0, -120)`. The comment records that these were once swapped, putting the objective on the landing zone.
2. **Terrain-analysis anchors** — `GF_AnchorLZ` / `GF_AnchorObjective` published by the terrain path.
3. **Battlefield plan nodes** — when `GF_BattlefieldGen` is on, `plan.nodes.lz` and `plan.nodes.primary` win, and `GF_BFObjectiveX/Z` are published.

Only after anchors resolve does the world get dressed (`WorldDressing.build(objAnchor, lzAnchor)`), so props and objective geometry agree with the final positions.

## 6. Arrival control on a split mission server

`MissionServerInit` is required at module evaluation and starts before players arrive, so the world generates behind the loading screen instead of in front of a waiting squad. Its sequence contract is explicit:

1. Read deploy intent (seed/difficulty/template/squad) from teleport data or pinned attributes.
2. **Capture arrivals into an anchored holding pen at `Y = 4200`** — far above the write volume — before generation writes voxels.
3. Generate geography from the mission seed.
4. Plant vegetation and choose mission anchors on the generated terrain.
5. Signal `GF_TerrainReady`, then land every held player on **raycast-verified Terrain ground** at the LZ.

The timing constants are measured, not guessed: `ARRIVAL_TIMEOUT_SECONDS = 40` (generation is ~18 s), `STREAM_TIMEOUT_SECONDS = 3.5`, `GROUND_SETTLE_SECONDS = 3`, `CHARACTER_WAIT_SECONDS = 6`. Release never uses a baked Y — it raycasts the real voxel surface at the insertion offset, and keeps `GF_Teleporting` true through landing so the client loading screen stays up.

Server state is machine-readable: `GF_ArrivalState`, `GF_ArrivalReason`, `GF_ArrivalHeldCount`, `GF_ArrivalPositioningCount`, `GF_ArrivalReleasedCount`. Foreign spawns are disabled while the pen is authoritative, and the pen is removed after release.

## 7. Objective activation

This is where station-first and contract-driven diverge:

```lua
if contractIntent then
    ObjectiveService.setup(objAnchor, missionTemplate)
end
...
if contractIntent then
    EncounterDirector.beginMission()
end
```

A contract boot activates immediately because the squad is already inbound. A station-first boot generates the world as backdrop but **does not activate a mission** — deployment from the war table re-runs objective setup and `beginMission` per template. Direct Studio runs with no contract also land the player on raycast ground at the real LZ, because the arrival orchestrator only engages for contract deploys and the player would otherwise be abandoned near origin while the mission generates 1800+ studs away.

## 8. Mission context and timer

If no mission context exists, one is created with the seed, difficulty, 0 tickets, start time, a 15-minute soft deadline, and objective/extraction flags false. The timer is **guidance, not a fail condition**:

- `GF_MissionTimerDuration = 900`
- `GF_MissionTimer` recomputed every second as remaining time

Missions end by objective resolution, not by the clock.

## 9. Handoff to extraction

`ExtractionService.start()` is wired during boot, but extraction cannot be called until `ObjectiveService.isComplete()`. The only mission-side pressure hook is a loop that waits for `ExtractionService.isCalled()` and then starts `EncounterDirector.startExtractionPressure()` — the transport call itself originates from the player vote, not from the mission script.

From there the extraction page takes over: vote → validated LZ → inbound gunship → committed boarding → settlement → return. See [[openwiki/systems/extraction-and-settlement.md]].

## Attribute map

| Stage | Attributes |
|---|---|
| Contract | `GF_AmMissionPlace`, `GF_LobbyPlaceId`, `GF_OperationId`, `GF_RegionId` |
| Identity | `GF_OperationTemplate`, `GF_OperationDifficulty`, `GF_MapSeed`, `GF_MissionSeed`, `GF_GeneratorVersion` |
| Geography | `GF_GeoSeed`, `GF_PinGeoSeed`, `GF_RegionPin`, `GF_FoundationPool`, `GF_Biome`, `GF_BiomeOverride`, `GF_TerrainReady` |
| Anchors | `GF_AnchorLZ`, `GF_AnchorObjective`, `GF_BFObjectiveX/Z`, `GF_ExtractionLZ` |
| Arrival | `GF_ArrivalState`, `GF_ArrivalReason`, `GF_ArrivalHeldCount/PositioningCount/ReleasedCount`, `GF_Teleporting` |
| Progress | `GF_ObjectiveComplete`, `GF_ExtractionState`, `GF_MissionTimer`, `GF_MissionTimerDuration`, `GF_ReinforcementTickets` |
