# Recommended AI rework plan

This document converts the special-forces, game-AI, optimization, and local-audit findings into an implementation plan for Galactic Force.

## Core recommendation

Do not replace the current AI foundation.

Galactic Force already has the hard parts:

```text
bounded perception
+ memory uncertainty
+ squad blackboards
+ suppression
+ bounding overwatch
+ regional memory
+ causal reinforcement structure
+ asynchronous navigation
+ client-side procedural animation
```

The rework should make this system:

```text
performant
+ consistent
+ legible
+ doctrinally coherent
+ scalable
```

The first milestone is not “smarter AI.” It is **AI hardening and readability**.

---

# 1. Target architecture

## High-level structure

```text
EncounterDirector
├─ mission phase
├─ wave/reinforcement policy
├─ pacing / active caps
│
NPCOperations
├─ regional memory
├─ attrition/posture
├─ reinforcement context
│
SquadCoordinator / NPCSquads
├─ squad intent
├─ movement posture
├─ team roles
├─ bounding/overwatch
├─ investigator/flanker caps
├─ casualty/withdrawal decisions
│
EnemyService / AgentBrain
├─ perception-memory integration
├─ patrol/investigate/search/engage states
├─ cover/flank/target decisions
├─ suppression/self-preservation
│
NPCLocomotion / NPCNavigation
├─ movement execution
├─ pathfollowing
├─ formation slots
│
Replication adapter
└─ only player-visible state/cues
```

## Behavioral loop

A rifle squad should be able to move through this loop:

```text
patrol
→ scan/halt/investigate
→ contact reaction
→ locate/report/assess
→ choose hold / maneuver / avoid / withdraw
→ execute with restrained roles
→ consolidate/reorganize
→ search, resume, or withdraw
```

## Information loop

```text
observe partial evidence
→ age and uncertainty are tracked
→ report imperfectly
→ squad blackboard updates
→ squad chooses posture/action
→ actors use last-known/estimated positions
→ players can interrupt or exploit the chain
```

---

# 2. Non-goals

The rework should not start with:

- full GOAP for every soldier;
- utility-everything decision-making;
- custom replication;
- actor-per-NPC Parallel Luau;
- custom navmesh generation;
- deterministic lockstep;
- data-oriented rewrite;
- exact real-world tactics;
- bullet-sponge elite design.

These are either premature scaling techniques or poor realism targets.

---

# 3. Phase 0 — protect the current uncommitted AI pass

Before implementing new systems, stabilize the existing work.

## Tasks

1. inventory the current uncommitted diff;
2. validate locomotion and squad behavior in Studio;
3. split the work into focused commits;
4. commit or deliberately shelve experimental pieces.

## Suggested commit split

1. locomotion/grounding fixes;
2. squad blackboard/fire teams/formations;
3. regional memory/reinforcement policy;
4. flanking/cover/perception behavior;
5. patrol placement;
6. presentation/VFX/audio cues;
7. Bastion/animation integration.

## Acceptance gate

No new AI phase begins until the existing pass is either committed or intentionally quarantined.

---

# 4. Phase 1 — hardening and performance discipline

Goal: make the existing AI affordable and measurable.

## 4.1 Contact-report throttling

Implement all of:

- report only on first detection, target change, significant time delta, or significant position delta;
- cap concurrent radio transmissions per squad;
- prevent per-tick `EnemyAction` spam;
- implement lost-contact cancellation;
- keep blackboard updates server-side where replication is unnecessary.

## Acceptance tests

- eight engaged enemies do not produce continuous contact-report remote spam;
- repeated sightings of the same stationary target do not create repeated delayed scans;
- radio cue frequency is readable rather than constant;
- report cancellation occurs when the reporter dies or loses contact under the defined rule.

## 4.2 Attribute/replication budget

Implement:

- dirty-check `GFState`, `SquadRole`, confidence values;
- write target position only when identity changes or movement exceeds threshold;
- coalesce high-frequency counters;
- reduce boss health/phase writes to meaningful change plus low-frequency heartbeat;
- rate-limit regional-memory replication while keeping exact server-side memory.

## Acceptance tests

Measure before/after:

- attribute writes/sec;
- remotes/sec;
- replication KB/sec;
- server AI ms;
- client receive cost.

## 4.3 Cover-raycast budget

Implement:

- hard cap on scored candidates;
- cheap filtering before overlap/ray validation;
- candidate shortlist before protection rays;
- time-sliced evaluation where needed;
- cache reusable threat rays within a tick;
- cover-raycast telemetry.

## Acceptance tests

- simultaneous combat entry by a squad does not create a visible server spike;
- cover candidates remain distinct;
- no valid cover produces a readable fallback rather than idle behavior;
- raycast counts are visible in telemetry.

## 4.4 Simulation tiers

Introduce a basic significance model:

```text
tier 0: engaged/high relevance
tier 1: near/alerted
tier 2: same region but inactive
tier 3: dormant/distant
```

Use hysteresis and immediate promotion on:

- damage;
- nearby explosions;
- direct sightings;
- objective relevance;
- player proximity.

## Acceptance tests

- distant garrisons consume measurably less cognition than active combat actors;
- promotion is immediate enough that players cannot exploit update lag;
- tier oscillation does not cause visible behavior popping.

## 4.5 Measurement harness

Before deep tuning, measure:

- AI tick mean/p95/max;
- raycasts/sec by category;
- attribute writes/sec;
- remote events/sec;
- locomotion-loop cost;
- nav queue depth;
- client animation cost.

## Acceptance gate

Phase 1 is complete when the system can explain its own cost and the worst spam/burst paths are bounded.

---


## 4.6 Phase 1 validation log — 2026-11-29 Studio probes

Controlled Studio probes used `GFDevBridge` on the Missions place with a stationary heal-looping test player on a platform and batch-spawned Rifleman rings. The mission continued spawning some operation/garrison actors during long probes, so actor totals below include both the controlled ring and pre-existing/distant battlefield actors; treat them as mixed battlefield-cost measurements rather than isolated unit tests.

### Replication/action reduction after hardening

32 ring actors, approximately 73 total actors in the game VM:

| Metric | Before coalescing pass | After coalescing pass |
|---|---:|---:|
| dirty attribute writes | ~125 writes/sec | ~25 writes/sec |
| `EnemyAction` remote events | ~6.9 events/sec | ~2.2 events/sec |
| AI tick average | ~0.94 ms | ~0.81 ms |
| AI tick max | ~1.19 ms | ~1.20 ms |

Largest remaining write sources after coalescing were coarse `PerceptionConfidence`, hysteretic `GFState`, and low-frequency workspace counters. `GFOrder` churn was nearly eliminated by treating squad orders as organizational state rather than line-of-sight-dependent state.

### 64 ring actors, approximately 103 total actors

| Metric | Measured |
|---|---:|
| dirty attribute writes | ~46.8 writes/sec |
| `EnemyAction` remote events | ~3.5 events/sec |
| cover queries | ~1.5/sec |
| cover candidates | ~9.1/sec |
| cover raycasts | ~17.9/sec |
| AI tick average | ~1.63 ms |
| AI tick approximate p95 | ~1.92 ms |
| AI tick max | ~1.94 ms |
| actors ticked per scheduler batch | ~42.5 avg |

Interpretation:

- the cover-raycast cap is active and visible in telemetry;
- simulation tiers are reducing universal cognition: 103 total actors did not produce 103 full-rate decisions per batch;
- mixed 100-actor battlefield cost is currently around 2 ms/server AI batch in Studio, before boss/vehicle/heavy-objective stress;
- radio/contact cue frequency is now bounded but still needs presentation-quality evaluation with real audio.

### Current Phase 1 caveats

- The probes are controlled combat-ring measurements, not full mission-completion validation.
- Existing operation/garrison spawning was not fully disabled, so exact per-ring isolation is approximate.
- Boss sensor/memory behavior remains a Phase 2 information-boundary task.
- Cover evaluation is capped but not yet fully time-sliced across multiple simultaneous decisions.
- Exact reinforcement accounting and officer-call causality remain open.

---

# 5. Phase 2 — information-boundary consistency

Goal: enemies act on plausible information rather than hidden state.

## 5.1 Damage knowledge

Revise damage reactions so pain produces:

- approximate direction;
- confidence scaled by range/exposure/context;
- uncertainty;
- not automatic exact shooter identity/position.

## Acceptance tests

- long-range sniper shots produce investigation toward approximate firing direction, not exact player tracking;
- concealed shots produce more uncertainty than exposed shots;
- enemies still react meaningfully when hit.

## 5.2 Weapon noise and suppression

Add mechanical weapon-noise parameters:

- loudness;
- audible radius;
- position uncertainty;
- suppression/silencer modifiers;
- environmental modifiers if practical.

## Acceptance tests

- loud weapons attract broader attention;
- suppressed weapons produce smaller/fuzzier hearing stimuli;
- hearing does not automatically identify the exact shooter.

## 5.3 Officer relay causality

Officer calls should require some meaningful trigger:

- contact report;
- casualty;
- regional alert;
- objective alarm;
- direct perception;
- squad loss.

## Acceptance tests

- stealthy players do not trigger reinforcement merely because an officer idle-stands near a relay;
- officers with real evidence can still call reinforcements;
- killing or disrupting the officer interrupts the chain.

## 5.4 Boss sensor abstraction

Bosses do not need full infantry perception, but they need explicit rules:

- sensor range;
- LOS/exposure;
- target memory;
- uncertainty/stale position;
- inability to attack exact hidden positions without special justification.

## Acceptance tests

- bosses do not aggro exact hidden players without a plausible stimulus;
- mortar/laser targeting uses plausible belief rather than exact hidden position;
- boss behavior remains threatening when players are visible.

## 5.5 Visual-cone reconciliation

Chosen model: **wide peripheral envelope plus close-range presence**.

The active implementation is:

- visual evidence can accumulate only inside a very wide flat peripheral envelope (`alignment >= -0.2`, approximately a 101-degree half-angle);
- inside 14 studs, proximity presence bypasses facing and is treated as full attention;
- exposure/line of sight are still required before evidence accumulates;
- evidence accumulation, not raw cone entry, determines recognition time;
- alertness increases the evidence-accumulation rate but does **not** widen the geometric envelope;
- direct observation writes high-quality visual memory only after the detection threshold is reached.

This is intentionally generous peripheral vision for a loud battlefield game, while still preserving rear stealth at range and close-range bodily awareness.

## Acceptance tests

- implementation, comments, and observed behavior match;
- alertness has a defined effect;
- rear/flank stealth behavior is understandable to players.

## Acceptance gate

Phase 2 is complete when infantry and bosses share a consistent “no raw hidden truth” contract, even if their sensor models differ.

---

## 5.6 Phase 2 validation log — 2026-11-29 Studio probes

Implemented and committed the first information-boundary pass:

- weapon configs now carry `noiseRange` and `noiseLoudness`, with optional suppression plumbing;
- local hearing uses per-weapon noise rather than one fixed radius;
- distant/quiet ballistic noise creates anonymous positional audio memory instead of identifying a hidden player;
- close/loud noise may create player-associated audio memory, but still with positional uncertainty;
- damage now creates approximate directional memory with range-dependent angular error, uncertainty, and confidence rather than exact shooter-position knowledge;
- strategic gunfire escalation is weighted by weapon loudness/range rather than treating every shot identically;
- officer relay calls require causal evidence: contact, memory, alarm, casualty, or credible squad report;
- reinforcement spawn accounting no longer charges assumed wave sizes; composed-wave actors are counted when they actually materialize;
- Bastion and Veyr now use a shared line-of-sight sensor plus short-lived predicted memory rather than omniscient nearest-player control.

Controlled real-server memory probe:

```text
before: no memory
hit1: hit Rifleman
after_damage: Player:damage conf=0.43 unc=22.2 err=8.4
after_anon_noise: anonymous_sound:audio conf=0.28 unc=27.6 err=14.5
after_known_noise: Player:audio conf=0.49 unc=15.2 err=5.2
```

A second controlled sequence produced damage memory with approximately 22 studs of uncertainty and a materially inaccurate estimated source rather than exact tracking.

Officer relay probe:

```text
no evidence: CallingUntil=nil, GF_LastCall=nil
after nearby auditory alarm: CallingUntil set
after channel time: GF_RelayCallUsed=true, evidence=alarm
```

Boss probe results were positive but environment-sensitive:

- a Bastion outside sensor range remained idle;
- after exposure it acquired the player through the sensor/memory path;
- when visibility was imperfect it retained positional memory rather than exact hidden tracking;
- after memory decayed it dropped the target instead of pursuing hidden truth.

The boss probe environment included vegetation, a test platform, and an organically spawned distant Bastion, so exact movement measurements were noisy. The important validation signal was the transition from no target → bounded memory → expired memory, with no runtime errors.

Follow-up validation after stricter attribution and visual reconciliation:

```text
hidden damage: anonymous_damage:damage conf=0.44 unc=21.5 err=16.1
visible shooter: Player:visual conf=0.96 unc=0.5 err=0.0
rear at 60 studs: no memory
rear within close presence: Player:visual conf=0.96 unc=0.5
quiet theater noise (range 60, loudness 0.5): alert 0 after one shot
loud theater noise (range 145, loudness 1.3): alert 5 after one shot
```

Interpretation:

- unseen damage no longer identifies the attacking player; it creates anonymous directional memory;
- visible shooters are still legitimately identified and tracked while visible;
- fresh visual memory is not degraded by lower-quality pain estimates;
- rear stealth works at range, while close-range presence is detectable;
- theater escalation measurably distinguishes quiet/short-ranged noise from loud/long-ranged noise.

Phase 2 status: **complete**. Infantry and bosses now share the same broad contract: behavior may use sensory evidence, memory, reports, and causal alarms, but not raw hidden-player truth. Exact tuning should continue during Phase 3-5 playtests.

---

# 6. Phase 3 — readability and presentation

Goal: players can perceive what enemies believe and intend.

## 6.1 Bark/contact matrix

Implement high-priority cues:

- contact report;
- investigate;
- lost target;
- search;
- give up search;
- casualty discovered;
- flank in progress;
- advance/surge;
- withdraw;
- suppressed/pinned;
- grenade warning;
- return to duty/objective secure.

Use authored voice when available. Until then use radio squelch, textless cue variations, gestures, or controlled placeholder audio.

## Acceptance tests

- players can tell investigation from search;
- players can tell when enemies lost them;
- players can tell when a squad gives up;
- players can tell when an officer orders a push/withdrawal.

## 6.2 Posture/weapon states

Make posture visible:

- relaxed patrol;
- cautious scanning;
- combat-ready;
- suppressed;
- overwatch/set;
- moving bound;
- searching;
- withdrawing.

## Acceptance tests

- posture differs visibly between relaxed patrol and hunting squads;
- suppressed enemies visibly hunker or reduce exposure;
- overwatch members read differently from moving members.

## 6.3 Officer signals

Officers should visibly issue commands through gestures or radio animations.

## Acceptance tests

- officer order precedes squad-level behavior;
- killing/disrupting the officer has a visible effect;
- orders are not constant spam.

## 6.4 Per-NPC variance

Add controlled variance to:

- reaction latency;
- scan timing;
- investigate delay;
- bounding tempo;
- suppression recovery.

## Acceptance tests

- squads do not move/react as synchronized clones;
- elite units remain more consistent without becoming metronomic.

## Acceptance gate

A playtester should be able to describe what the enemy believes:

- where they think the player is;
- whether they are searching or engaging;
- whether they are advancing, flanking, or withdrawing.

---

## 6.5 Phase 3 validation log — 2026-11-29 Studio probes

Implemented the core readability/presentation pass:

- investigate/search/give-up/flank/suppressed transitions emit squad-throttled cues;
- lost-target and grenade-warning cues are explicit;
- officer advance/withdraw orders are blackboard transitions with a short signal lead, rare radio cues, and a replicated hand-to-helmet command gesture;
- suppressed soldiers use deep-cover posture;
- suspicious/investigating soldiers use alert scanning posture;
- reaction latency, investigate orientation delay, suppression recovery, scan phase, and squad bounding tempo now include controlled variance, with elite operators varying less.

Controlled probes:

```text
hidden noise sequence: Investigate -> Search -> Return -> Idle
cue counts: investigate=1, search=1, give_up=1
officer squad: bound -> advance signal -> advance movement (~3s) -> bound
visual interruption: lost_target=1 followed by Investigate
```

Phase 3 status: **core complete**. Authored voice replacement, final animation polish, and broader playtest tuning remain follow-up work, but the server now exposes readable intent/state transitions through bounded cues rather than hidden behavior.

---

# 7. Phase 4 — doctrinal small-unit behavior

Goal: ordinary squads visibly behave like organized teams.

## 7.1 Movement posture model

Implement explicit squad posture:

```text
traveling
travelingOverwatch
boundingOverwatch
```

Posture affects:

- speed;
- spacing;
- scan rate;
- pauses;
- weapon posture;
- barks;
- formation width;
- mover/overwatch allocation.

## Acceptance tests

- relaxed patrols move differently from cautious patrols;
- squads expecting contact alternate movement/overwatch;
- posture changes are caused by evidence, not random timers.

## 7.2 Soft formations and sectors

Improve formation behavior so members:

- deform around obstacles;
- preserve approximate slots;
- cover different sectors;
- compress in restrictive terrain;
- expand in open terrain.

## Acceptance tests

- patrols do not collide/stack to preserve rigid slots;
- formation shape adapts to corridors and open ground;
- rear/flank scan coverage is visible.

## 7.3 Investigator restraint

Cap investigators per stimulus.

Others should:

- hold security;
- cover approaches;
- watch the investigator;
- remain responsive to flank threats.

## Acceptance tests

- no full-squad dogpile on one noise/body;
- one or two actors investigate while others visibly hold;
- investigation remains vulnerable to flanking in a fair way.

## 7.4 Casualty response and reorganization

Implement or strengthen:

- security-first casualty checks;
- accountability;
- casualty-site investigation;
- leader succession;
- post-contact heightened posture.

## Acceptance tests

- medics/buddies do not suicidally expose themselves every time;
- leader death creates temporary disruption followed by succession;
- squads behave differently after suffering casualties.

## Acceptance gate

One ordinary rifle squad should be able to demonstrate a full patrol → contact → maneuver/search → consolidation/withdrawal loop without scripting.

---

# 8. Phase 5 — tactical quality upgrades

Goal: make search, cover, and elite behavior feel intentionally intelligent.

## 8.1 Coverage-aware search

Implement a coarse possibility-space search:

```text
last known position
→ expand candidate area over time
→ eliminate verified-empty areas
→ search remaining plausible areas
→ visibly give up
```

## Acceptance tests

- enemies do not track hidden players exactly;
- enemies search plausible escape directions;
- areas visibly checked are not endlessly rechecked;
- search conclusion is legible.

## 8.2 Directional cover validation

Validate cover against actual threat direction.

## Acceptance tests

- enemies cover the correct side of objects;
- bad cover is rejected;
- lack of cover causes fallback/repositioning rather than idling.

## 8.3 Elite doctrine profiles

Use behavior profiles rather than separate AI implementations.

Scale:

- scan quality;
- communication latency;
- spacing discipline;
- suppression resistance;
- casualty response;
- initiative;
- formation recovery;
- noise signature.

## Acceptance tests

- elites feel more disciplined and adaptive;
- they are not merely tankier or more accurate;
- conventional enemies remain organized but less consistent.

## Acceptance gate

Difficulty should feel like better enemy judgment, not arbitrary punishment.

---

# 9. Phase 6 — structural cleanup

Only after behavior is validated should large structural refactors happen.

## Candidate module split

Split `EnemyService` incrementally into:

- `EnemyActors` — spawn/model/lifecycle;
- `EnemyPerceptionBridge` — sensory integration;
- `EnemyTactics` — cover/flank/directives;
- `EnemyCombat` — fire/projectiles/reloads;
- `EnemyBehaviors` — patrol/search/investigate states;
- `EnemyReplication` — public state publishing;
- `EnemyDebug` — counters/validation.

## Cleanup targets

- resolve `PathThrottle` versus `NPCNavigation`;
- resolve `AttackScheduler` versus bespoke boss attacks;
- remove dead visibility helpers;
- centralize experimental workspace attributes;
- reduce `_G.GF` coupling;
- normalize boss lifecycle startup.

## Acceptance gate

Refactors should not change player-visible behavior unless intentionally documented.

---

## 9.1 Phase 4/5 implementation log — 2026-11-29

Phase 4 core doctrine is implemented: evidence-driven `traveling` / `travelingOverwatch` / `boundingOverwatch` posture; posture-dependent spacing, pauses, speed, overwatch, and client scan/weapon posture; soft formation compression; sector scanning; investigator-capped noise/memory/casualty response; leader succession and post-casualty escalation through the squad blackboard.

Controlled probes:

```text
four rifles + hidden noise: 3 Overwatch + 1 Investigate, then 2 Overwatch + 2 Investigate
posture published: travelingOverwatch
casualty probe: squad posture escalated to boundingOverwatch
```

Phase 5 core tactical quality is implemented or confirmed: coverage-aware search with velocity-biased probes, expanding golden-angle ring slots, uncertainty/age-scaled radius, and search exhaustion; directional/object-aware budgeted cover validation; elite doctrine scaling for suppression recovery, radio latency, spacing discipline, search persistence, reaction consistency, and acquisition parameters.

Caveat: systems are compile-validated and behaviorally probed in Studio, but still require ordinary playtest tuning in the live mixed mission. Controlled probes can be noisy because organic garrisons, operation reinforcements, vegetation, and open sightlines interfere with isolation.

Phase 4/5 status: **core complete; playtest tuning remains**.

Isolated validation follow-up:

```text
audio investigation: Investigate -> Search -> Search -> Return -> Suspicious
casualty response: Investigate | Investigate | Overwatch with one man_down cue
sole survivor after 3/4 casualties: withdraw/Retreat
probe isolation: exactly 4 controlled riflemen after clearing, no organic contamination
```

Fixes exposed by isolation: audio investigations now reach Search instead of skipping directly to Return; casualty response publishes Investigate/Search rather than Idle; sole survivors can withdraw instead of being forced into bound because fire-team withdrawal previously required two live members.


Post-Phase-5 combat regression, 32-actor ring at 45 studs, 10-second steady sample:

```text
attribute writes: ~39.8/sec
EnemyAction events: ~4.0/sec
engaged actors: 31 cumulative engagements observed
action mix: radio=21, lost_target=10, contact=9, investigate=8, grenade=5

64-actor combat ring, same setup:

```text
attribute writes: ~57.9/sec
EnemyAction events: ~8.2/sec
action mix: radio=45, contact=20, lost_target=18, investigate=17, grenade=9
```
```

This remains broadly in line with the earlier hardened mixed-battlefield cost envelope, but combat readability cues meaningfully increase event traffic versus idle patrol. Future tuning should reduce cue frequency only if live playtests find it noisy or network cost becomes significant.

---

# 10. Validation scenarios

The following scenarios should become standard live checks.

## Patrol and perception

1. patrol moves in soft formation;
2. relaxed/cautious/bounding postures are visibly distinct;
3. first contact produces reaction/reporting rather than instant omniscience;
4. breaking line of sight produces memory-based search;
5. enemies do not know exact hidden positions.

## Squad tactics

6. one fire team moves while another holds;
7. only the allowed number of investigators/flankers activate;
8. cover use is directional and unstacked;
9. suppression visibly affects peeking/movement;
10. squads under losses withdraw or reorganize plausibly.

## Information flow

11. scout escape increases future pressure;
12. killing a reporter/officer interrupts the information chain;
13. casualty discovery creates investigation without exact killer tracking;
14. officer calls require causal awareness.

## Performance

15. 8/32/64 actor stress tests remain within budget;
16. contact reports and attributes do not scale linearly into spam;
17. cover raycasts remain bounded under simultaneous combat;
18. distant garrisons cost less than active actors.

## Presentation

19. players can distinguish unaware/suspicious/search/engaged/suppressed/withdrawing;
20. officers visibly command;
21. give-up/search/flank cues are perceptible;
22. squad members do not react in perfect synchronization.

---

# 11. Immediate milestone definition

The first practical milestone should be:

## Milestone A — hardened readable rifle squad

A standard rifle squad demonstrates:

- soft formation patrol;
- scan pauses;
- contact reaction/reporting;
- investigation restraint;
- bounding overwatch;
- one-flanker maneuver;
- suppression posture;
- memory-based search;
- withdrawal or consolidation;
- readable barks/posture/cues;
- bounded replication/raycast cost.

This is the correct vertical slice before deeper elite/SOF behavior.

---

# 12. Immediate implementation queue

Recommended order:

1. commit/quarantine current AI pass;
2. throttle contact reports;
3. dirty-check/coalesce attribute writes;
4. cap cover-raycast bursts;
5. measure 8/32/64 actor cost;
6. add simulation tiers;
7. fix damage/gunfire information leaks;
8. reconcile visual-cone rules;
9. add high-priority barks/posture cues;
10. implement coverage-aware search;
11. implement directional cover validation;
12. restore elite archetype/doctrine identity.

---

# 13. Bottom line

The rework should be incremental and evidence-driven.

Do not chase the appearance of intelligence through more hidden complexity.

Instead:

```text
make the current intelligence affordable
+ make its information boundaries consistent
+ make its decisions visible
+ make its squads behave like organized teams
```

That is the shortest path to AI that feels both realistic and fun.
