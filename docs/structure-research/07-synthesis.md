# 07 — Synthesis: what we steal, and in what order

Date: 2026-11-30. Author: epsilon. Inputs: 00-north-star (the eight beats), 00-receptor-map
(verified insertion points), case studies 01–06, and the original catalog/stage plan in
docs/terrain-rework/12. This document is the decision layer: it revises the stage plan where
the evidence demands it.

---

## 1. Where the case studies converge

Six independent games, five design lineages, and the same lessons keep surfacing. Convergence
is the strongest evidence available in design research:

### Convergence 1 — The alarm economy is THE core mechanic (3+ studies)

- HD2: interruptible specialist flare — visible tell, kill-the-signaler counterplay, cooldown
  budget, and the negative proof (distributing the ability to all units destroyed the strategy)
- Far Cry: physical alarm panels — shoot-one-disables-one / infiltrate-disables-all asymmetry,
  the run-for-the-alarm counterplay window, reinforcements arriving by road-vector with travel
  time, reward tiers (3× for undetected) making stealth a skill ladder
- Ghost Recon: escalation ladder graduated by class, generator-coupled alarms (two sabotage
  paths), reinforcements responding to overwhelm-perception

**Our state**: theater-level alert exists but is spatially blind; no installation-level alarm
at all. **This is the largest gameplay gap in the game — bigger than orientation, bigger than
manning.** Every beat of the north star (read, plan, breach, turn) is shaped by alarm logic in
the reference games. The original stage plan did not include it as a system. Corrected below.

### Convergence 2 — Defense is positional, spawn markers are how (3 studies)

- HD2: designers hand-place enemy spawn markers in every authored level (primary source)
- Ghost Recon: towers manned by the units players most want to kill; patrols service base logic;
  scope glints make occupation scoutable
- DRG: events and enemies anchor to positions (15m of structure), not tables

**Our state**: ring-spawns around a center point. Stage B (spawn markers emitted by builders)
is validated by all three — and extended: markers need **facing direction** (DRG's
direction-carrying anchors) and **role** (tower-marksman vs nest-rifleman vs gate-sentry).

### Convergence 3 — Physical coupling beats quest gates (3 studies)

- PS2: the dependency stack is physical — shields you can read, generators you overload,
  tug-of-war timers defenders contest; the icon on the shield names its generator
- Ghost Recon: kill the panel OR kill the generator feeding it — two physical sabotage paths
- DRG: power lines drawn physically across terrain — coupling as wayfinding

**Our state**: `GF_StrongholdShieldDown` is write-only; no shield exists. THRONEFALL's
dependency is a pure quest gate. This is real but later-stage — it depends on vocabulary
(shield visuals) and is less urgent than alarms.

### Convergence 4 — Validity by construction first, verification second, rejection third (2 studies)

- DRG: connectivity guaranteed by construction; repair-vs-reject ladder (re-seat → alternate →
  drop → reject); seed surfacing so every playtester is a fuzzer; validate obstruction-of-USE
  not overlap; curation effort proportional to criticality
- Grammars: silent rejection — broken output never ships; fallback terminators; empty as an
  authored choice

### Convergence 5 — Loud is valid; failure changes the game, never fails it (3 studies)

Far Cry's lost-bonus-not-punishment, HD2's both-states-are-fun, Ghost Recon's escalation math.
The alarm economy must make loud expensive, never impossible.

### Convergence 6 — Legibility through geometry, not UI (all studies)

Smoke columns (HD2 + Far Cry, independently!), scope glints, shield icons, klaxon posts,
landmark pillars. The genre agrees: never use a UI marker where the world can speak.

---

## 2. The revised implementation program

Stages re-ordered and re-scoped against the evidence. Dependencies shown; each stage remains
independently shippable and reversible.

### Stage A — orientation (unchanged, still first)

Evidence: north-star axiom 7, DRG translation 9 (direction-carrying anchors). Trivial insertion
(activate passes yaw). **Extend slightly**: orient not just the ring but emit facing data with
positions — one source feeding validation wedges and garrison facing. Small.

### Stage B — manned fortifications (unchanged, second)

Evidence: HD2/GR/DRG convergence. Builders emit markers {position, facingYaw, role} at nests,
towers, gates, keep. Garrison loop reads them: marksmen in towers, riflemen at nests facing
outward, officer at keep. **Added requirement from Ghost Recon**: sightline overlap of posts
is a documented difficulty knob — emit it as metadata so tuning can use it later. Depends on
nothing; prerequisite for the alarm economy (units must exist at positions to run for alarms).

### Stage F — loot scan fix (trivial, anytime)

One-line class fix; independent.

### Stage G — the alarm economy (NEW, third — the big one)

Composition of the three studies, mapped to our receptors:

1. **Physical alarm objects**: 1–3 per major site (Kit_Ascendancy_Beacon is the natural
   vocabulary piece — currently unused). Shoot-one-disables-one; slice-one-disables-all
   (Far Cry asymmetry). Builders emit alarm positions as metadata, same pass as spawn markers.
2. **The run-for-the-alarm**: alarm-capable units — Officers only, per the HD2 commissar
   lesson (concentrate, never distribute) — pathfind to the nearest live alarm when they
   detect the squad. The run is the counterplay window.
3. **The visible tell**: firing the alarm is a seconds-long readable effect (signal beam/flare
   VFX) — interruptible mid-channel. Never instant, never invisible. HD2's Detector Tower is
   the structure-mounted reference implementation: rotating vision cone (150m), prone-invisible,
   blind zone up close, continuous summon while it holds sight — an alarm that is itself a
   positional gameplay object, not just a panel. Our version: the alarm beacon scans; killing
   or evading its cone is infiltration gameplay before the wall is even breached.
4. **Reinforcement response with vector and travel time**: the wave inserts at distance along
   a terrain lane (tactical profiles know the lanes) and arrives 20–40s later. Cooldown per
   site + global concurrent cap (HD2's budget rule).
5. **Detection semantics**: suspicion (bodies, evidence) ≠ detection (eyes-on). Suspicion
   raises patrol density/garrison alertness; only detection triggers the alarm run.
6. **Reward quality tiers**: track undetected / no-alarm / loud per installation; multiply
   installation rewards accordingly. Loud stays valid — the multiplier is the incentive,
   never a gate.

Insertion points: OperationService garrison block (behavior wiring), MissionSites builders
(alarm objects + metadata), EncounterDirector (vector/timing/caps — its zone/economy machinery
already exists), RewardLedger/RewardSources (quality multiplier).

### Stage C — validation harness (fourth, now sharper)

DRG re-shaped this stage: it's not just checks, it's a philosophy:
- repair-vs-reject ladder per check (re-seat → alternate candidate → drop piece → reject stamp)
- builders emit **ranked candidate anchors** per role — repair becomes authored alternation
- obstruction-of-use probes (corridor wedges at gates, largest-agent fit), not overlap math
- seed surfacing on failure — every validation failure writes seed+site+check to attributes
- budget checks as validation (part counts vs Xbox-class budget)
- debug viz in-world (green/red corridor wedges) behind GF_SiteDebug

### Stage D — vocabulary expansion (fifth, re-prioritized by evidence)

Priority order changed by the studies: **Beacon first** (the alarm object — stage G needs it),
Gate (checkpoint anatomy per Ghost Recon), TurretHead + weak-point facing (HD2), Rubble
(destruction aftermath AND graceful-degradation terminators per grammar study 9), WallCorner,
then landmarks (Spire/Monolith) last.

### Stage H — physical coupling (NEW, sixth)

Shield projection from generator sites onto paired strongholds; legible coupling geometry
(conduits/beams drawn across terrain per DRG); overload-tug-of-war for coupled objectives
(PS2); decapitation consequence embodied (relay death visibly stops regional reinforcement).
Depends on stage D shield visuals. Big, important, not urgent.

### Stage E — parameterized generation (last, now correctly scoped)

The grammar study's architectural verdict: **coarse-role pools, not recursive assembly**.
Structural roles (wall arcs, gates, nests, towers, clutter groups) become weighted pools with
empty elements; skeleton logic stays fixed; surface and density vary per seed. Cover budget
scales with exposure; entrance count with lanes; difficulty as a first-class placement
parameter. Offline harness sweeps builder × parameters × terrain matrix before any parameter
set ships (DRG translation 4).

---

## 3. Sequencing logic in one paragraph

A+B first because they're cheap, share verification, and transform every mission's fights with
zero new assets — and because G depends on B's positioned units. G third because the evidence
says it's the largest gameplay gap in the game, full stop. C before heavy parameterization
because parameterization without validation is how you ship broken seeds. D is interleaved
with G/H as vocabulary demands arise. H is valuable but not urgent — the game works without
physical shields, it does not work well without alarms. E last because it's the payoff that
everything else makes safe. F whenever someone has ten minutes.

## 4. What we explicitly do NOT steal

- **WFC/recursive snap assembly** — wrong fit for fortifications (grammar study §2)
- **Distributed alarm capability** — HD2's proven mistake; Officers only
- **Reinforcement spawn-in-place** — every reference uses vector+travel-time
- **Stealth failure states** — loud is valid everywhere in the genre; bonuses not gates
- **Perfect circular rings** — HD2's camouflage lesson; perturb when parameterized
- **UI markers where geometry speaks** — the unanimous genre verdict

## 5. Answering the owner's original question

"Can we technically generate infinite structures from the kit?" — yes, and now precisely:
infinite *perceived* variety comes from (a) orientation against real terrain, (b) role-pool
parameterization with authored negative space, (c) surface processors, (d) tactical-context
scaling — NOT piece count or recursive assembly. The kit's 14 unused pieces aren't the variety
bottleneck; the fixed layout constants are. Stage E is the form the infinity takes.
