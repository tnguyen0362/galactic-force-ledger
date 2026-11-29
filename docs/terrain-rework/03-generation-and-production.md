# Generation and production model

This document summarizes what is known or strongly supported about Helldivers 2's world-generation and terrain-production model, then converts it into practical guidance for Galactic Force.

## High-level conclusion

Helldivers 2 is best understood as a **semi-procedural hybrid**, not pure noise terrain and not fully handcrafted mission maps.

The broad model is:

1. Mission seed/context selects and places authored tactical spaces.
2. Those spaces are rotated, spaced, connected, and blended into generated terrain.
3. Biome-specific materials, scatter, lighting, weather, sky, and post-processing make reused structures feel like different planets.
4. Placement is heavily rule-constrained.
5. Validation matters more than raw randomness.

The central principle is:

> Procedural generation should be a constraint solver with randomized inputs, not a dice roll.

---

# 1. Evidence for the semi-procedural model

## Official/public evidence

PlayStation's prelaunch coverage describes procedurally generated maps in which terrain, enemy bases, secondary objectives, and layout change per mission.

An Arrowhead job post uses the precise phrase **“semi-procedural map generation.”**

Patch notes confirm that objective distribution is deliberately tuned. One patch improved how locations were distributed so objective spacing varied better and extreme separation happened less often.

## Firsthand level-design evidence

Technical level designer Simon Sundström describes a Helldivers 2 “level” as:

> a confined area that is added into the procedural generation of the game world each time players drop.

Important constraints he describes:

- authored spaces are blended into the environment;
- each location has a maximum diameter;
- footprints should not all be circular;
- level work includes terrain sculpting/painting, meshes, objective logic, enemy spawn markers, decals, VFX, random groups, and lights;
- levels must be tested for enemy navigation, terrain-material behavior across planets, and nighttime lighting.

Principal level designer Kevin Miles later describes procedural city/factory work in terms of:

- pre-made level pieces called **stamps**;
- zoning rules that determine how stamps fill a map;
- stamp packing conceptually related to packing 2D shapes on a Voronoi grid;
- map-size/object-count/sightline tuning for performance;
- adapting technology originally designed primarily for natural landscapes.

## Community/reverse-engineering evidence

Community analysis suggests a pass pipeline resembling:

```text
seed/context
→ load/generate spatial regions and routes
→ generate mission/extraction/outpost locations
→ spread locations to avoid clustering
→ finalize zones
→ fix unreachable areas
→ calculate mission boundaries
→ place subregion stamps
→ generate city roads where applicable
→ render/blend heightmap
→ generate water
→ set up navigation
→ render playable area
→ capture minimap
→ generate scatter
```

The exact implementation is unconfirmed, but the architecture aligns with firsthand developer descriptions.

## Practical takeaway

Even if exact algorithms are unknown, the architectural lesson is clear:

> Generate macro variety, but use constrained authored tactical spaces for combat-critical quality.

---

# 2. What a tactical stamp is

A stamp is a pre-authored or parameterized tactical space inserted into generated terrain.

Examples:

- extraction zone;
- primary objective arena;
- optional objective;
- outpost;
- hive/fortress;
- colony block;
- megafactory section;
- minor POI.

A good stamp should carry metadata:

```lua
{
    kind = "stronghold",
    footprintRadius = 85,
    footprintShape = "irregular_multi_lobed",
    maxSlopeAtCenter = 0.25,
    maxSlopeAcrossFootprint = 0.45,
    validRotations = { 0, 90, 180, 270 },
    entrances = {
        { direction = "southwest", width = 40 },
        { direction = "northeast", width = 30 },
    },
    interiorClearance = 12,
    exteriorClearance = 150,
    requiresLineOfSightBreak = true,
    requiresHighGroundNearby = false,
    navClearanceRadius = 6,
    interactionClearanceRadius = 8,
    landmarkHeight = 30,
    coverBudget = 18,
    enemySpawnMarkers = true,
    patrolRoutes = true,
    performanceTier = 2,
}
```

## Important stamp-design lessons

### Use irregular footprints

If every location is circular or rectangular, players recognize repeated plugs. Use organic polygons, crescents, branching shapes, and multi-lobed footprints.

### Design for multiple approach directions

A good objective should not have only one correct angle. Test rotation and mirroring.

### Bake gameplay intent into the stamp

A stamp should know:

- where enemies spawn;
- where players can interact;
- where cover is intended;
- where patrol routes pass;
- what counts as an entrance;
- what requires line of sight;
- what is a navigation-critical volume.

### Blend terrain at boundaries

Avoid visible plugs. Feather terrain height/material outward and use rocks/roots/debris to hide seams.

### Validate reachability

Every required entrance and interaction point must remain usable after terrain blending.

---

# 3. Biome archetype plus controlled variation

Helldivers does not create dozens of unrelated biome pipelines.

It uses a small number of geological/ecological archetypes and mutates them through:

- material overrides;
- added/removed terrain layers;
- color grading;
- lighting and weather;
- skybox/galaxy changes;
- vegetation/scatter density;
- local feature generators such as dunes or craters;
- faction overlays.

Example structure:

```text
Moor
 ├─ base grassland
 ├─ tundra
 ├─ scorched/fire version
 └─ red ionic version

Sandy
 ├─ dunes
 ├─ cliffs
 ├─ acidic badlands
 ├─ rocky/copper canyon
 └─ moon/craters
```

## Production lesson

Do not build a separate generator for every biome. Build one flexible terrain pipeline with strong mutation surfaces.

A biome definition should control:

- terrain-height/landform rules;
- terrain materials;
- scatter density;
- vegetation kits;
- local hazard kits;
- lighting/fog/sky;
- weather tables;
- validation envelopes;
- faction-overlay compatibility.

---

# 4. Material and asset production lessons

## Terrain materials are systemic, not one-off

Public material-art portfolios for HD2 describe reusable tiling material systems, RGB mask distribution, triplanar reuse, real-time color grading, and controlled biome variations.

The exact shader implementation is not relevant to Roblox, but the production principle is:

> Spend effort on a flexible material/palette system once, then reuse it across many biome variations.

For Galactic Force this means:

- terrain material colors should be biome-driven;
- material assignment should also be biome-aware, not merely recolored;
- avoid hand-painting every variation independently.

## Hero assets versus filler assets

HD2 environment artists use a hierarchy:

- large silhouette-forming rocks/trees/spires receive hero treatment;
- generic filler rocks/plants are cheaper;
- LOD preserves silhouette before detail.

### Galactic Force lesson

Do not spend equal effort on every plant/rock.

Invest in:

- canopy silhouettes;
- major rock formations;
- landmark trees/spires;
- stronghold silhouettes;
- vista-defining shapes.

Use cheaper assets for ground clutter.

## Scatter is rule-aware, not random

Good scatter systems use:

- slope/surface normal;
- altitude;
- moisture/proximity to water;
- distance from paths/objectives;
- material type;
- density limits;
- spacing rules.

### Galactic Force lesson

Separate scatter into layers:

1. cosmetic scatter;
2. hard cover;
3. soft concealment vegetation;
4. movement hazards;
5. landmarks.

Do not treat them as one random prop soup.

---

# 5. Composition and navigation principles

## Use strong silhouettes first

A biome should be identifiable from shape before color:

- mesas and dunes;
- glacial ridges;
- giant bones;
- mega-rock formations;
- gnarled swamp trees;
- hive spires;
- city towers.

If the biome only reads through color grading, the identity is weak.

## Use central landmarks

HD2 fortresses and objective spaces often use towers, pillars, and rock formations as orientation anchors.

### Galactic Force lesson

Every major mission site should have a landmark visible or inferable from multiple approaches.

## Break sightlines with terrain

Use:

- S-shaped valleys;
- ridges;
- canyon turns;
- tree/rock masses;
- elevation folds.

Do not rely only on small props to structure combat.

## Layer objective spaces

A strong objective often reads as:

```text
outer screen
→ middle resistance
→ inner strongpoint
```

This creates escalation and fallback positions.

## Pair approach types

Major objectives benefit from at least two routes:

- fast/open/dangerous;
- slow/covered/safe.

## Test at night and in weather

A stamp is not complete until it is readable in:

- day;
- dusk;
- night;
- fog/rain/dust;
- the biome's worst intended visibility state.

---

# 6. Combat-space design principles

## Faction attack model matters

### Melee/swarm enemies

Need:

- escape loops;
- kiting space;
- controlled approach lanes;
- few accidental dead ends.

### Ranged enemies

Need:

- hard cover;
- broken sightlines;
- cover-to-cover movement;
- multiple angles.

### Flying/mobile enemies

Need:

- vertical occlusion;
- roof/canopy interactions;
- landmark-based orientation;
- anti-air sightline considerations.

### Indirect-fire enemies

Need:

- warning zones;
- overhead cover;
- reverse-slope positions;
- movement incentives.

## Cover versus openness

There is no universal ideal percentage. Instead:

- macro terrain should divide the world into combat pockets;
- preserve at least one long orientation sightline;
- most engagement spaces should have interrupted line of sight;
- major objectives should have multiple exposure profiles;
- ranged combat needs cover-to-cover crossing distances;
- melee combat needs escape loops.

## Vegetation types should be functionally distinct

Do not use one vegetation category for everything.

- **Hard cover:** trunks, rock, logs, large root masses.
- **Soft concealment:** foliage volumes that reduce detection but do not stop shots.
- **Movement friction:** shrubs/ferns/mud-like vegetation.
- **Cosmetic filler:** small grass/flowers.
- **Hazard flora:** explosive/damaging/slowing plants.

---

# 7. Recommended generation pipeline for Galactic Force

## Step 1 — mission inputs

- seed;
- biome definition;
- operation template;
- faction;
- difficulty;
- weather/condition selection;
- target content budget.

## Step 2 — spatial skeleton

Generate or analyze:

- valleys/ridges/plateaus/basins;
- major traversal corridors;
- possible combat pockets;
- route graph candidates;
- exclusion zones.

## Step 3 — required-location placement

Place in priority order:

1. deployment/LZ;
2. primary objective;
3. critical prerequisites;
4. extraction;
5. optional objectives;
6. high-value loot/installations;
7. patrol/ambush zones;
8. minor POIs;
9. cosmetic filler.

Apply constraints:

- min/max pairwise distance;
- edge-to-edge installation clearance;
- route-time targets;
- no unreachable pockets;
- no single unavoidable chokepoint unless intentional;
- no collinear clustering;
- extraction not unfairly trapped.

## Step 4 — macro terrain adaptation

Use terrain generation or modification to support the layout:

- smooth critical traversal corridors;
- preserve route-adjacent cover;
- create/validate objective arenas;
- protect important sightline breaks;
- avoid impossible slopes;
- flatten or support stamp footprints where necessary.

## Step 5 — stamp insertion and blending

- choose valid rotation;
- conform or support structures;
- feather local terrain/material;
- place interior/exterior cover;
- place navigation markers and spawn volumes;
- validate interaction clearance.

## Step 6 — functional scatter

Apply in layers:

1. hard cover;
2. concealment vegetation;
3. movement/hazard zones;
4. landmarks;
5. cosmetic filler.

## Step 7 — validation

Automated checks should cover:

- path exists for players;
- path exists for largest enemy agent;
- all objectives reachable;
- extraction reachable;
- entrances unobstructed;
- interaction points clear;
- spawn points valid;
- no accidental dead ends;
- minimum route redundancy;
- sightline/exposure metrics;
- object/performance budgets;
- biome-specific constraints.

## Step 8 — derived outputs

Generate after terrain is final:

- minimap data;
- objective markers;
- patrol volumes;
- reinforcement zones;
- navigation/debug overlays;
- seed/generation-version metadata.

---

# 8. Validation philosophy

Procedural generation is only useful if bad outputs can be rejected or repaired.

## Validation should use metrics, not vibes

Useful metrics:

- route length;
- alternate-route separation;
- slope distribution;
- flat placement availability;
- cover density near routes/objectives;
- sightline length distribution;
- high-ground control;
- installation edge clearance;
- navigation success for largest agents;
- objective approach count;
- performance/object counts.

## Repair locally before rerolling globally

If one objective violates spacing or slope constraints:

1. try nearby candidates;
2. rotate the stamp;
3. adjust terrain blending;
4. reroll only that site;
5. reroll the whole operation only if global constraints fail.

---

# 9. Production warnings from the case study

## Do not copy opaque tooling

Kevin Miles describes generation driven partly through text files with no visual editor. That is a warning, not a goal.

Galactic Force should build debug visualization early:

- stamp footprints;
- route graphs;
- spacing constraints;
- patrol zones;
- sightline samples;
- validation failures;
- biome/ecology masks.

## Do not polish too early

HD2 level designers prototyped large numbers of modular locations quickly and selected only the strongest.

For Galactic Force:

- graybox stamp layouts first;
- test enemy navigation and combat behavior;
- only then invest in final art.

## Do not optimize away navigation silhouettes

LOD and culling should destroy small detail before destroying shapes players use to orient themselves.

---

# 10. Highest-value production principles

1. Procedural means rules, not randomness.
2. Hybrid generation beats pure procedural generation.
3. Macro landforms before micro-detail.
4. Required gameplay locations before filler POIs.
5. Authored tactical stamps inside generated wilderness.
6. Irregular footprints and multiple valid rotations.
7. Biome archetypes plus controlled mutations.
8. Functional scatter layers instead of random prop density.
9. Validation metrics and debug visualization from the start.
10. Test every location at night, in weather, and against every enemy attack model.
