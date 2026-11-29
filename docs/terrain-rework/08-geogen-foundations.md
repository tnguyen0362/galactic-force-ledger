# Geogen foundations

This document adds a focused procedural-geography foundation for the terrain rework. It is not a replacement for the existing biome/gameplay plan; it is the missing layer explaining how terrain should be generated so that geography, ecology, combat, and implementation constraints reinforce each other.

## Core conclusion

Galactic Force should not build terrain from unconstrained noise and then decorate it. The generation order should be causal:

```text
tectonic/continental structure
→ uplift and ridge/valley skeleton
→ drainage and water routing
→ erosion/sediment aging
→ climate/moisture fields
→ biome weights
→ gameplay constraints
→ tactical stamps/objectives
→ vegetation/props/hazards
→ validation/repair
```

The important goal is not physical perfection. It is **causal plausibility**: players should feel that mountains, valleys, rivers, vegetation, cover, roads, and enemy positions belong to the same world.

---

## 1. Geomorphology foundation

### Useful terrain-generation principles

Modern terrain research increasingly treats water and erosion as structure generators, not surface details.

Relevant patterns:

- rivers and watersheds can be generated before final elevation, then terrain can be grown around them;
- uplift plus stream-power erosion produces coherent mountain/valley systems;
- terrain age can be treated as a controllable parameter rather than thousands of opaque simulation steps;
- erosion is useful only if the result remains controllable and game-valid;
- heightmaps/heightfields remain practical interchange structures even if the runtime output is Roblox voxel terrain.

### Implications for Galactic Force

The generator should maintain explicit geographic layers:

- continentalness: broad landmass/coast/inland structure;
- uplift: mountain-range tendency;
- ridgelines: sharpness and orientation;
- valley/drainage: where water and movement naturally concentrate;
- erosion/age: soft mature terrain vs sharp young terrain;
- slope/aspect: traversal, vegetation, exposure, and cover consequences.

Do not evaluate noise independently at every point and hope structure emerges. Large-scale structure should be represented as masks, graphs, splines, or coarse fields before detail noise is applied.

---

## 2. Biome coherence foundation

### Climate fields, not biome paint

A robust biome system should use continuous environmental fields:

- elevation;
- temperature;
- moisture;
- slope;
- ruggedness;
- drainage/access to water;
- exposure/aspect;
- soil/rockiness.

A useful approximation:

```text
temperature = latitude/region base - elevation lapse + local noise
moisture = base climate + water proximity + rainfall/noise - rain shadow
ruggedness = derived from high-frequency elevation change
slope = derived from elevation gradient
```

Biomes should then be weighted in climate space rather than selected by a hard threshold. For example, a point can be 60% forest, 30% scrub, 10% rock. Those weights should blend:

- ground materials;
- vegetation density;
- species choice;
- prop distribution;
- sound/weather dressing;
- gameplay hazards.

### Transition rule

Avoid hard biome borders. Use nearest-neighbor or weighted climate-space blending so forests thin out, rocky ground intrudes, wet areas gather vegetation, and high elevations gradually become sparse.

---

## 3. Gameplay terrain foundation

Terrain is only successful if it supports the combat loop.

Every generated region should expose measurable gameplay fields:

- hard-cover density;
- soft-concealment density;
- open firing-lane length;
- traversal connectivity;
- bottleneck frequency;
- overlook dominance;
- infiltration route availability;
- vehicle/walker accessibility;
- defensive strongpoint quality;
- reinforcement approach-lane quality.

### Suitability validation

Research on game terrain emphasizes connectivity and placement suitability. For Galactic Force this should become concrete validation:

- most infantry-accessible cells should belong to large connected traversal regions;
- objective sites need enough locally flat/stable ground;
- isolated valid pads are not valid objectives if infantry cannot reach them;
- roads/paths should follow plausible low-slope corridors;
- rivers/cliffs should create meaningful commitment, not random hard blockage;
- cover must be distributed in clusters and lanes rather than uniformly everywhere.

### AI coupling

Because Galactic Force AI now uses cover, patrols, bounding, investigation, withdrawal, and reinforcement lanes, geogen must generate:

- cover objects with directional usefulness;
- patrol loops with terrain continuity;
- overwatch positions;
- concealed approach routes;
- withdrawal routes;
- reinforcement entry corridors;
- clear distinctions between hard cover and visual concealment.

---

## 4. Recommended generation architecture

Use a layered heightfield/graph pipeline, then bake into Roblox terrain.

### Stage A — macrostructure

Generate low-frequency seeded fields:

- continentalness;
- uplift;
- erosion age;
- ridge/weirdness;
- temperature;
- moisture;
- wind/rain-shadow direction.

### Stage B — drainage skeleton

Generate or approximate:

- ridge graph;
- valley graph;
- river order;
- watershed basins;
- lake/outlet positions;
- major traversal corridors.

Full hydrological simulation is not required initially. A cheap flow-routing approximation is enough if rivers/downhill relationships remain consistent.

### Stage C — elevation assembly

Compose height from causal layers:

```text
base continental elevation
+ uplift mountains
+ ridge detail
- valley carving
- river/lake carving
+ erosion-aging effects
+ small-scale detail noise
```

Detail noise should modulate the structure, not create it.

### Stage D — climate/biome solve

Compute weighted biome fields from elevation, moisture, temperature, slope, ruggedness, and water access.

### Stage E — gameplay solve

Overlay mission/gameplay requirements:

- objective pads;
- approach lanes;
- defensive positions;
- patrol corridors;
- extraction spaces;
- faction occupation;
- tactical stamps.

If terrain generation makes a required gameplay site impossible, locally reshape terrain around the stamp rather than forcing the stamp onto bad terrain.

### Stage F — asset/prop placement

Placement should use hard constraints plus weighted probability:

- no trees on steep slopes/cliffs/roads/objective pads;
- waterline and elevation limits;
- species by climate weight;
- cover clusters by tactical need;
- rocks where slope/erosion/rockiness support them;
- lazy/sparse spawning for expensive props.

---

## 5. Roblox implementation constraints

### Voxel terrain cost

Roblox terrain generation cost is dominated by write batching and volume. Important levers:

- voxel size;
- chunk size;
- number of concurrent chunk jobs;
- `FillBlock` versus batched `WriteVoxels`;
- lazy prop placement;
- streaming radius and opportunistic stream-out.

Doubling voxel size dramatically reduces write count, but increases visual blockiness. Galactic Force should treat voxel size as an art/performance decision and test it early.

### Streaming

Large generated regions should use StreamingEnabled with conservative defaults unless measurement says otherwise. Recommended starting point:

- StreamingMinRadius: default 64;
- StreamingTargetRadius: default 1024;
- StreamOutBehavior: Opportunistic;
- Improved model streaming where appropriate;
- SLIM/LOD for repeated distant models.

### Generation scheduling

Do not generate large regions in one frame or one unbounded task storm. Use bounded queues:

- limited concurrent chunks;
- time-sliced writes;
- telemetry per chunk;
- cancellation and failure recovery;
- deterministic seeded regeneration.

### Runtime versus offline generation

The recommended production model is:

- generate/validate in Studio or a controlled server process;
- bake terrain and placements into the place or place-version data;
- use runtime generation only for small dynamic variation, not whole-map-critical structure.

This avoids unpredictable join cost and makes validation possible before players see the map.

---

## 6. Practical first vertical slice

The first implementation should not be a planet-scale generator. Build one constrained region:

```text
seeded 800-1200 stud valley basin
→ one dominant biome
→ one river/drainage line or dry wash
→ one elevated overlook
→ two approach lanes
→ one defensive objective bowl
→ clustered cover/concealment
→ one patrol route
→ one reinforcement lane
```

Validation gates:

1. generation deterministic from seed;
2. traversal connectivity above threshold;
3. objective pad valid;
4. patrol route valid;
5. cover/concealment densities within target range;
6. AI can patrol/investigate/search without systematic stuck behavior;
7. generation completes inside a measured time/memory budget;
8. streaming/client performance acceptable.

---

## 7. Non-goals for the first geogen pass

Do not start with:

- full physical erosion simulation;
- planet-scale streaming generation;
- caves/underground generation;
- complex hydraulic simulation;
- infinite procedural worlds;
- fully dynamic runtime regeneration;
- highly detailed biome-specific asset ecosystems.

Those are scaling layers. The first target is causal, playable, measurable geography.


---

## 9. Implemented runtime-geography validation checkpoint

The existing `GeographyService`/`TerrainAnalysis` path now implements the first gameplay-suitability layer rather than a parallel prototype:

- coarse passability grid derived from mixed-infantry slope limits;
- flood-filled traversal connected components;
- dominant-component LZ/objective/extraction anchor selection;
- coarse navigable route estimates between mission anchors;
- conservative validation gates for traversable area, fragmentation, placement-site supply, objective distance, and route indirectness;
- deterministic fallback to another foundation before any terrain writes when a seed selects unsuitable geography;
- generation cost telemetry published as workspace attributes.

Fresh Server validation at worst-case height scale passed **7/9** foundations outright:

- `fv3` rejected for an excessively distant objective;
- `fv7` rejected for an overly indirect extraction route;
- deterministic fallback validation mapped `fv3 -> fv4` and `fv7 -> fv8` with valid anchors.

A full pinned generation boot for rejected seed `2` validated the runtime path:

```text
selected foundation: fv3
generated foundation: fv4
rejection: bad_objective_distance:1732
validation cost: ~61 ms
decode cost: ~49 ms
terrain write cost: ~1843 ms
total generation cost: ~2053 ms
memory delta: ~33.6 MB
GF_TerrainReady: true
```

The validation layer now also records coarse patrol-loop suitability around the objective and post-planting mission-corridor cover metrics. The first Forest corridor measurement on validated fallback seed `2` was:

```text
vegetation: canopy=2400 mid=1900 scrub=3800 ground=3400 rock=650 log=420
corridor cover: hard=670 concealment=1001 total=1489
hard density: ~45 per 100x100 studs
concealment density: ~67 per 100x100 studs
```

The patrol metric currently passes all valid foundations and is therefore a useful sanity check rather than a strong rejection signal. Cover density is measured but not yet gated; target ranges need biome-specific playtest calibration before becoming validation failures.

This is not yet complete biome generation. It is the first working proof that geography can be rejected before players pay the voxel-write cost, using gameplay metrics rather than visual inspection alone.

---

## 8. Bottom line

The right geogen foundation is:

```text
causal geographic structure
+ climate-weighted ecology
+ gameplay suitability fields
+ tactical mission constraints
+ batched/streamed Roblox implementation
+ deterministic validation
```

Noise is a detail tool. Hydrology, slope, connectivity, cover, and mission structure are the actual game design.
