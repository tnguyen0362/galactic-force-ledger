# Recommended terrain rework plan

This document converts the Helldivers case study and the Galactic Force audit into a practical implementation plan.

## Core recommendation

Do not begin by adding more biome content.

Begin by making the existing terrain architecture coherent:

```text
one canonical generation path
+ one authoritative biome definition
+ formal tactical mission-site stamps
+ active validation metrics
+ independent environmental conditions
+ dynamic weather events
+ biome-specific gameplay mechanics
```

The first content milestone should be a fully systemic Jungle, not a new biome.

---

# 1. Target architecture

## Recommended high-level pipeline

```text
mission seed / operation intent
→ BiomeDefinition selection
→ macro terrain generation or analysis
→ spatial skeleton and route candidates
→ required tactical-site placement
→ mission-site stamp insertion
→ terrain blending/support
+ functional scatter
→ validation and repair
→ environmental-condition selection
→ dynamic weather initialization
→ final gameplay/navigation outputs
```

## Canonical hybrid model

Use the existing strengths in this combination:

```text
GeoGen real-world macro terrain
+ BiomeDefinition-driven material/ecology/feature layer
+ Battlefield validation and placement metrics
+ OperationService mission-layout logic
+ formal MissionSite stamp contracts
+ independent Weather/Condition systems
```

GeoGen should provide coherent natural geography. Battlefield logic should provide tactical validation and placement discipline. OperationService should provide mission meaning. Biome definitions should bind all of it together.

---

# 2. Architectural decisions needed first

## Decision 1: canonical terrain authority

Choose whether the canonical path is:

1. GeoGen as base terrain plus tactical validation/placement overlays;
2. Battlefield v2 as the main generator;
3. a deliberate hybrid where GeoGen supplies macro terrain and Battlefield logic supplies validation/layout.

Recommendation: **option 3**.

## Decision 2: fate of Battlefield v2

Either:

- repair the feature-flag ordering and make it activatable; or
- port its validation/placement systems into the active path and retire the duplicate generator.

Do not leave it in the current ambiguous state.

## Decision 3: fate of legacy corridor fallback

Either:

- keep it only as an isolated test harness; or
- formally retire it from mission generation.

## Decision 4: boot authority

Consolidate world booting so one module owns the sequence. Currently generation responsibility is split among `Mission.luau`, `TerrainService`, and unused/partial `MissionServerInit` orchestration.

---

# 3. Authoritative biome schema

Create a single `BiomeDefinition` schema that all systems consume.

## Proposed top-level shape

```lua
export type BiomeDefinition = {
    id: string,
    displayName: string,

    terrain: {
        landformArchetypes: { string },
        foundationWeights: { [string]: number }?,
        materialRules: any,
        featureGenerators: { string },
        validation: any,
    },

    ecology: {
        canopyBudget: number,
        midBudget: number,
        scrubBudget: number,
        groundBudget: number,
        rockBudget: number,
        logBudget: number,
        forestScale: number,
        treeline: number,
        moistureRules: any,
    },

    presentation: {
        lighting: any,
        atmosphere: any,
        terrainPalette: any,
        skybox: string?,
        ambientAudio: string?,
    },

    traversal: {
        surfaceModifiers: any,
        movementHazards: { string },
        waterRules: any?,
    },

    conditions: {
        allowed: { string },
        weights: { [string]: number },
        forbidden: { string }?,
    },

    hazards: {
        localFlora: { string },
        globalEvents: { string },
    },

    supportInteraction: {
        canopyBlocksOrbital: boolean?,
        visibilityInterference: number?,
        supportRules: any,
    },

    factionOverlays: {
        allowed: { string },
        weights: { [string]: number }?,
    },
}
```

The exact implementation can evolve, but the important point is that one schema owns biome truth.

## Required taxonomy reconciliation

Create one authoritative id set and map legacy names into it.

Example:

```text
jungle
forest
tundra
arid
industrial
volcanic_legacy?
```

Then map:

- campaign `forest` → `forest`
- campaign `frost` → `tundra`
- campaign `iron` → `industrial`
- battlefield `Frozen` → `tundra`
- battlefield `Highland` → terrain archetype, not biome

Do not let strategic labels and runtime labels diverge silently.

---

# 4. Terrain-layer model

Do not model terrain as only a biome enum.

Use layers.

## Layer 1: base biome

What the place physically/ecologically is.

Examples:

- jungle;
- tundra;
- arid;
- industrial.

## Layer 2: mission condition

Mission-scale independent modifiers.

Examples:

- ion interference;
- heavy rain;
- extreme cold;
- seismic activity;
- electromagnetic storm.

## Layer 3: transient weather event

Time-varying events with lifecycle.

Examples:

- approaching monsoon;
- active dust storm;
- passing blizzard;
- fire front.

## Layer 4: tactical stamp

Authored/parameterized combat/objective spaces.

Examples:

- stronghold;
- extraction zone;
- artillery site;
- comms relay;
- supply cache.

## Layer 5: faction overlay

How the enemy transforms the terrain.

Examples:

- Ascendancy occupation;
- artillery entrenchment;
- minefields;
- industrial extraction;
- biological infestation.

## Layer 6: narrative mutation

Campaign-level transformations.

Examples:

- scorched front;
- blighted jungle;
- ruined industrial zone;
- occupied infrastructure corridor.

## Layer 7: underground/interior layer

Not required immediately, but important in the long-term model.

Examples:

- caves;
- tunnels;
- bunkers;
- factory interiors;
- hive-like spaces.

---

# 5. Mission-site stamp contract

Formalize mission sites as tactical stamps.

## Minimum metadata

```lua
export type MissionSiteStamp = {
    kind: string,
    footprintRadius: number,
    footprintShape: string,
    maxSlopeCenter: number,
    maxSlopeFootprint: number,
    validRotations: { number }?,
    entrances: {
        {
            direction: string,
            width: number,
            required: boolean?,
        }
    },
    interiorClearance: number,
    exteriorClearance: number,
    navClearanceRadius: number,
    interactionClearanceRadius: number,
    coverBudget: number,
    landmarkHeight: number?,
    requiresLineOfSightBreak: boolean?,
    requiresHighGroundNearby: boolean?,
    spawnMarkers: boolean,
    patrolRoutes: boolean,
    performanceTier: number,
}
```

## Validation checks

Each placed stamp should verify:

- all required entrances reachable;
- interaction points unobstructed;
- enemy spawn markers valid;
- largest enemy agent can navigate;
- no spawn inside collision;
- no accidental dead end unless intentional;
- enough cover for intended combat style;
- extraction is not trapped behind one unavoidable choke;
- long-range exposure does not invalidate the objective design;
- edge clearance from other installations is respected.

## Debug visualization

Build visualization before expanding content:

- stamp footprint outlines;
- entrance corridors;
- spacing rings;
- route graphs;
- validation failures;
- cover markers;
- sightline samples;
- enemy navigation paths.

---

# 6. Environmental-condition system

Create a mission-condition system independent of biome.

## Proposed condition shape

```lua
export type MissionCondition = {
    id: string,
    displayName: string,
    description: string,

    visibility: {
        playerMultiplier: number?,
        enemyVisualMultiplier: number?,
        enemySensorMultiplier: number?,
    }?,

    movement: {
        playerMultiplier: number?,
        enemyMultiplier: number?,
        staminaMultiplier: number?,
    }?,

    support: {
        targetingDelayMultiplier: number?,
        disablesTypes: { string }?,
        interferencePattern: any?,
    }?,

    weapons: {
        heatBuildupMultiplier: number?,
        coolingMultiplier: number?,
        rateOfFireMultiplier: number?,
    }?,

    lifecycle: {
        warningSeconds: number,
        activeSeconds: number,
        decaySeconds: number,
        cooldownSeconds: number,
    }?,
}
```

## Design rules

1. Visual intensity must match mechanical intensity.
2. Effects should normally apply to both sides unless explicitly justified.
3. Conditions should have counterplay.
4. UI should explain active state, duration, magnitude, and counters.
5. Permanent mission-long debuffs should be rarer than dynamic phased conditions.

## Initial conditions to implement

Start small:

1. **Heavy Rain**
   - visibility reduced for both sides;
   - some audio masking;
   - cosmetic rain/atmosphere tied to mechanical state.

2. **Ion Interference**
   - support targeting delayed or intermittently unavailable;
   - enemy scanning/communication also degraded;
   - clear warning and active timer.

3. **Extreme Cold** or **Heat Haze** only if the game has mechanics that meaningfully interact with them.

Do not implement environmental conditions as empty stat noise.

---

# 7. Vegetation and cover semantics

Separate vegetation into functional categories.

## Category model

```text
hard cover
  stops projectiles and movement

soft concealment
  reduces visual detection but does not stop projectiles

movement-friction vegetation
  slows movement and may or may not conceal

hazard flora
  damages, explodes, slows, emits gas, or creates smoke

cosmetic vegetation
  visual only, explicitly no gameplay effect
```

## Jungle proof-of-concept rules

Proposed first-pass semantics:

### Dense canopy foliage

- visual obstruction;
- soft concealment volumes;
- limited interference with high-angle support;
- not necessarily hard projectile cover.

### Tree trunks

- hard projectile/movement cover.

### Heavy undergrowth

- movement friction;
- soft concealment when player is inside;
- unsuppressed firing reduces concealment benefit.

### Hazard plant

Choose one simple readable hazard:

- explosive thorn pod;
- smoke spore plant;
- slowing root mass.

Do not implement all hazard ideas at once.

---

# 8. Biome identity plan for Veyra-7

Each biome should have one dominant mechanical identity.

## Jungle

**Core question:** can we use concealment without losing orientation?

Mechanics:

- dense foliage concealment;
- undergrowth movement friction;
- canopy support interference;
- short sightlines;
- rain/monsoon conditions;
- ambush-heavy enemy interactions.

## Tundra

**Core question:** can we cross exposed terrain efficiently?

Mechanics:

- snow movement friction;
- occasional ice/slip surfaces;
- strong long sightlines;
- blizzard visibility compression;
- cold interaction with equipment if meaningful.

## Arid

**Core question:** can we survive exposure and heat?

Mechanics:

- long sightlines;
- sparse cover punctuated by rocks/mesas;
- heat/stamina or visibility shimmer;
- dust storms;
- canyon/rock-cover route choices.

## Industrial

**Core question:** can we control hard cover and confined lanes?

Mechanics:

- man-made hard cover;
- interior/warehouse/factory-like spaces;
- smoke/dust;
- vertical structures;
- support occlusion;
- hazardous debris/chemical zones.

## Important pacing rule

Not every biome should be equally oppressive. Emotional range matters:

- jungle = tense/paranoid;
- tundra = exposed/physical;
- arid = harsh/cinematic;
- industrial = claustrophobic/tactical.

At least some missions should feel comparatively calm so intensity has contrast.

---

# 9. Validation gates

## Gate A: architecture validation

Before implementation:

- canonical generation path documented;
- feature-flag behavior corrected;
- boot ownership clarified;
- biome taxonomy schema agreed.

## Gate B: biome asset validation

For each biome:

- required species exist for each intended role;
- missing-role behavior is explicit;
- no accidental low-quality fallback where owner expects authored-only assets;
- manifest matches live DataModel reality.

## Gate C: generation validation

For every seed:

- terrain write completes;
- terrain analysis completes;
- anchors satisfy spacing;
- operation sites satisfy clearance;
- all objectives/extraction reachable;
- vegetation budget within target;
- generation time within budget.

## Gate D: tactical validation

For every operation:

- route length within envelope;
- alternate route exists where required;
- objectives have required entrance count;
- stronghold/extraction not degenerate;
- hard-cover/soft-cover mix matches intended combat;
- largest enemy navigation succeeds.

## Gate E: environmental validation

For every condition:

- visual state matches mechanical state;
- enemy/player effects are correctly applied;
- lifecycle transitions work;
- UI state is accurate;
- stacked effects stay within oppression budget.

## Gate F: performance validation

- memory budget;
- terrain write time;
- vegetation count;
- replicated object count;
- streaming behavior;
- low-end visual tier behavior.

---

# 10. Implementation phases

## Phase 0 — documentation and decision lock

Deliverables:

- canonical architecture decision;
- biome taxonomy decision;
- stamp contract draft;
- validation metric list.

## Phase 1 — architecture cleanup

Tasks:

1. repair `GF_BattlefieldGen` integration or explicitly retire duplicate path;
2. consolidate boot ownership;
3. remove/retire legacy fallback ambiguity;
4. create initial `BiomeDefinition` registry;
5. map all legacy biome labels into the registry.

## Phase 2 — mission-site stamp foundation

Tasks:

1. define stamp metadata contract;
2. annotate stronghold/extraction/prerequisite sites;
3. implement validation probes;
4. add debug visualization for footprints/routes/clearance.

## Phase 3 — jungle mechanical proof

Tasks:

1. implement dense-foliage soft-concealment volumes;
2. implement undergrowth movement friction;
3. define canopy/support interaction rules;
4. implement one hazard plant or environmental hazard;
5. connect rain/fog visibility to enemy perception;
6. test against multiple enemy archetypes.

## Phase 4 — dynamic weather and conditions

Tasks:

1. implement condition lifecycle;
2. implement UI state/warnings;
3. implement heavy rain;
4. implement ion interference;
5. validate bilateral enemy/player effects.

## Phase 5 — terrain-material biome awareness

Tasks:

1. make material assignment biome-aware;
2. add moisture/feature masks where appropriate;
3. implement biome-specific terrain palettes beyond recoloring;
4. prototype one feature generator per biome if needed.

## Phase 6 — faction overlays

Tasks:

1. define Ascendancy occupation overlay rules;
2. vary outpost dressing/fortification by biome;
3. connect faction overlays to mission generation and terrain features.

## Phase 7 — additional biomes

Only after jungle proves the framework:

1. Tundra traversal/visibility proof;
2. Arid exposure/dust proof;
3. Industrial hard-cover/support-occlusion proof.

---

# 11. Immediate milestone recommendation

## Milestone: systemic jungle vertical slice

Goal:

> Prove that one biome can affect terrain, movement, visibility, enemy perception, support use, and mission decision-making through clear rules.

Minimum acceptable feature set:

1. dense foliage soft concealment;
2. undergrowth movement friction;
3. rain as a real bilateral visibility condition;
4. one local jungle hazard;
5. canopy interaction with at least one support class;
6. mission-site stamps validated inside jungle terrain;
7. debug overlay showing concealment/weather/perception state.

If this works, the terrain-rework framework is real. If it does not, adding more biomes will only multiply the confusion.

---

# 12. Success criteria

The rework is successful when a player can answer these questions without opening external documentation:

- What biome am I in?
- What is dangerous about it?
- What is useful about it?
- How does it change movement?
- How does it change visibility?
- How does it change enemy detection?
- How does it change support abilities?
- What counterplay did I choose?
- Why did the squad choose to fight, sneak, wait, or extract?

And the engine can answer:

- Was this terrain generated within validation envelopes?
- Are all objectives reachable?
- Are stamps spaced and blended correctly?
- Are biome assets complete?
- Are weather mechanics synchronized with their visuals?
- Is the mission within performance budgets?

---

# 13. ARC Raiders addendum: stable geography, decision density, and extraction topology

The ARC Raiders case study adds a second reference model that complements rather than replaces the Helldivers-derived plan.

Helldivers 2 primarily teaches:

```text
semi-procedural battlefield assembly
+ systemic biome/hazard mechanics
+ authored tactical stamps
```

ARC Raiders primarily teaches:

```text
persistent/semi-persistent authored geography
+ dynamic mission state inside that geography
+ terrain as information/exposure/commitment economy
```

## Additional principles to incorporate

### 1. Prefer semi-stable spatial skeletons where practical

Purely regenerated terrain prevents players from building deep spatial mastery. Galactic Force does not need static MMO-like maps, but it should consider stable or semi-stable macro-regions with changing mission state.

Candidate structure:

```text
stable macro terrain / route skeleton
+ rotating objective sites
+ changing faction occupation
+ dynamic weather/conditions
+ changing extraction availability
+ variable patrol/value intensity
```

### 2. Rotate state rather than relying only on regeneration

A strong Veyra-7 region can remain fresh through changes in:

- enemy occupation;
- objective selection;
- extraction routes;
- weather lifecycle;
- access to caves/interiors/subregions;
- support interference;
- patrol density and composition;
- local resource/objective value.

This is a middle ground between Helldivers-style mission regeneration and ARC Raiders-style persistent extraction arenas.

### 3. Build decision density, not merely visual density

A jungle, base, or interior is dense only if it creates decisions:

- fast/open versus slow/concealed approach;
- loud breach versus quiet bypass;
- high-ground information versus low-ground concealment;
- hold objective versus rotate early;
- noisy support use versus silent manual execution.

Prop count alone does not create tactical depth.

### 4. Treat sound as gameplay information and cost

Important state-based sounds should be distinct and readable:

- enemy type/state;
- extraction activation;
- heavy movement;
- support weapon preparation;
- weather transitions;
- wildlife/ambient alarms;
- machinery and doors.

Where stealth or enemy reaction matters, player noise should also be meaningful.

### 5. Evaluate cover as information, not only protection

Because Galactic Force is third-person, cover can provide information before exposure. Stamp validation should consider:

- who can observe an entrance before entering;
- whether defenders receive unavoidable free information;
- whether attackers have alternate routes or utility;
- whether cover creates stalemates rather than tactical choices.

### 6. Preserve vertical cost

High ground should provide information and overwatch, but should not be free power. Costs can include:

- exposure/silhouette;
- long or noisy descent;
- predictable exits;
- limited retreat routes;
- stamina/traversal cost;
- vulnerability while climbing or descending.

### 7. Prototype branching extraction topology

The current plan already treats extraction as a mission-critical tactical stamp. ARC Raiders suggests extending it into a route-choice system:

```text
multiple possible extraction sites or modes
+ different noise/time/resource costs
+ extraction availability changes over mission time
+ terrain/biome-specific extraction infrastructure
+ counterplay built into every extraction arena
```

For co-op PvE, pressure should not require full extraction-shooter inventory loss. It can instead use mission rewards, casualty/reinforcement pressure, time-limited objectives, support availability, enemy escalation, or narrative consequences.

Possible extraction profiles:

| Profile | Cost | Benefit | Risk |
|---|---|---|---|
| Loud public extraction | time and noise | reliable/available | enemy escalation and exposure |
| Quiet prepared extraction | resources/objective completion | reduced attention | limited availability or long setup |
| Improvised emergency extraction | high cost or penalty | escape valve | reduced rewards or increased casualties |

### 8. Test worst-case information parity

Mechanically relevant readability must survive:

- darkness;
- rain/fog;
- dense vegetation;
- low graphics settings;
- mobile/small displays;
- heavy combat audio;
- vertical occlusion.

If foliage, darkness, or sound cues are part of gameplay, quality settings must not silently delete them.

## Updated combined target model

```text
GeoGen / semi-stable macro terrain
+ authoritative BiomeDefinition
+ Battlefield-style tactical validation
+ formal mission-site TacticalStamps
+ stable landmarks and route skeletons
+ dynamic mission conditions
+ dynamic weather events
+ faction occupation overlays
+ rotating objective/value/enemy states
+ branching extraction topology
+ mechanically meaningful concealment/traversal/audio
```

The first implementation priority remains the same: unify the architecture and prove Jungle as a systemic biome. ARC Raiders primarily changes the longer-term frame: terrain should be a persistent strategic object whose mission state changes, not merely a disposable generated backdrop.

---

# 14. Final principle

The terrain rework should not aim to imitate Helldivers or ARC Raiders content. It should aim to inherit the deeper design discipline:

> Terrain is a systemic participant in combat, not a backdrop.

The fastest path there is not more content. It is one coherent pipeline, one systemic biome proof, and validation strong enough to trust the generator.
