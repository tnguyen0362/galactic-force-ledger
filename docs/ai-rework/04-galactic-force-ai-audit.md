# Galactic Force AI audit

This document summarizes the current state of Galactic Force infantry, squad, boss, reinforcement, locomotion, perception, and animation systems.

Audit target: `game-mirror/playtest1_current`

## Executive assessment

Galactic Force already has a sophisticated infantry-AI foundation. It includes evidence-accumulation perception, target memory with uncertainty, fuzzy hearing, squad blackboards, reaction delays, projectile flight, suppression, bounding overwatch, cover evaluation, causal reinforcement requests, regional memory, asynchronous pathfinding, and client-side procedural animation.

The largest problems are not missing features. They are:

1. replication and CPU budget risk from contact-report remotes, attribute writes, frequent CFrame updates, and bursty cover raycasts;
2. inconsistent information boundaries, especially for bosses, damage reactions, and gunfire identity;
3. config/implementation drift around elite roles, visual cones, accuracy values, and public states;
4. parallel spawn/control paths outside parts of the encounter economy;
5. `EnemyService.luau` becoming a very large central god object.

The correct response is hardening and consolidation, not replacement.

---

# 1. Architecture map

## Boot and ownership

Relevant files:

- `ServerScriptService/GF/Main.luau`
- `ServerScriptService/GF/Services/EnemyService.luau`
- `ServerScriptService/GF/Services/StationService.luau`
- `ServerScriptService/GF/Services/EncounterDirector.luau`

`Main.luau` starts core services. `StationService` resets mission state, clears old enemies, resets encounter state, and begins a new mission/deployment cycle.

## Infantry actor pipeline

`EnemyService.spawn(enemyId, position)`:

- loads enemy config;
- ground-probes spawn position;
- builds a kinematic model;
- applies difficulty-scaled stats;
- creates an actor record containing perception, locomotion, combat, and squad state.

Actors are CFrame-stepped rather than ordinary Humanoid physics actors.

## Runtime loops

`EnemyService` currently uses two major Heartbeat loops:

1. locomotion every frame;
2. decisions at a nominal 5 Hz, with per-actor jitter.

A separate relay/officer scan runs every 0.5 seconds.

## Perception

`NPCPerception.luau` implements:

- evidence accumulation;
- visual memory confidence decay;
- uncertainty growth;
- bounded extrapolation;
- fuzzy hearing;
- report confidence caps;
- timestamp-preserving reports.

This is one of the strongest parts of the codebase.

## Locomotion/navigation

`NPCLocomotion.luau` implements:

- acceleration/deceleration;
- bounded turning;
- braking arrival;
- slope refusal;
- maximum vertical step;
- rate-limited vertical contact;
- stuck detection.

`NPCNavigation.luau` provides asynchronous pathfinding discipline:

- no `ComputeAsync` inside decision loops;
- concurrency cap;
- per-agent cooldown;
- destination/path cache;
- distance limits;
- queue caps.

## Squads

`NPCSquads.luau` owns squad-level state:

- membership/roles;
- reports;
- cover reservations;
- formation slots;
- bounding phase;
- flanker exclusivity;
- casualty cues;
- squad mission state;
- grenade cooldowns;
- reinforcement composition.

## Encounter pacing

`EncounterDirector.luau` owns:

- active caps;
- token economy;
- alert/phase state;
- spawn validation;
- telegraphed waves;
- patrol/garrison placement;
- extraction pressure;
- reinforcement policy interactions.

## Regional memory

`NPCOperations.luau` adds regional theater memory:

- contacts;
- casualties;
- reinforcement commitments;
- local squad losses;
- recent activity;
- quiet/cautious/engaged/aftermath posture.

## Presentation

`EnemyAnimClient.luau` performs client-side procedural animation using replicated motion/state. The server does not animate joints directly.

## Bosses and special actors

Bastion, Veyr, BastionTank, and LeviathanWalker are not ordinary infantry actors. They use bespoke control loops and do not participate fully in the infantry perception/navigation/squad architecture.

---

# 2. Behavior inventory

## Strategic and encounter behavior

Confirmed behaviors include:

- recon/contact/assault/extraction phase transitions;
- event wave queue caps;
- off-screen spawn validation;
- extraction pressure;
- telegraphed wave arrival;
- reinforcement squads receiving fuzzed objective areas rather than exact player positions;
- regional memory influencing reinforcement size/cost/timing.

## Infantry noncombat behavior

Confirmed behaviors include:

- patrol loops;
- scan pauses;
- regional aftermath checks;
- investigate movement;
- anti-stacking investigation slots;
- bounding investigation;
- nondamaging suppression lanes while investigating;
- bounded search around last-known positions;
- return/guard behavior;
- squad mission completion;
- casualty discovery;
- stuck recovery;
- EMP stun.

## Communication and reinforcement

Confirmed behaviors include:

- direct sightings posted to squad blackboards;
- delayed radio sharing to nearby actors;
- scout beacon channels;
- cancellation of beacons by damage/acquiring target;
- officer relay calls;
- reinforcement requests routed through `EncounterDirector`.

## Combat behavior

Confirmed behaviors include:

- reaction delay;
- target persistence;
- flanking lane scoring;
- object-aware cover evaluation;
- formation approach;
- bounding overwatch;
- preferred range;
- minimum-comfort fallback;
- reload rhythm;
- simultaneous-shooter limits;
- suppression impulses/decay;
- physical projectile flight;
- imperfect target lead;
- obstruction validation;
- temporally correlated aim error;
- facing gates;
- telegraphed grenades;
- officer sweep attacks;
- sentry/structure attacks;
- corpse persistence/caps.

## Boss behavior

Bastion and Veyr currently use bespoke nearest-player logic with exact target positions, weighted or phase-based attacks, telegraphs, and their own update loops.

They do not use the infantry perception architecture.

---

# 3. Realism strengths

## Legitimate-information infantry memory

Infantry generally act on perception records rather than raw hidden player positions. This is the strongest realism foundation in the project.

## Continuous rather than binary detection

Evidence accumulation accounts for exposure, distance, facing, movement, and alertness.

## Honest report aging

Reports preserve timestamps, cap confidence, and enforce uncertainty.

## Systemic tactical behavior

Cover, flanking, preferred range, suppression, bounding, and withdrawal emerge from shared machinery rather than isolated scripts.

## Physical and interruptible fire

Enemy fire uses windup, facing gates, projectile speed, imperfect lead, obstruction checks, and delayed hit resolution. Players can break LOS, use cover, or dodge.

## Constrained movement

Movement has inertia, turn limits, slope constraints, vertical limits, and stuck recovery.

## Causal reinforcements

Scout beacons and officer relay calls feed a director-mediated reinforcement pipeline. Waves are telegraphed and spawn off-screen where validation succeeds.

## Regional rather than global memory

Regional cells mean one valley's fight does not automatically alert the entire map.

## Instrumentation

The codebase already exposes unusually useful hooks:

- AI tick timings;
- hit/miss telemetry;
- navigation queue stats;
- wave block reasons;
- stuck counters;
- projectile/grenade counters;
- dev bridge commands.

---

# 4. Realism and information-boundary gaps

## 4.1 Bosses do not use infantry perception rules

Bastion and Veyr primarily target the nearest live player using exact positions.

This creates two rulesets:

```text
infantry: observe, infer, remember
bosses: know where the player is
```

Bosses need an explicit sensor/memory abstraction even if it is simpler than infantry perception.

## 4.2 Damage reveals too much shooter knowledge

Damage currently gives strong shooter identity/location knowledge, even when the shot is long-range or plausibly ambiguous.

Pain direction is plausible. Near-exact identity/location is often not.

## 4.3 Gunfire identity/loudness is oversimplified

Gunfire hearing currently uses broadly uniform logic and can associate sound with a specific player too strongly. Weapon loudness/suppression, environment, and acoustic context are not meaningfully modeled.

The weapon display-named “Suppressor” is not mechanically suppressed in the current model.

## 4.4 Visual-cone implementation conflicts with older comments

Legacy comments describe narrower/all-around-alert behavior, but active perception uses a wide peripheral model and alertness mainly affects detection speed.

The implementation may be valid, but the rule needs to be chosen and documented consistently.

## 4.5 Officer relay trigger is weakly causal

Officers can call reinforcements primarily because they are near a relay, not necessarily because they possess meaningful awareness of the players or an alarm condition.

## 4.6 Operation route patrols can materialize on proximity

Some patrols spawn when players approach rather than being persistent, pre-validated, or visibly traveling through the world.

This weakens the fiction of pre-existing occupation.

## 4.7 Grenade stillness uses exact velocity

The grenade logic reads precise velocity rather than perceptually inferring stillness. This is not hidden-position omniscience because the target is visible, but it is machine-precise measurement.

## 4.8 Visual observation uses exact velocity

Visible observations include exact velocity rather than noisy perceptual estimates.

## 4.9 Radio propagation is spatially simple

Reports propagate broadly by distance without strong modeling of radio network, terrain interference, or squad affiliation. The information remains uncertain, but distribution is promiscuous.

## 4.10 Contact reporting lacks persistence cancellation

The report closure checks whether the reporter remains alive but does not fully implement the documented lost-contact cancellation behavior.

## 4.11 Elite roles do not map to intended tactical archetypes

Spectre/Revenant-style elite enemies currently fall back to default tactical/locomotion profiles because their ids are not mapped to specialized archetypes.

## 4.12 `hitProb` is dead configuration

Authored hit-probability values exist in enemy configs but are not used by the actual sigma/acquisition/projectile accuracy system.

## 4.13 Public states can mislead clients and debugging

Some state labels do not match actual behavior:

- stationary shooters may read as `Advance`;
- `Retreat` appears unreachable or inconsistently assigned;
- configured behavior strings do not align cleanly with public behavior checks.

This reduces the reliability of animation posture and live validation.

---

# 5. Performance strengths

## Strong existing pieces

- asynchronous pathfinding queue;
- staggered cognition;
- spatial broadphase for players;
- foliage concealment caching;
- cheap filters before expensive checks;
- client-side animation;
- projectile/fire telemetry.

These should be preserved.

---

# 6. Performance risks

## 6.1 Contact-report spam

When an actor sees a target, the contact-report flow can repeat every think tick:

- squad blackboard write;
- `EnemyAction` remote;
- delayed closure allocation;
- actor scan.

At multiple enemies and 5 Hz, this becomes significant CPU/network churn.

## 6.2 Attribute-write churn

Frequent writes include:

- AI state;
- target position;
- perception confidence;
- squad role;
- regional counters;
- boss health/phase;
- debug counters.

Some engine filtering may exist, but replication cost should not be assumed away.

## 6.3 Cover raycast bursts

A single cover evaluation can generate many overlap results and multiple rays per candidate. Multiple actors entering combat together can create spikes.

## 6.4 No simulation tiering

Every actor is considered by the same broad decision cadence and locomotion loop regardless of player relevance.

This is especially costly for distributed operation garrisons.

## 6.5 Operation spawns outside ownership accounting

Operation garrisons/patrols are spawned directly and are not consistently marked or accounted for in the same placement/reinforcement ownership model.

## 6.6 Locomotion-loop allocation

The locomotion loop allocates ignore lists and neighbor tables at high frequency, creating steady GC pressure.

## 6.7 Server CFrame writes every frame

Every active actor writes root CFrame every frame. Movement replication cost should be measured at population scale.

## 6.8 Client animation cost is uncapped

The client animation system poses every rig every frame without distance/offscreen LOD.

## 6.9 Relay workspace scan

When relay objects are not cached, the officer-call system can scan workspace descendants repeatedly.

## 6.10 Boss VFX bursts

Mortar/explosion effects create bursts of parts and replicated visual work. This is acceptable for a boss if bounded, but it needs measurement.

---

# 7. Coupling and technical debt

## `EnemyService` god object

`EnemyService.luau` currently owns too many concerns:

- model construction;
- actor lifecycle;
- perception integration;
- target selection;
- patrol/search/investigate behavior;
- cover/flank/bounding decisions;
- projectile combat;
- reload/suppression;
- grenades;
- officer relay logic;
- structure attacks;
- death/corpses;
- scheduling;
- debug instrumentation.

This raises regression risk.

## Circular/dynamic requires

`EnemyService`, `EncounterDirector`, and `CombatService` have runtime coupling through dynamic requires. This avoids immediate module cycles but preserves tight coupling.

## Self-starting boss modules

Bastion and Veyr connect Heartbeat loops at module load. This differs from explicit service lifecycle management and makes import order significant.

## Parallel/unused systems

Examples include:

- `PathThrottle` parallel to active navigation throttling;
- `AttackScheduler` parallel to bespoke boss attack logic;
- unused legacy visibility helpers;
- stale perception constants/comments.

## Configuration drift

Examples:

- `hitProb` authored but unused;
- elite ids mapped to default behavior;
- behavior strings inconsistent with state checks;
- comments no longer matching reinforcement routing;
- fixed reinforcement accounting estimates rather than exact wave composition.

---

# 8. What to validate live

## Server CPU and raycasts

Measure with 0/8/32/64 actors:

- AI tick mean/p95/max;
- raycasts/sec by category;
- navigation queue depth;
- locomotion-loop cost;
- cover-search spikes;
- decision-loop distribution.

## Network/replication

Measure:

- remote events/sec;
- attribute writes/sec;
- replication KB/sec;
- transform replication cost;
- whether same-value attribute writes are filtered.

## Perception behavior

Validate:

- time-to-detect by distance/exposure/motion;
- actual peripheral field;
- foliage concealment effect;
- hearing precision;
- visual memory decay;
- target abandonment timing.

## Information honesty

Test:

1. fire once, break LOS, relocate;
2. damage from long range;
3. damage through concealment;
4. suppressed versus unsuppressed weapons;
5. break contact immediately after a report starts.

Expected behavior should involve old/fuzzy positions, not exact hidden tracking.

## Accuracy calibration

Use hit/miss telemetry to validate:

- hit rate by difficulty;
- stationary versus strafing targets;
- projectile lead behavior;
- first-exposure versus sustained tracking;
- suppression contribution.

## Tactical coherence

Validate:

- one-flanker invariant;
- flank lanes prefer concealment;
- cover positions do not stack;
- bounding teams alternate;
- suppression affects peeking/movement;
- withdrawal uses cover rather than rout;
- reload cycles stagger.

## Navigation robustness

Stress:

- steep slopes;
- rocks/trunks;
- narrow passages;
- separated squad members;
- large squads converging on objectives.

## Wave fairness

Validate:

- ETA accuracy;
- spawn positions invisible;
- no open-terrain pop-in;
- waves seek fuzzed objectives rather than hidden players;
- active cap/budget behavior.

## Operation mode

Validate:

- route patrol appearance;
- garrison spawn placement;
- total live actor counts;
- interaction with reinforcement accounting;
- behavior of distant garrisons.

## Boss fairness/performance

Validate:

- aggro before plausible detection;
- hidden-target tracking;
- mortar/laser frame spikes;
- health attribute update cost;
- summon behavior and population accounting.

## Client animation

Measure:

- animation ms/frame at high enemy counts;
- visual/server mismatch;
- interpolation latency;
- posture correctness;
- foot skating/gait artifacts.

---

# 9. Prioritized recommendations

## P0 — fix first

### 1. Throttle contact reports

Report only on meaningful changes:

- first detection;
- target change;
- significant elapsed time;
- significant position delta.

Cap concurrent transmissions and implement lost-contact cancellation.

### 2. Create an attribute/replication budget

- dirty-check state/role/confidence;
- write target positions only on meaningful change;
- coalesce counters;
- reduce boss health update frequency;
- measure actual replication.

### 3. Budget cover raycasts

- cap scored candidates;
- prioritize likely cover;
- spread evaluation across ticks;
- cache reusable rays;
- publish cover-raycast metrics.

### 4. Reconcile visual-cone rules

Choose one explicit model:

- wide peripheral model; or
- narrower cone with alert expansion/proximity bypass.

Then update implementation/comments and remove dead legacy logic.

### 5. Put bosses inside an information model

Bosses need:

- sensor range/LOS;
- memory;
- uncertainty;
- stale-position prediction;
- no exact hidden positions;
- bounded facing where appropriate.

### 6. Make reinforcement accounting exact

Account when actual wave composition is known, not from assumed fixed sizes.

## P1 — important corrections

### 7. Restore elite tactical identity

Map elite ids to intended archetypes and either implement or remove `hitProb`.

### 8. Normalize operation spawn ownership

Mark operation garrisons/patrols consistently or route them through a director placement API.

### 9. Introduce simulation tiers

Measure first, then apply:

- full fidelity near combat;
- medium fidelity near/alerted;
- low fidelity distant;
- dormant/abstract far actors.

### 10. Reduce locomotion allocations

Reuse ignore lists and neighbor buffers; avoid repeated clones and table churn.

### 11. Replace relay workspace scans

Use tags, explicit registration, or cached relay lists invalidated on mission reset.

## P2 — structural cleanup

### 12. Split `EnemyService`

Possible module boundaries:

- actor registry/lifecycle;
- perception bridge;
- tactics;
- combat/projectiles;
- behavior states;
- replication/public state;
- debug instrumentation.

### 13. Remove or reintegrate parallel systems

Resolve `PathThrottle`, `AttackScheduler`, dead visibility helpers, and duplicate animation authority.

### 14. Repair public state semantics

Make public states reflect actual behavior and ensure animation/debug systems can trust them.

### 15. Improve boss/economy integration

Route boss escorts/summons through consistent population accounting or explicitly reserve seats.

---

# 10. Bottom line

The infantry AI foundation is strong and should not be replaced.

The immediate work is measurement-driven hardening:

1. stop contact-report/network spam;
2. cap attribute and cover-raycast bursts;
3. reconcile perception rules;
4. close information-boundary leaks;
5. make spawn/ownership/reinforcement accounting consistent;
6. restore elite-role meaning;
7. introduce simulation tiers;
8. split the monolithic service only after behavior is validated live.
