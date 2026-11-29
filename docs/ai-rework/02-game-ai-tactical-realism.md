# Game-AI tactical realism case studies

This document synthesizes well-documented tactical-shooter AI systems and extracts what matters for Galactic Force.

## Executive conclusion

The most consistent industry lesson is:

> The feeling of intelligence is a presentation, information, and level-design achievement — not a deep-reasoning achievement.

Players do not directly experience the AI's internal reasoning. They experience what the AI visibly and audibly communicates about what it believes.

The strongest systems are therefore built around:

- bounded perception;
- uncertain memory;
- restrained squad coordination;
- readable state transitions;
- deliberate level geometry;
- systematic search;
- directional cover validation;
- difficulty expressed through behavior rather than only damage/accuracy.

---

# 1. Reference-game comparison

| Game | Main AI lesson | Relevance to Galactic Force |
|---|---|---|
| Halo | “illusion of intelligence”; readability, posture, dialogue, consistent challenge, level design | hidden AI state is wasted; barks/posture matter as much as decisions |
| F.E.A.R. | simple squad behaviors + multi-path geometry + synchronized dialogue produced famous “flanking” | do not overbuild cognition; make behavior legible and geometry support it |
| Killzone 2 | bounded threat prediction; expand possible enemy positions and eliminate verified-empty space | best model for systematic search after losing contact |
| The Last of Us | role caps, combat coordinator, systematic search maps, validated cover posts | restraint and coordination caps make behavior readable |
| Alien: Isolation | globally directed tension, locally honest senses; fairness is experiential | director pressure is acceptable if the local causal logic remains believable |
| Half-Life 2 | unscripted AI depends on spaces that permit good choices; squad slots prevent simultaneous chaos | terrain/geometry is part of AI; slot starvation needs fallbacks |
| Brothers in Arms | suppression and fire-and-maneuver are explicit readable mechanics | suppression should visibly affect behavior |
| ARMA 3 | suppression rules, morale/fleeing, combat modes, simulationist honesty | useful model for suppression decay and behavioral posture |
| STALKER | simulation fidelity varies by player relevance | distant AI can be abstracted; full fidelity belongs near the player |
| Left 4 Dead | pacing director creates build-up/peak/relax cycles | reinforcement pacing should feel like controlled escalation, not random flooding |
| Metal Gear Solid | simple states become iconic through unmistakable communication | state clarity can matter more than state complexity |

---

# 2. What creates the feeling of intelligence

Ranked by practical importance:

## 1. Legibility of state and intent

Players should be able to make reasonable guesses about:

- whether an enemy is unaware, suspicious, searching, engaged, suppressed, or withdrawing;
- whether a squad is advancing, holding, flanking, or investigating;
- whether the enemy knows the player's current position or only an old position.

If the player cannot observe a transition, the transition has little value.

## 2. Time alive to perform

Halo playtesting showed that tougher enemies were rated as smarter even when the underlying intelligence did not change.

The useful lesson is not “make bullet sponges.” It is:

> AI needs enough time alive for interesting behavior to become visible.

If enemies die in two seconds, bounding, flanking, casualty response, and searching never matter.

## 3. Visible causality

The player should be able to assemble a causal story:

```text
scout saw us
→ scout reported
→ squad investigated
→ officer ordered a push
→ reinforcements are coming from that direction
```

Even partial or imperfect causality is powerful. Barks and telegraphs often create the player's causal model of the world.

## 4. Commitment and completion

Behaviors need enough duration to be read.

Rapidly oscillating between cover, advance, search, and retreat reads as broken rather than intelligent. State transitions need hysteresis and minimum dwell time.

## 5. Exploitable consistency

Players should be able to learn and trick the AI:

- break line of sight;
- reposition after being seen;
- bait investigation;
- exploit a scan gap;
- suppress a lane;
- kill a reporter before the transmission completes.

Perfect adaptation feels like cheating. Bounded habits feel like intelligence.

## 6. Environmental competence

Nothing destroys perceived intelligence faster than:

- walking into walls;
- covering the wrong side of an object;
- stacking in one doorway;
- crossing a teammate's line of fire;
- climbing decorative foliage;
- standing idle because no cover slot was available.

Baseline competence failures cost more than smart moves earn.

## 7. Variety within type

Identical simultaneous movement reads robotic even if individual logic is good. Per-NPC variance in reaction time, scan phase, decision latency, and temperament is important.

## 8. Restraint

Coordination caps make behavior readable:

- one investigator;
- one flanker;
- limited simultaneous shooters;
- grenade cooldowns;
- cover reservations.

When everyone acts at once, nothing reads as intentional.

---

# 3. Perception and memory best practices

## Evidence accumulation

Detection should not be binary. Evidence should build based on:

- distance;
- exposure;
- facing/scan sector;
- movement;
- alertness;
- lighting/concealment;
- time in view.

Galactic Force already implements this general model.

## Honest memory aging

Losing sight should mean:

```text
not currently visible
```

not:

```text
target ceased to exist
```

Memory should decay over time. Uncertainty should grow. Reports should preserve their original timestamps and never become fresher through sharing.

## Imperfect sharing

A report should degrade or remain bounded as it propagates:

- confidence caps;
- spatial error;
- propagation delay;
- original timestamp preservation;
- no magical exact-position upgrades.

## Multi-channel sensing

Useful channels:

- sight;
- hearing;
- damage/pain;
- explosions;
- squad reports;
- casualty discovery.

Different channels should have different precision. Hearing should generally produce fuzzy information, not exact identity and position.

---

# 4. Search and investigation best practices

## Investigate versus search

These are distinct states:

- **investigate:** a disturbance occurred, but the cause is unknown;
- **search:** hostile presence is known or strongly suspected, but the exact location is unknown.

## Role restraint

Do not send every NPC to the same stimulus.

Best practice:

- one or two investigators;
- others hold cover/security;
- investigators spread around the stimulus instead of converging on one point;
- squad retains awareness of other approaches.

## Systematic search

Random wandering reads poorly. The stronger model is:

```text
last known position
→ possible movement radius grows over time
→ candidate areas expand
→ searchers eliminate areas they can verify empty
→ remaining plausible areas are prioritized
→ search ends visibly
```

Even a coarse approximation of this model will read much smarter than random local wandering.

## Visible abandonment

Search should end with a readable transition:

- verbal give-up cue;
- posture relaxation;
- return to patrol/guard;
- heightened alertness for a while afterward.

The player should know whether the enemy truly disengaged or is still hunting.

---

# 5. Cover and fire-and-maneuver

## Directional cover validation

Cover is not just “near object.”

A valid cover position should answer:

- does geometry interpose between threat and defender?
- can the defender fire/peek toward the threat?
- is the correct side protected?
- is another squad member already using it?
- can the soldier reach it without unacceptable exposure?

## Cover fallback

If no valid cover exists, the soldier needs a readable fallback:

- fall back by bounds;
- aggressive push;
- reposition laterally;
- hold and suppress;
- withdraw.

The worst outcome is standing idle because a reservation or query failed.

## Fire-and-maneuver illusion

F.E.A.R.'s famous behavior emerged from simple rules:

- one element suppresses;
- another moves to closer valid cover;
- geometry offers multiple routes;
- barks make the movement legible.

This is important because it means Galactic Force does not need deeply complex planning to produce convincing maneuver. It needs:

- bounded roles;
- valid geometry;
- enough time;
- visible communication.

---

# 6. Suppression

Suppression should be a behavioral system, not just screen shake or visual noise.

Useful effects:

- reduced willingness to peek;
- lower target-acquisition quality;
- narrower scan/attention;
- reduced movement across exposed lanes;
- increased cover commitment;
- delayed offensive actions.

Suppression should:

- build from credible incoming fire and near misses;
- be reduced by solid cover;
- decay when fire stops;
- interact with courage/elite quality;
- never become a permanent stunlock.

“Suppressed” and “fixed” should be distinct:

- suppressed means degraded performance;
- fixed means movement is effectively denied.

---

# 7. Communication and barks as force multipliers

The cheapest high-impact AI upgrade is usually communication.

High-value cues:

- contact report;
- investigate stimulus;
- lost target;
- search in progress;
- giving up search;
- casualty discovered;
- flank in progress;
- advancing/surging;
- withdrawing;
- suppressed/pinned;
- grenade warning;
- objective secure/returning.

## Why barks matter

Barks do more than expose state. They create the player's causal interpretation of events.

If a squad moves around the player's flank silently, the player may not notice. If one soldier says or signals “moving wide,” the player interprets the movement as intentional.

## Nonverbal communication

Important channels:

- posture;
- weapon readiness;
- scanning head movement;
- pointing/gestures;
- officer command signals;
- kneeling overwatch;
- radio-use animation.

This is especially useful when authored voice lines are unavailable.

---

# 8. Difficulty as behavior

The best difficulty scaling is orientation quality:

- perception acuity;
- hearing distance/error;
- reaction latency;
- search persistence;
- coordination tempo;
- scan discipline;
- adaptation rate;
- suppression resistance;
- leadership quality.

Less desirable primary scaling:

- health inflation;
- unavoidable damage;
- perfect accuracy;
- speed alone.

## Elite/fodder separation

A useful structure is:

- fodder enemies exist to be numerous, readable, panicky, or suppressible;
- soldier enemies execute fire-and-maneuver;
- elite enemies recover faster, adapt better, and communicate efficiently;
- specialist enemies observe, report, avoid, or support rather than simply fight harder.

---

# 9. Common failure modes

## Omniscience leakage

Examples:

- tracking hidden players exactly;
- flanking toward current rather than last-known positions;
- instant perfect shared knowledge;
- damage revealing exact shooter location implausibly.

Players detect this quickly and reframe the AI as cheating.

## Slot starvation

If attack/cover slots are full and no fallback exists, soldiers stand idle.

Every denial path needs a fallback.

## State flapping

Rapid oscillation between states reads as broken. Use hysteresis and minimum dwell time.

## Uniform simultaneity

If every soldier reacts on the same frame, behavior reads robotic. Add per-NPC jitter.

## Investigation dogpiles

Everyone converging on one stimulus is both unrealistic and tactically exploitable.

## Random-looking search

Players watch search behavior while hiding and judge it harshly. Search must look intentional.

## Difficulty-by-numbers-only

Players experience pure accuracy/health scaling as unfairness or sponginess, not intelligence.

## Invisible competence

A smart flank behind a wall may as well not exist if the player never sees its consequence or cue.

## Escalation whiplash

Pressure should feel like control slowly slipping, not sudden arbitrary overwhelming spawns.

---

# 10. Most relevant implications for Galactic Force

Galactic Force already has strong foundations. The highest-value game-AI upgrades are therefore mostly selective.

## Tier 1 — presentation before cognition

1. authored bark/contact matrix;
2. posture/weapon-position states;
3. visible officer orders;
4. per-NPC reaction/tempo jitter;
5. clear give-up/search/flank/withdraw cues.

## Tier 2 — tactical quality

1. systematic coverage-aware search;
2. directional cover validation;
3. investigator caps;
4. denial-path fallbacks;
5. suppression-visible behavior.

## Tier 3 — difficulty and pacing

1. scale senses/reaction/search persistence/coordination by difficulty;
2. preserve enough time-to-live for tactics to execute;
3. use fodder/soldier/elite archetypes deliberately;
4. make reinforcement causality visible and interruptible.

## Tier 4 — validation

1. behavior-level automated probes;
2. state timelines;
3. perception-honesty audits;
4. playtests measuring whether players can explain what enemies believe.

---

# 11. Bottom line

The best tactical shooters do not prove that game AI needs deep cognition.

They prove that believable tactical AI needs:

```text
bounded information
+ systematic uncertainty
+ coordinated restraint
+ environmental competence
+ readable communication
+ enough time to perform
```

That is the correct target for Galactic Force.
