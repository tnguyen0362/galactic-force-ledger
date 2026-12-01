---
type: "Reference"
title: "Battlefield planning: pure-data world layout"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-9de10b7a5c983de725b232b4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Mission.luau
  - id: openwiki-source-1a069c524fd4e375b905ed89
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/Archetypes.luau
  - id: openwiki-source-1646cd64bedc8aaae5cf7ee0
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/BattlefieldService.luau
  - id: openwiki-source-0ab0f9342192f28f6ed16534
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/Cover.luau
  - id: openwiki-source-c1cae5549338bdcb15a41062
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/EncounterZones.luau
  - id: openwiki-source-2edaec9b67ab5cb49acf09fe
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/MacroGeography.luau
  - id: openwiki-source-afcd5630ca542a23d31ef549
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/Metrics.luau
  - id: openwiki-source-5bc1229a4bc04904e3496acd
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/SeedStream.luau
  - id: openwiki-source-e238d3667e37454a46d6ffcf
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Battlefield/Topology.luau
  - id: openwiki-source-242549a36b1ec4651d0c8a83
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/EncounterDirector.luau
  - id: openwiki-source-8c49c83b55fd97f5d5d64686
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/TerrainService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Battlefield planning: pure-data world layout

`ServerScriptService.GF.Services.Battlefield` is a generator that **never creates an Instance**. It takes `(masterSeed, missionTemplate, difficulty)` and returns a `BattlefieldPlan` table: an analytic height sampler, a sampled grid, mission nodes, routes, installation placements, cover placements, encounter zones, and a validation report. Terrain writing and prop construction happen later, in `TerrainService` and its builders, consuming the plan.

That separation is the design: geography quality, tactical validity, and determinism can all be tested offline over hundreds of seeds because nothing touches the DataModel.

## The generation contract

```lua
Plan = {
  seed, archetype, extent, sampler, grid, hints,
  nodes,          -- { lz, primary, extraction }
  routes,         -- { primary, alternate, separation }
  extractionRoute,
  installations,  -- primary + outposts + small positions
  cover,
  encounterZones,
  report,         -- metrics and rejection reasons
  generatorVersion = "2.0-alpha",
}
```

Constants are explicit: **1664 studs** extent, **8-stud** routing grid (208×208 cells), **30-degree** maximum traversable slope, and at most **8 seed attempts** per requested plan.

## Determinism: independent, tagged streams

`SeedStream` is the reproducibility foundation. It derives one stream per subsystem from a master seed using a tag and a splitmix32-style finalizer:

| Stream | Tag |
|---|---|
| `geography` | 11 |
| `archetype` | 23 |
| `layout` | 37 |
| `installations` | 41 |
| `cover` | 53 |
| `encounters` | 67 |
| `cosmetic` | 71 |
| `validation` | 83 |

Two engineering decisions matter. First, stream independence means changing vegetation or cover draws cannot reshuffle mission layout — the comment states this as the reason for the design. Second, the generator implements the 32-bit multiply via 16-bit splits and uses `bit32` rather than `Random.new`, because Luau numbers are doubles (a naive `a*b % 2^32` loses low bits) and because `Random.new` exhibits first-draw correlation for adjacent seeds. The result is bit-for-bit reproducibility in both Roblox and the standalone Luau CLI.

## Layer 1: archetype geography

`Archetypes` defines six battlefield archetypes as data: relief, base height, domain-warp scale/amplitude, roughness range, terrace step and strength, ridge angle and anisotropy, validation envelopes, per-template selection weights, and composition densities for flora/rock/wreck.

`MacroGeography.compose(archetypeId, geoSeed, extent)` returns a sampler plus hints. The composition contract is `H(x,z) = Macro + Detail + Ridge + Feature`: deliberate archetype structure, roughness-modulated octaves, directional ridges, and explicit valleys/plateaus/excavations. `applyFlattening` then levels foundation pads for installations and landing zones — this is how infrastructure sits on terrain instead of floating.

## Layer 2: mission topology

`placeTopology` places three mandatory nodes with explicit constraints:

- **Primary** anchors to the archetype's dominant feature when one exists (plateau center, industrial excavation centroid, valley midline), jittered ±65 studs, and must be under 16° slope. If the anchor itself is steep (a plateau rim), it falls back to the exact center under 20°.
- **LZ** sits in the 55–85% radius band, on terrain under 18°, and — when a primary exists — between 620 and 950 studs away so traversal crosses the map.
- **Extraction** sits 220–480 studs from the primary and at least **35 degrees** off the LZ→primary axis. The comment records that 15 degrees was too permissive and let extraction sit on the backtrack line.

When there is no feature anchor, the primary must land on the opposing half of the map (negative dot product of normalized positions), which fixed a measured defect where the entire mission footprint clustered in one quadrant.

`Topology` then discovers routes with A* over the grid using a binary min-heap, and requires two meaningfully separated routes: `redundantRoutes` returns `primary`, `alternate`, and `separation`. Routes are **discovered over the generated geography, never manufactured by flattening** — if the terrain cannot support two viable routes, the seed is rejected.

## Layer 3: installations

The primary installation *is* the objective. Its template is selected by mission template:

| Mission template | Primary installation |
|---|---|
| `SABOTAGE_RELAY` | `weapons_facility` |
| `RECOVER_TECH` | `industrial_complex` |
| `CONQUEST` / `DEFEND_BEACON` / `ELIMINATION` | `command_stronghold` |

It is oriented toward the LZ approach (`atan2` of the approach vector) and scored by `Placement.scoreCandidate`. A score at or below −100 is a hard rejection and fails the seed (`primary_site_invalid:<reason>`), because the primary must place.

Optional structures degrade gracefully instead of failing the seed:

- **Outposts**: 2 (Easy) / 3 (Normal, Hard) / 4 (Extreme), sampled from the `outpost` family and jittered around the midpoint of the LZ→primary corridor, biased off the direct line.
- **Small positions**: 3–6, anchored near route waypoints in the 20–80% interior, which gives chokepoint-flavoured defensive positions.

`Placement` implements the brief's weighted score — ground suitability, accessibility, tactical value, environmental fit, minus overlap and traversal-obstruction penalties — with hard rejection for clearance/overlap/navigation failures and bounded attempts.

After placement, the generator **levels every installation footprint plus the LZ and extraction pads and re-runs routing on the shaped field**. This is deliberate: players walk the shaped terrain, so route validity must be evaluated there, not on the pre-flattening field.

## Layer 4: cover and encounter zones

`Cover.distribute` is Poisson-disk-flavoured sampling against a density field: base density from the archetype composition, boosted near routes and installations, focused around the objective (250-stud radius), and absent inside installation interiors because those bring their own constructed cover. Target counts are seed-varied (330–440 in the main path), with a wreck share derived from composition.

`EncounterZones.build` exports data only — reinforcement, quiet, extraction-pressure, and garrison zones. The module is explicit that the generator **never spawns anything**; `EncounterDirector` remains the sole spawn authority.

## Validation is part of generation

`Metrics.validate` computes every check analytically over the grid, so it is fast enough to run per seed inside the retry loop:

- Elevation sigma within the archetype envelope.
- Gentle-slope share floor and extreme-slope ceiling (too rugged / unclimbable share).
- Route length between 620 and 1150 studs.
- A redundant alternate route with at least 80 studs of separation.
- Correlation length within bounds (landform scale, not noise).
- Tactical positions near the objective.
- Cover density inside the archetype's min/max band.

Any failure becomes a reason string. `BattlefieldService.plan(baseSeed, ...)` then retries up to eight derived seeds (`baseSeed + attempt * 7919`), returning the first passing plan plus a rejection histogram and per-attempt log. `batchValidate(count, templates)` runs the same loop across N seeds and reports pass rate and metric distributions — the offline harness used to validate the generator at scale (the integration comment records 150/150 seeds).

## Who consumes the plan

`TerrainService` owns the handoff. Under the `GF_BattlefieldGen` flag it calls `BattlefieldService.plan(SEED * 7919 + 101, template, difficulty)`, stores the result on `TerrainService.currentPlan`, publishes `GF_BFSeed` and `GF_BFArchetype`, and then:

1. Clears the legacy hardcoded mission flats and flattens pads at the plan's own LZ and extraction nodes.
2. Writes terrain through `SectorBuilder.write` with the plan sampler as an override.
3. Builds `InstallationBuilder` structures for every planned site, grounded by live raycasts.
4. Publishes `GF_ExtractionLZ` at the generated extraction node rather than the insertion LZ.
5. Builds `CoverBuilder` props and `ScatterBuilder` vegetation from plan data.

Three other consumers read the same plan:

- `Mission` takes `plan.nodes.lz` and `plan.nodes.primary` as the authoritative anchors when the flag is on, overriding the legacy `(0,0,±120)` points.
- `EncounterDirector.registerBattlefieldZones` consumes `plan.encounterZones`, and skips dormants within **280 studs of the LZ** so a squad is never spawn-camped before it can orient.
- `OperationService` and `StationService` read `currentPlan` for operation/site wiring.

The flag being off is a supported mode: the legacy corridor-spine sampler and compact layout still run. The plan path is the validated one, not the only one.
