# Galactic Force terrain audit

This document summarizes the current state of Galactic Force terrain generation, biome systems, mission placement, and environmental presentation.

Audit target: `game-mirror/playtest1_current`

## Executive summary

Galactic Force already has several strong terrain systems, but they are fragmented across multiple generations of architecture:

1. **Runtime geographical generation (GeoGen)** — active default.
2. **Battlefield generator v2.0-alpha** — sophisticated but effectively side-lined.
3. **Legacy corridor terrain fallback** — old fallback path.
4. **OperationService mission placement** — operation layout layer on top of terrain.

The key finding is:

> Galactic Force does not need to invent a Helldivers-style terrain architecture from scratch. It needs to unify and activate the architecture it already started.

---

# 1. Current mission-world boot pipeline

The principal runtime sequence is:

1. `Mission.luau` computes or receives the mission seed and writes `GF_MapSeed`.
2. `Mission.luau` currently pins the biome to Jungle and writes `GF_Biome`.
3. Mission lighting/environment is applied.
4. `TerrainService.build(missionSeed)` dispatches terrain generation.
5. In the normal path, `TerrainService` calls `GeographyService.generate`.
6. Terrain analysis runs over the generated heightfield.
7. Mission anchors are selected.
8. Vegetation is planted.
9. `GF_TerrainReady` is set.
10. Mission dressing, destructible cover, weather, wildlife, objectives, and operation logic continue.

`MissionServerInit` contains a broader boot orchestration function, but the module is currently used primarily for module-evaluation side effects and arrival control. Actual generation remains split between `Mission.luau` and `TerrainService`.

Relevant files:

- `game-mirror/playtest1_current/ServerScriptService/GF/Mission.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/TerrainService.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/GeographyService.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/MissionServer/MissionServerInit.luau`

---

# 2. Active terrain system: runtime GeoGen

## Input data

`GeographyService` embeds compressed real-world elevation foundations derived from public-domain USGS terrain:

- Teton fault-block province foundations;
- Cascades/Mount Rainier volcanic province foundations.

The heightfield is approximately:

- 1250 × 1250 samples;
- 4-stud spacing;
- about 5000 × 5000 studs;
- quantized elevation data.

## Seed variation

The seed specification currently derives:

- foundation selection;
- rotation 0/90/180/270;
- horizontal mirror;
- height scale 0.95–1.05.

This is a strong deterministic-seed base.

## Important limitation

The seed specification has **no biome input**.

That means biome selection does not currently affect:

- foundation choice;
- landform generation;
- erosion pattern;
- terrain material distribution;
- generated feature types.

As a result:

```text
Jungle = mountain-valley heightfield + jungle lighting/vegetation
Arid = mountain-valley heightfield + arid lighting/vegetation
Tundra = mountain-valley heightfield + cold lighting/vegetation
```

The biome currently changes presentation and ecology more than geography.

## Material assignment

The runtime terrain writer chooses material primarily from topography:

- high slope → rock;
- high elevation → snow;
- low elevation → grass;
- otherwise ground.

Biome palettes recolor these materials, but material assignment itself is not strongly biome-driven. Arid cannot become truly sandy nor Tundra broadly icy simply by changing colors.

## Strengths

- coherent real-world mountain/valley macroforms;
- deterministic generation;
- compressed heightfield reuse;
- terrain analysis already exists;
- large-scale line-of-sight obstruction emerges naturally;
- strong foundation for hybrid procedural generation.

## Weaknesses

- biome-independent geography;
- no semantic rivers/lakes/swamps;
- no caves/overhangs/arches because the representation is heightfield-based;
- no biome-specific feature generators such as dunes/crater fields/lava channels/ice sheets;
- material painting not controlled by moisture, biome masks, or feature identity;
- runtime cost and memory remain important constraints.

---

# 3. Terrain analysis

The terrain-analysis pass samples the heightfield on a grid and computes:

- height;
- slope;
- flatness;
- traversability;
- placement score;
- region class: valley / lowland / highland / peak;
- feasible mission placement sites.

There are at least two anchor-selection implementations:

- `TerrainAnalysis.missionAnchors` with HD2-like distance constraints;
- simpler valley-floor distributed picks in the active `TerrainService` path.

This duplication should eventually be consolidated.

---

# 4. Battlefield generator v2.0-alpha

The `ServerScriptService/GF/Services/Battlefield/` system is the most HD2-like architecture currently in the repository.

## Capabilities

It includes:

- macro landform archetypes;
- canyon networks;
- highland valleys;
- fortified plateaus;
- open plains;
- broken basins;
- industrial wasteland forms;
- low-frequency noise and domain warping;
- valley/canyon carving;
- installation-footprint flattening;
- least-cost route generation;
- alternate-route discovery;
- slope/sightline/tactical-position validation;
- installation placement;
- cover distribution;
- encounter zones;
- seed rejection/retry logic.

## Why it matters

This is conceptually close to the Helldivers model:

```text
macro landform
+ route graph
+ objective/installation placement
+ validation
+ cover distribution
+ seed rejection
```

## Integration problem

The battlefield path is effectively side-lined by control-flow ordering in `TerrainService`.

The normal runtime GeoGen branch returns before the battlefield branch is evaluated. As a result, `GF_BattlefieldGen` is not a simple independent feature flag in the ordinary configuration.

This is one of the largest architecture-integration defects in the terrain system.

## Recommendation implication

Do not discard this system. Either:

- repair and activate it as a canonical layout/validation layer, or
- port its best validation/placement logic into the active GeoGen path.

---

# 5. Legacy corridor fallback

`SectorBuilder` still contains the original compact corridor/valley battlefield writer:

- flattened mission pads;
- central valley corridor;
- walls/notches;
- deterministic detail noise.

It remains only as a fallback and is much simpler than either GeoGen or Battlefield v2.

It should eventually be explicitly retired or clearly isolated as legacy test infrastructure.

---

# 6. OperationService mission layout

`OperationService` is the active operation-placement layer.

It generates seed-reproducible operation definitions including:

- deployment region;
- extraction region;
- objective nodes;
- dependency DAG;
- operation family/variant/template;
- operational circumstances;
- difficulty.

It uses terrain-analysis candidates and now enforces stronger objective-site spacing/clearance rules.

`MissionSites` constructs physical installations such as:

- strongholds;
- shield generators;
- comms relays;
- supply caches;
- extraction pads;
- artillery.

## Strengths

- deterministic operation generation;
- real terrain-aware placement;
- spacing repair logic;
- physical installation construction;
- separation of mission layout from raw terrain generation.

## Missing relative to HD2-style stamps

Mission sites are not yet formal tactical stamps with complete metadata such as:

- irregular footprint shape;
- valid rotations;
- entrance directions/widths;
- navigation clearance;
- interaction volumes;
- cover intent;
- spawn markers;
- patrol routes;
- performance tier;
- validation contract.

This is a high-value next step.

---

# 7. Current biome implementation

## Runtime biome looks

`BiomeLook` defines lighting/atmosphere/terrain-color packages for:

- Forest;
- Jungle;
- Tundra;
- Arid;
- Industrial;
- Volcanic as legacy data.

The biome look system is a useful presentation foundation because it treats biome identity as a full lighting/palette stack rather than merely changing one material.

## Vegetation ecology

`VegetationService` defines per-biome ecology records for:

- Forest;
- Jungle;
- Tundra;
- Arid;
- Industrial.

These control:

- canopy/mid/scrub/ground/rock/log budgets;
- forest-region noise;
- treelines;
- slope rejection;
- moisture/valley influence;
- planting density;
- species role selection.

This is a strong ecology foundation.

## Weather tables

`WeatherService` contains weather weighting for:

- Jungle;
- Forest;
- Arid;
- Tundra;
- Volcanic;
- Industrial.

However, weather is currently mostly visual lighting/fog rather than a full gameplay system.

## Live biome selection

The mission currently hard-pins:

```lua
local biome = "Jungle"
```

So biome rotation is suspended.

## Campaign/runtime naming drift

Different systems use incompatible biome names:

- campaign: `forest`, `ash`, `frost`, `iron`
- runtime: `Forest`, `Jungle`, `Tundra`, `Arid`, `Industrial`
- battlefield compatibility: `Highland`, `Forest`, `Arid`, `Frozen`

There is no single authoritative biome taxonomy.

---

# 8. Vegetation, cover, and concealment

## Strengths

The vegetation system already supports:

- role-based ecology;
- authored mesh species;
- quality-tier culling;
- dense jungle planting;
- rock/log collision;
- invisible trunk colliders.

Real generated tree trunks and rocks have been verified to block enemy projectiles correctly.

## Important limitation

Most foliage/visual vegetation generally does not act as raycast-blocking concealment. Trunks and rocks can block, but leaves/bushes are not automatically soft cover.

This means dense jungle is visually dense but not yet mechanically dense.

## Functional-cover fragmentation

Cover currently comes from several overlapping systems:

- vegetation rocks/logs;
- experimental Battlefield cover planner;
- legacy destructible cover;
- mission-site walls/sandbags/crates;
- scatter/builders in the side-lined branch.

These should eventually be unified under explicit functional categories:

- hard cover;
- soft concealment;
- movement-friction vegetation;
- cosmetic filler;
- hazards.

---

# 9. Weather and operational circumstances

## Current weather behavior

`WeatherService` supports:

- Clear;
- Overcast;
- Fog;
- Rain;
- Snow;
- Dust.

It picks weather based on biome weights and transitions lighting/fog over time.

## Limitations

Weather currently does not meaningfully affect:

- enemy perception;
- movement;
- stamina;
- weapon heat;
- support abilities;
- traversal surfaces;
- extraction timing.

It is also selected once rather than operating as a repeating storm lifecycle.

## Operational circumstances

Operations can have circumstances such as:

- standard;
- night assault;
- storm;
- entrenched;
- alerted;
- fortified.

Only some of these affect lighting/visibility. Others affect garrison/patrol composition.

These are a useful skeleton for mission conditions but are not yet equivalent to HD2-style environmental mechanics.

---

# 10. Asset and content uncertainty

The repository-visible vegetation manifest did not list Jungle assets, but live verification confirmed at least one authored jungle asset exists:

```text
Veg_Jungle_Canopy_A.TrunkCollider
```

Therefore the correct conclusion is:

- jungle assets are not absent;
- the repository manifest is incomplete or stale;
- full species coverage across canopy/mid/scrub/ground/log remains unknown and should be verified in the live DataModel.

---

# 11. Major gaps

## Architecture gaps

1. Multiple terrain-generation architectures coexist without a clear canonical hierarchy.
2. Battlefield v2 is sophisticated but not active.
3. `MissionServerInit` contains boot orchestration that is not the actual generation authority.
4. Legacy fallback behavior complicates reasoning.

## Biome gaps

1. Biome does not influence macro geography.
2. Material assignment is not biome-aware.
3. No unified biome definition schema exists.
4. Campaign/runtime/battlefield names drift.
5. Jungle is hard-pinned; rotation is suspended.

## Gameplay gaps

1. Weather is mostly visual.
2. Environmental conditions are not independent, data-driven mission modifiers.
3. Vegetation does not yet have explicit soft-concealment semantics.
4. No robust local hazard/flora system exists.
5. No water/swamp/ice traversal mechanics exist.
6. No support-interference model exists.
7. No dynamic storm lifecycle exists.

## Production/validation gaps

1. Mission sites are not formal tactical stamps.
2. Debug visualization for routes/stamps/sightlines is limited.
3. Validation is fragmented across inactive and active systems.
4. Full live asset completeness cannot be proven from repository mirror alone.

---

# 12. Existing strengths worth preserving

Despite the fragmentation, the project has unusually strong foundations:

1. **Deterministic seed discipline** across terrain/vegetation/operations.
2. **Real-world macro terrain source** with coherent landforms.
3. **Compressed heightfield decode/runtime writer**.
4. **Terrain-analysis grid** for slope/placement/region classification.
5. **Battlefield validation metrics** in the experimental branch.
6. **Operation generation** with dependency DAGs and spacing repair.
7. **Role-based vegetation ecology**.
8. **Biome lighting/atmosphere/palette layering**.
9. **Quality-tier vegetation culling**.
10. **Physically verified hard cover behavior** for trunks/rocks.

The correct direction is consolidation, not replacement.

---

# 13. Audit conclusion

Galactic Force already has most of the components needed for a Helldivers-like terrain architecture. The problem is that they do not yet operate as one pipeline.

The immediate need is:

```text
one canonical terrain architecture
+ one authoritative biome schema
+ active validation
+ formal tactical stamps
+ systemic weather/conditions
+ mechanically meaningful vegetation/hazards
```

The next document converts that conclusion into a rework plan.
