# AI architecture and optimization

This document synthesizes game-AI architecture research and Roblox-specific constraints into an implementation model for Galactic Force.

## Executive conclusion

The best architecture is a layered hybrid, not a single decision algorithm.

```text
Encounter/task layer
→ squad coordinator / blackboard
→ individual behavior execution
→ utility scoring inside bounded choices
→ low-level locomotion/combat state machines
→ minimal replication
→ client-side animation/VFX/audio
```

The main scaling rules are:

- do not run every NPC brain, sensor, path request, and cover query at full rate;
- centralize scheduling;
- use simulation LOD based on gameplay significance;
- treat raycasts, pathfinding, and cover queries as scarce resources;
- use cheap filters before expensive validation;
- replicate only player-visible state;
- measure before adopting advanced scaling techniques.

---

# 1. Architecture comparison

| Architecture | Strengths | Weaknesses | Recommended role |
|---|---|---|---|
| finite state machine / HFSM | explicit, predictable, easy to debug | transition explosion in complex behavior | low-level cycles: locomotion, reload, stunned, dead |
| behavior tree | modular, reactive, reusable, explicit | can become a giant unstructured tree | primary individual execution layer |
| utility AI | handles continuous tradeoffs | opaque tuning and surprising interactions | bounded choices: target, push/hold/fallback, cover scoring |
| GOAP | dynamic recombination of actions | search spikes, tooling/debug complexity, often overkill | not baseline; possible niche elite/agent use later |
| blackboard | shared memory and coordination | hidden coupling if overused | memory/coordination layer, not decision algorithm |
| hybrid | uses each tool where strongest | requires discipline | recommended |

## Important principle

These architectures are not competitors. The strongest systems combine them:

- behavior trees execute reactive behavior;
- utility scoring chooses among continuous alternatives;
- blackboards store memory and coordination;
- state machines handle stable low-level cycles;
- encounter/squad layers provide intent and pacing.

---

# 2. Recommended layered architecture

```text
EncounterDirector
    waves, objectives, pacing, reinforcement policy
    writes encounter/task state
        |
        v
SquadCoordinator  <--------------------+
    squad blackboard                   |
    confidence/morale                  |
    objective/frontline estimate       |
    role and cover/task assignment     |
        |                              |
        v                              |
AgentBrain                             |
    high-priority interrupts           |
    behavior tree or structured states |
    bounded utility selectors          |
    individual blackboard              |
        |                              |
        +------ PerceptionService ------+
        +------ TacticalQueryService
        +------ PathService
        |
        v
Server locomotion/combat validation
        |
        v
Minimal replication adapter
        |
        v
Client interpolation, animation, audio, VFX
```

## Encounter layer

Responsibilities:

- active NPC caps;
- waves/reinforcements;
- mission/encounter tasks;
- pacing;
- strategic objectives;
- maximum high-fidelity actor counts.

Examples of encounter tasks:

- hold objective;
- protect relay;
- sweep valley;
- reinforce stronghold;
- contain extraction zone;
- hunt last-known contact.

## Squad coordinator

Responsibilities:

- squad objective/posture;
- team role assignment;
- cover reservations;
- bounding/overwatch state;
- investigator/flanker caps;
- withdrawal and regrouping;
- shared target beliefs.

A useful squad blackboard shape is:

```lua
SquadBlackboard = {
    objectiveId = nil,
    assignedTask = nil,
    posture = "traveling",
    confidence = 0,
    primaryThreatBelief = nil,
    roleAssignments = {},
    coverReservations = {},
    suppressionUntil = 0,
    lastKnownEnemyPositions = {},
    reinforcementState = nil,
}
```

## Individual agent brain

Recommended order:

1. high-priority interrupts:
   - death;
   - stun;
   - damage reaction;
   - nearby explosion;
   - critical objective command;
2. behavior execution;
3. bounded utility selectors;
4. low-level locomotion/weapon state.

Individual agents decide:

- exact cover point;
- when to fire/reload;
- local self-preservation;
- whether assigned action is currently safe;
- immediate reaction to being damaged or flanked.

Squad orders should be overrideable by urgent survival needs.

---

# 3. Blackboard discipline

Use separate scopes:

| Scope | Examples | Owner |
|---|---|---|
| world/encounter | objective state, alert level, active waves | EncounterDirector |
| squad | threat beliefs, roles, morale, reservations | SquadCoordinator |
| agent | personal memory, health/ammo, behavior state | AgentBrain/services |
| replication | coarse client-visible state | replication adapter only |

Rules:

- blackboards are memory/coordination, not decision algorithms;
- use ordinary function calls inside one subsystem;
- use blackboards for information crossing subsystem/agent boundaries;
- timestamp important facts;
- define one writer per key;
- do not replicate internal blackboards.

---

# 4. Performance budgeting model

## Baseline constraint

Roblox server heartbeat is capped at 60 Hz. A full server frame is therefore 16.67 ms, and that budget includes physics, replication, scripts, player input, weapons, and engine work — not just AI.

## Suggested initial target

These are starting points, not universal standards:

| Budget | Initial target |
|---|---:|
| total NPC decision/perception/query Luau time | 1.5–2.5 ms p95 per server frame |
| engaged brain cadence | 8–12 Hz |
| engaged sight cadence | 6–10 Hz |
| near/alert brain cadence | 3–6 Hz |
| far/idle brain cadence | 0.5–2 Hz |
| squad coordinator cadence | 1–3 Hz |
| tactical queries | on demand/time-sliced |
| pathfinding | invalidation-driven |

Current Galactic Force behavior is closer to universal 5 Hz cognition plus every-frame locomotion. That is reasonable for active combat but not for every distant actor on a large battlefield.

## Cost equation

Measure real costs in milliseconds:

```text
cThink   = cost of one agent brain evaluation
cPercept = cheap perception filtering cost per candidate
cRay     = cost of one raycast in the real scene
cPath    = amortized cost/impact of one path computation
cCover   = cheap cost of one cover candidate evaluation
cMove    = cost of locomotion/steering update
```

Then estimate:

```text
thinksPerSec = sum(activeNPCsInTier * brainHz[tier])

raycastsPerSec =
      sum(activeNPCsInTier * sightHz[tier] * avgLOSChecksPerSight)
    + tacticalValidationRaysPerSec
    + weaponValidationRaysPerSec

scriptMsPerFrame =
      (thinksPerSec * cThink
    + candidateChecksPerSec * cPercept
    + raycastsPerSec * cRay
    + pathsPerSec * cPath
    + coverCandidatesPerSec * cCover
    + movementUpdatesPerSec * cMove) / 60
```

More useful is budget inversion:

```text
allowedRaycastsPerSec = rayBudgetMsPerFrame * 60 / measuredRayCostMs
allowedThinksPerSec = brainBudgetMsPerFrame * 60 / measuredThinkCostMs
```

Do not import benchmark numbers from another project. Measure in Galactic Force's real scenes.

---

# 5. Central scheduler

A central scheduler should process work in priority order:

```text
every heartbeat:
    1. urgent events: damage, death, explosion, stun, direct stimulus
    2. critical interrupts
    3. due high-significance brains/sensors
    4. tactical query slices
    5. low-priority/far agents if budget remains
    6. telemetry counters
```

## Scheduler rules

- stable phase offsets so actors do not synchronize;
- never skip death/damage/combat validation;
- degrade far/idle agents first;
- degrade tactical requery frequency before combat correctness;
- use hysteresis when changing LOD tiers;
- promote actors immediately on damage/alert/proximity/objective relevance;
- cap catch-up work so missed work cannot grow without bound.

---

# 6. Simulation LOD

A starting tier model:

| Tier | Meaning | Sight | Brain | Notes |
|---|---|---:|---:|---|
| 0 | engaged/high objective relevance | 6–10 Hz | 8–12 Hz | full tactics |
| 1 | near/recently alerted | 3–5 Hz | 4–6 Hz | full or simplified tactics |
| 2 | same region, not immediately relevant | 1–2 Hz or stimulus-only | 1–3 Hz | fewer rays, simpler movement |
| 3 | no player interaction soon | no regular LOS | 0.25–1 Hz or dormant | abstract patrol/idle |
| urgent | damaged/explosion/direct attack | immediate | immediate interrupt | overrides normal tier |

## Significance is not just distance

Useful significance inputs:

- active combat involvement;
- recent damage;
- objective relevance;
- distance to players;
- line-of-sight relevance;
- extraction/mission importance;
- recent perception events.

Distant garrisons should not consume the same budget as active combat squads.

---

# 7. Perception scheduling

Use separate channels:

| Sense | Implementation | Scheduling |
|---|---|---|
| damage/pain | direct event | immediate |
| explosion/grenade danger | event/radius notification | immediate or urgent slice |
| gunfire/hearing | event with radius/loudness | event-driven, no initial raycast |
| sight | range → cone/facing → exposure rays | scheduled by LOD |
| proximity/touch | very close check | low rate or event |
| squad-shared knowledge | delayed belief propagation | squad tick |

## Perception record shape

```lua
TargetRecord = {
    targetId = nil,
    visibleNow = false,
    awareness = 0,
    lastKnownPosition = nil,
    lastKnownVelocity = nil,
    lastSeenTime = 0,
    lastHeardTime = 0,
    lastStimulusType = nil,
    confidence = 0,
    threatScore = 0,
    source = "personal" -- or "squad"
}
```

A failed LOS check should mean “not currently visible,” not “target deleted.”

---

# 8. Raycast and tactical-query budgets

## Evaluation order

Always evaluate in this order:

1. generate/collect candidates;
2. reject with cheap Boolean tests;
3. score with cheap arithmetic;
4. raycast only the shortlist;
5. path check only if still needed.

## Tactical/cover data

Precompute or semi-precompute what can be known statically or semi-statically:

- position;
- protection direction/mask;
- high/low cover type;
- lean/fire capability;
- zone/region;
- nearby objective/lane metadata;
- dynamic ownership;
- reservation holder/expiry.

## Query order

```text
spatial broadphase
→ reject reserved/invalid points
→ cheap threat-direction test
→ cheap distance/path-region filters
→ score
→ raycast top few candidates
→ reserve selected point with lease
```

Reservations must expire on death, cancellation, or timeout.

## Roblox raycast implications

- raycasts are synchronous from Luau;
- use collision filters intentionally;
- reuse `RaycastParams` where appropriate;
- cap ray length;
- batch/time-slice across frames;
- server raycasts are required for authoritative perception/fire validation;
- do not rely on client LOS.

---

# 9. Pathfinding budget

Repath only when:

- destination moved beyond a meaningful threshold;
- path is blocked ahead;
- actor is stuck;
- objective changed;
- target belief changed materially;
- dynamic obstacle invalidated the route.

## Coalescing

Use shared or cached routing where possible:

- same agent + same quantized destination → reuse;
- same squad + same objective → shared corridor plus local offsets;
- same zone-to-zone route → cached high-level route;
- similar start positions → squad centroid/portal entry.

## Roblox-specific constraints

`PathfindingService` is useful but constrained:

- yielding computation;
- distance/node budget limits;
- black-box behavior;
- agent-parameter sensitivity;
- no arbitrary tactical navmesh edge-cost control.

Use it as local navigation, not as the whole tactical reasoning system.

For large maps, prefer:

```text
zone/portal route
→ local path segment
→ next segment
→ final local path
```

---

# 10. Spatial partitioning

For tens of actors, brute-force squared-distance checks may be cheap. The expensive parts are usually raycasts, pathfinding, instance mutation, and replication.

A uniform grid becomes useful when scaling:

- target/neighbor queries;
- sound propagation;
- cover lookup;
- squad neighbor maintenance;
- regional memory.

A simple grid is usually enough:

- cell size near common interaction radius;
- query neighboring cells;
- squared distances;
- low-frequency rebuild or incremental updates.

Do not build complex spatial structures before measurement.

---

# 11. Replication and network discipline

## Replicate

- NPC identity/archetype;
- transform/motion state needed for display;
- coarse action/posture state;
- health/death/status needed by gameplay;
- validated fire/impact/ability events;
- aim direction only if gameplay/readability requires it.

## Do not replicate

- perception records;
- awareness scores;
- utility scores;
- behavior internals;
- cover candidates;
- path arrays;
- squad confidence internals;
- debug state in production.

## Attributes and instances

Attributes/properties replicate automatically. They are not scratch memory.

Rules:

- dirty-check attribute writes;
- coalesce high-frequency counters;
- avoid continuous workspace attributes;
- use server-side tables for AI memory;
- use unreliable remotes only for cosmetic continuous data where drops are tolerable;
- use reliable events for critical discrete transitions.

## Client/server split

| Responsibility | Owner |
|---|---|
| spawning/lifecycle | server |
| health/damage/death | server |
| perception/memory | server |
| squad roles/cover reservations | server |
| path selection/movement commands | server |
| weapon validation | server |
| coarse state replication | server |
| animation playback | client |
| interpolation/smoothing | client |
| cosmetic aim/IK | client |
| muzzle/tracer/impact presentation | client |
| barks/audio presentation | client, driven by server events |

Animation timing should not be authoritative for damage. The server should validate using action state, timestamps, and geometry.

---

# 12. Memory and Luau implementation rules

Practical rules:

- create actor records with stable fields up front;
- use dense arrays for active actors;
- reuse scratch buffers where safe;
- avoid deep cloning in hot paths;
- avoid string concatenation/debug formatting in hot paths;
- do not store server-only cognition on replicated instances;
- clear references and disconnect events on teardown;
- measure memory rather than guessing.

Good native-codegen candidates later:

- cover scoring;
- spatial-grid maintenance;
- utility evaluation;
- numeric batch updates.

Poor candidates:

- thin wrappers around raycasts/pathfinding;
- instance mutation;
- replication-heavy code.

---

# 13. What not to optimize prematurely

## Full GOAP

Do not use GOAP for every soldier. Use it only if behavior truly requires dynamic recombination of actions rather than prioritized reactive selection.

## Utility-everything

Utility scoring should be bounded. If everything is a scored option, pacing and readability become opaque.

## Custom replication

Custom packed replication is a networking project. Do not attempt it before built-in replication is measured and proven insufficient.

## Parallel Luau everywhere

Parallel Luau may help coarse batches later, but actor-per-NPC is not a good starting architecture.

## Data-oriented rewrite

Luau does not provide C++-style memory control. Start with fewer allocations, stable shapes, fewer instance writes, and measured hot spots.

## Custom navmesh

Stock pathfinding plus zone/portal routing is enough unless pathfinding quality demonstrably blocks core design.

## Caching everything

Caches need precise keys, explicit lifetimes, behavioral tolerance for staleness, and invalidation tests.

---

# 14. Telemetry and debugging

## Runtime telemetry

Track mean/p95/p99 for:

- total server frame time;
- AI total ms;
- brain ms;
- perception ms;
- raycast count/ms;
- tactical query ms;
- path request count/failures/in-flight count;
- locomotion ms;
- attribute writes/sec;
- remote events/sec;
- replication send/receive;
- actors by LOD tier;
- skipped/deferred AI work;
- memory/GC pressure.

## Behavior health metrics

Track:

- state transitions/sec per NPC;
- behavior oscillation;
- stuck events;
- no-path events;
- repath reasons;
- cover reservation conflicts;
- agents with no valid target;
- target belief age;
- stimulus-to-reaction latency;
- squad role vacancy duration.

## Debug visualization

For selected NPC/squad:

- active state/branch;
- last transitions and reasons;
- squad role/objective;
- believed versus actual target position;
- perception cone/last-seen markers;
- confidence/suppression;
- current path;
- cover candidates and scores;
- cover reservations;
- squad frontline/roles.

Use client-side or Studio-only visualization. Do not create replicated debug parts for every actor in production.

## Decision-layer replay

Full deterministic replay is not realistic because physics, networking, streaming, and pathfinding are not fully deterministic. Instead:

1. record encounter seed;
2. record stimuli and decision inputs;
3. record selected actions and top scores;
4. replay the decision layer in a harness;
5. treat physics/pathing outputs as recorded external inputs unless testing those systems.

---

# 15. Recommended implementation order

1. central scheduler discipline;
2. actor LOD/significance tiers;
3. perception scheduling;
4. raycast/token budgets;
5. path invalidation rules;
6. replication minimization;
7. client animation/audio separation;
8. tactical/cover data layer;
9. squad coordination improvements;
10. advanced scaling only after profiling.

---

# 16. Bottom line

The optimization lesson is not “make AI simpler.”

It is:

> spend full-fidelity computation only where the player can perceive it, and spend the savings on readable behavior in active combat.

For Galactic Force, the correct near-term path is incremental hardening of the existing hybrid architecture — not a rewrite.
