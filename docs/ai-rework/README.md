# AI Rework Case Study

Research synthesis for the next Galactic Force infantry-AI hardening and realism pass.

This folder collects the special-forces small-unit case study, tactical game-AI case studies, AI architecture/optimization research, the audit of Galactic Force's current AI systems, and the recommended implementation plan. It is a design and engineering reference, not a tactical manual and not a commitment to copy any reference game's implementation details.

## Research snapshot

- Real-world behavioral reference: public infantry/SOF doctrine and literature, abstracted to information flow, organization, uncertainty, and adaptation.
- Tactical game-AI references: Halo, F.E.A.R., Killzone 2, The Last of Us, Alien: Isolation, Half-Life 2, Brothers in Arms, ARMA 3, STALKER, Left 4 Dead, Metal Gear Solid.
- Architecture references: Game AI Pro, GDC papers/talks, CRYENGINE tactical-query documentation, Roblox/Luau documentation.
- Galactic Force audit target: `game-mirror/playtest1_current`.

## Documents

1. [Special-forces small-unit case study](01-special-forces-small-unit.md) — hierarchy, soft formations, movement posture, contact response, suppression, casualty response, search, leadership, and elite-unit distinctions.

2. [Game-AI tactical realism case studies](02-game-ai-tactical-realism.md) — what shipped tactical shooters actually do, why players perceive AI as intelligent, common failure modes, and transferable behavior patterns.

3. [AI architecture and optimization](03-ai-architecture-optimization.md) — layered hybrid architecture, scheduling, simulation LOD, raycast/pathfinding budgets, replication discipline, Roblox constraints, telemetry, and premature-optimization warnings.

4. [Galactic Force AI audit](04-galactic-force-ai-audit.md) — current architecture, confirmed strengths, information-boundary leaks, performance risks, configuration drift, and validation priorities.

5. [Recommended AI rework plan](05-ai-rework-plan.md) — target architecture, phased implementation plan, acceptance tests, performance gates, and behavior-readability milestones.

6. [Source index](06-sources.md) — doctrine, game-AI, Roblox, and internal-code references with confidence labels.

7. [Helldivers mass-combat case study](07-helldivers-mass-combat-case-study.md) — HD2's four spawn types, patrol bucket economy, heat areas, reinforcement microgame, deliberately-simple AI doctrine, and the fodder-pivot gap analysis.

8. [Pressure layer implementation](08-pressure-layer-implementation.md) — the implemented patrol/heat/surge/flare layer: what is live, tuning dials, verification results.

9. [Terminid swarm AI case study](09-terminid-swarm-case-study.md) — the bug-faction pivot: Arrowhead's trainwreck-pacing doctrine, the senses model, per-unit behavioral repertoire (scavenger to bile titan), bug breach/nest mechanics, and the swarm-brain adaptation architecture for GF.

## Executive conclusion

The research converges on one central principle:

> Realistic game AI is not primarily faster aim, deeper planning, or more health. It is bounded information, layered organization, readable behavior, adaptation under uncertainty, and disciplined performance budgeting.

The correct behavioral model is not:

```text
enemy sees player
→ everyone knows everything
→ everyone attacks perfectly
```

The correct model is:

```text
observe partial evidence
→ report imperfect information
→ orient as a squad
→ choose posture and intent
→ move with security
→ engage, flank, search, avoid, or withdraw
→ consolidate and reassess
```

Just as importantly, the player must be able to perceive that process. Hidden intelligence does not feel intelligent.

## Combined lessons

### Special-forces research contributes

- squads are layered control systems, not independent shooters;
- formations are soft control/observation tools, not rigid shapes;
- movement technique is a visible threat dial;
- contact response is immediate drill followed by leader judgment;
- suppression and fixing are distinct;
- casualty response and reorganization are systemic;
- elite quality should mean judgment, consistency, communication economy, and recovery under stress — not stat inflation.

### Tactical game-AI research contributes

- perceived intelligence is primarily legibility;
- barks, posture, gestures, and visible state transitions are force multipliers;
- restrained coordination reads smarter than simultaneous maximal aggression;
- systematic search beats random wandering;
- cover must be validated against the threat direction;
- difficulty should scale orientation quality and decision behavior more than accuracy/health;
- enemies need enough time alive for their interesting behaviors to become visible.

### AI architecture research contributes

- use a layered hybrid: encounter director → squad coordinator → individual behavior execution → utility choices inside bounded decisions;
- centralize scheduling and treat perception/raycasts/pathfinding/cover queries as scarce resources;
- use simulation tiers rather than full-fidelity cognition for every actor;
- replicate only player-visible state, not internal cognition;
- do not start with full GOAP, custom replication, actor-per-NPC parallelism, or a data-oriented rewrite.

### The Galactic Force audit contributes

The project already has strong foundations:

- evidence-accumulation perception;
- target memory with uncertainty and decay;
- fuzzy hearing;
- squad blackboards;
- suppression;
- bounding overwatch;
- casualty discovery;
- cover evaluation;
- flanking;
- regional memory;
- causal reinforcement requests;
- asynchronous pathfinding;
- client-side procedural animation.

The immediate problem is not that Galactic Force lacks AI. The problem is that the existing AI needs:

- performance hardening;
- consistent information boundaries;
- player-facing readability;
- elite-role/config cleanup;
- simulation LOD;
- validation and observability.

## Highest-value design principles

1. **Bounded information is realism.** AI should act on evidence, memory, reports, and uncertainty — not raw hidden player state.
2. **Legibility is intelligence.** If players cannot perceive why the AI acted, the behavior might as well not exist.
3. **Squad restraint reads as coordination.** One flanker, one investigator, bounded fire teams, and role caps are features, not limitations.
4. **Movement posture communicates threat.** Relaxed, cautious, and bounding movement should be visually distinct.
5. **Search should be systematic.** Expand a possibility space from last-known evidence and eliminate verified-empty areas.
6. **Suppression is behavioral, not cosmetic.** It should affect peeking, movement, aim, scan width, and willingness to cross lanes.
7. **Withdrawal is intelligent.** Fighting to the death is usually less believable and less interesting than breaking contact, regrouping, or avoiding a losing fight.
8. **Casualties have consequences.** Security-first casualty response, accountability, leader succession, and reorganization create memorable co-op moments.
9. **Difficulty is orientation quality.** Better enemies interpret, communicate, adapt, and recover better; they are not merely faster aim or larger health pools.
10. **Performance is part of realism.** A behavior that only works for three enemies is not a scalable battlefield behavior.
11. **Expensive queries need budgets.** Raycasts, pathfinding, and cover validation must be filtered, capped, and time-sliced.
12. **Replication is presentation, not cognition.** Clients need enough state to render behavior, not the contents of the AI brain.

## Immediate recommended milestone

Before adding more new behavior:

> Harden, validate, split, and commit the current uncommitted AI tactics pass.

Then implement the first AI rework milestone:

```text
contact-report throttling
+ attribute/replication budget
+ cover-raycast budget
+ basic simulation tiers
+ visual-cone consistency
+ damage/hearing information cleanup
+ player-facing state readability
```

The first behavioral vertical slice should be a rifle squad that demonstrates:

- soft formation movement;
- traveling/cautious/bounding posture;
- contact reaction and reporting;
- restrained investigation;
- bounded overwatch;
- one-flanker maneuver;
- suppression-visible behavior;
- systematic search;
- withdrawal or consolidation under losses;
- readable barks/posture/cues.

If that works for one ordinary squad, elite and special-operations variants become tuning and doctrine-profile problems rather than separate AI rewrites.
