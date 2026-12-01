# Helldivers 2 Mass-Combat Case Study — Spawning & AI

*Compiled 2026-12-01 (epsilon). Sources: Gergin/Psyker101/LexLocatelli community reverse-engineering
("Let's talk about Patrols" parts 1-3, rigorously tested working theory, patch 1.000.200-1.001.104),
helldivers.wiki.gg, PC Gamer faction analysis. HD2 internals are not datamined — this is the
community's controlled-experiment consensus, which has been consistently predictive.*

This document exists because the owner pivoted Galactic Force away from the small-elite-squad model
(docs 01-05 in this folder) toward Helldivers-style mass fodder combat. Docs 01-05 remain useful for
specialist/elite behavior, but the *baseline infantry fantasy* is now HD2's: the mass is the threat.

---

## 1. HD2's four spawn types

| type | what it is | GF analog today |
|---|---|---|
| **Static spawns** | enemies placed at objectives/outposts/POIs at mission start | garrisons — HAVE |
| **Reinforcement spawns** | bot dropships / bug breaches triggered by an enemy unit's signal | officer reinforcement calls — PARTIAL |
| **Fabricator/Nest spawns** | structures continuously produce units until destroyed | — MISSING |
| **Patrols** | timer-driven squads that spawn and walk across player positions | — MISSING (biggest gap) |

The patrol is HD2's signature ambient pressure layer and the thing that makes the world feel
*hostile* rather than *reactive*. Patrols are the only enemies that move around the map without
external influence — everything else waits to be aggro'd.

## 2. The patrol economy (spawn-point bucket model)

The server accumulates "spawn points" every tick into a bucket. At a threshold, a patrol spawns and
the bucket empties. Everything interesting is multipliers on generation rate or threshold:

**Baseline intervals (solo, seconds per patrol):**

| difficulty | Automaton | Terminid |
|---|---|---|
| 3-4 | 245-255 | 174 |
| 6 | 200 | 136 |
| 9 | 110 | 99 |

**Multipliers:**
- Player count: 2p ×0.83, 3p ×0.75 interval (more players = faster spawns, not just bigger spawns)
- **Primary objective completion: threshold ×0.275 — patrols arrive ~4× as often.** This is the
  single biggest escalation event in the game. (Post patch 1.001.104 this was reworked to scale
  with extraction proximity instead — same effect, better motivated.)
- Destroying ALL outposts: threshold ×0.85 — paradoxically *faster* spawns. The enemy concentrates.
  Safe to destroy up to 50% with no effect; scales linearly past that.
- Player death is free, but *reinforcing* a dead player adds a random chunk of spawn points —
  sometimes 6× faster next patrol. This is the engine of the "death spiral": deaths feed pressure.

**Areas of Influence ("heat"):**
- Objectives, medium/heavy outposts, and the extraction point each radiate heat: full strength
  within 50m, linear falloff to zero at 150m, worth up to +50% spawn rate (some +10% more).
- Extraction *always* radiates — you cannot turn it off. Hanging around extraction pre-completion
  is quietly costing you.
- Heat sources don't stack — only the strongest overlapping one applies. Static-spawn-gated: an
  objective stops radiating once its defenders are dead OR the objective completes, whichever first.
  This is a subtle genius detail: **clearing a base's garrison removes its spawn-pressure aura.**

**Player groups:** players within 75m of each other form one group; each group fills its OWN bucket.
Four spread-out players quadruple the spawn rate. Splitting is genuinely dangerous in HD2 — not
because of a design rule but because the math punishes it.

**Worked example** (solo, level 4, baseline 240s): all outposts destroyed → 204s. Primary complete →
56s. Standing at extraction → **a patrol every 37 seconds.**

## 3. Where patrols spawn — the part that surprised us

- **Player safety bubble: no spawns within 85m of any player.** Hard rule.
- **Target distance: exactly 125m** from the associated player (90-140m in practice with terrain
  adjustment). This band is the "eligible spawn space."
- Orientation: toward a random active outpost if any remain (any size), else nearest map edge.
  The fiction: patrols are *coming from somewhere*.
- **There is NO line-of-sight check. At all.** Patrols spawn in thin air in plain sight — at 125m
  players simply cannot perceive the materialization. Gergin's comment: "Patrols will absolutely
  spawn right in front of you." The distance band IS the anti-pop-in mechanism, not visibility
  validation.
- Spawn *blocking* is possible: if player bubbles cover the entire eligible arc (e.g. team stands
  near the map edge after clearing all outposts), no patrol spawns. HD2 accepts this as a legitimate
  player win — exploiting it is a known extraction-speedrun tactic.
- Patrols despawn 175m+ from the nearest player when not in combat — the world doesn't accumulate.

**Direct consequence for GF:** our pre-fix wave planner raycast-validated LOS for every candidate
inside a 65-140 stud band and *stalled the entire wave economy* on open terrain. HD2's answer is
simpler and better: distance alone is the validation. Our 150-210 stud relaxed fallback (2026-12-01)
was the right instinct; HD2 evidence says plain-sight spawns even at ~125 studs-equivalent are fine.

## 4. Reinforcement calls — the interruptible escalation microgame

The most important *interactive* spawn mechanic:

- Designated small units (bots: troopers/raiders/commissars; bugs: scavengers/hunters/warriors) can
  signal reinforcements when they spot a player.
- The signal is a **visible, interruptible act**: bots fire a red flare skyward; bugs rear up, scream,
  and vent orange pheromone mist. Channel time is the player's window.
- **Killing or even staggering the signaler before completion prevents the entire reinforcement.**
  An attentive team can theoretically prevent all reinforcements — the skill ceiling mechanic.
- Reinforcements arrive ~10 seconds later near the signaler: dropships descend, bug holes open.
- **One reinforcement event at a time, map-wide cooldown ~2-5 minutes** (scales with difficulty and
  player count; Localization Confusion booster extends it ~10-15%).
- Triggering a reinforcement can slightly delay the next *patrol* if it's near the end of its
  cycle (max ~1/6 of baseline) — the systems interact rather than pile up.

The design triangle this creates: chaff units are simultaneously (a) fodder, (b) the reinforcement
threat, and (c) a priority-targeting decision for the player. "Shoot the commissar before the flare"
is HD2's most iconic microinteraction, and it costs the AI nothing — no cleverness required.

## 5. AI behavior — deliberately simple agents

HD2's enemy AI is not sophisticated, and that is the point:

**Terminids:** almost all melee. They run at you. Chaff (scavengers) swarm in numbers; hunters
leap and flank with erratic movement; stalkers are the rare genuinely evasive unit; chargers are
linear bulldozers; bile units are area-denial artillery. The design space is *role variety in the
mass*, not individual cleverness. Pressure = space compression: bodies closing distance.

**Automatons:** ranged. They march toward you while firing in loose lines — suppression by volume.
Cover usage is minimal; they don't flank smartly. Rocket troopers, berserkers (melee rushers),
devastators (armored gun platforms), hulks/tanks/gunships as armor anchors. Pressure = making
exposed ground lethal: firing lanes.

**What neither faction does:** bounding overwatch, cover reservation, coordinated role assignment,
retreat logic, morale. The two factions are two *spatial problems* (things closing in vs. things
that can see you), and the mass composition is the difficulty knob.

**Population cap:** a global cap exists; when too many units are active, patrols simply don't spawn
until the population drops. Simple, effective, invisible.

**Why it works:** readability. In a 30-enemy mass the player can still parse threat priority —
the charger, the bile titan, the commissar about to flare — because chaff behavior is predictable.
Clever individual AI in a mass is wasted compute AND hurts readability: players can't track 20
unique behaviors, they can track 20 predictable bodies + 3 distinct threats.

## 6. Gap analysis — GF today vs HD2

### Already aligned (post 2026-12-01 fodder pivot)
- Rifle-dominant composition: waves at 62-67% riflemen, specialists one-each and readable. ✓
- Fodder press behavior: close hard, keep moving, never retreat. ✓ (matches bug/bot advance)
- Spawn distance band 65-140 — nearly identical to HD2's 85-140. ✓
- Population cap (activeCap 16 solo scaling per player). ✓
- Extraction as max-pressure phase. ✓ (HD2: extraction heat + post-objective ×4)
- Wave telegraph banners ("ACTION WAVE INCOMING"). ✓ — HD2 does NOT telegraph patrols; this is
  ours and it's good.

### Structural gaps, ranked by value-per-effort

1. **LOS spawn validation is stricter than HD2's — drop it beyond close range.** HD2 proves
   distance-only validation works at 125m-equivalent. Our relaxed fallback (150+) is live but the
   strict pass still gates 65-140. Recommend: waive LOS beyond ~120 studs entirely; keep it only
   for close spawns where pop-in is truly visible. Small change, ends all spawn stalls. *(half day)*
2. **Interruptible reinforcement signal.** Our officers call reinforcements but there's no visible
   channel pose the player can disrupt. Add: visible flare/channel animation 1.5-2.5s, killing or
   staggering the officer during it cancels the call. This is the single highest-value mechanic in
   HD2's repertoire — turns fodder fights into priority-targeting gameplay. *(1-2 days)*
3. **Patrol system — the ambient pressure layer.** Timer-bucket spawning squads that enter the map
   oriented from stronghold/outpost directions and walk paths crossing player positions. This is
   what makes HD2's world feel hostile rather than reactive. We have garrisons (static) and waves
   (reactive) but nothing that *hunts*. All primitives exist (spawn validation, squad composition,
   waypoint movement). *(2-3 days for a v1)*
4. **Heat/area-of-influence pressure.** Spawn rate responds to player proximity to objectives and
   extraction. We have global alert escalation instead — same spirit, but spatial heat creates the
   "do we really want to hit this now" decision texture. Fold into patrol v1 or wave cadence. *(1 day)*
5. **Fabricator/nest producers.** Structures that trickle units until destroyed — gives players
   agency over the spawn economy and makes strongholds matter beyond loot. Needs the stronghold
   layer (operation sites exist; producers would attach there). *(2+ days, depends on sites)*
6. **Post-objective pressure surge (×4).** Completing the primary should meaningfully change the
   pressure curve, not just enter "extraction phase" by label. Cheap: it's a threshold multiplier
   on systems we already have. *(hours)*

### What we have that HD2 doesn't (keep — it's our identity)
- Squad blackboard coordination: bounding overwatch, cover reservation, flank limits, commander
  influence. In HD2 terms this is wasted on chaff but valuable for **specialists** — our officer/
  marksman/heavy layer can be smarter than HD2's because there's only 2-4 of them per squad.
- Wave telegraphing with bearing/direction — player-facing information HD2 never gives.
- Difficulty-scaled sigma/accuracy model with evidence-accumulation perception.

### The synthesis the pivot implies
**Fodder simple, specialists smart.** Riflemen should stay dumb-press (HD2 chaff); the 1-2
specialists per squad are where our richer AI investment should concentrate. This is cheaper
compute-wise AND more readable — exactly the lesson of HD2's design.

## 7. Calibration targets stolen wholesale

Numbers worth borrowing directly until playtesting overrides them:

| parameter | HD2 value | GF today | recommendation |
|---|---|---|---|
| spawn safety bubble | 85m | 65 studs | raise to ~85 |
| spawn target band | 90-140m | 92-126 (strict) / 150-200 (relaxed) | unify at ~95-140, drop the relaxed band once LOS waived |
| patrol despawn range | 175m | — | apply to any future patrol system |
| reinforcement channel | visible, interruptible | invisible | implement |
| reinforcement cooldown | 2-5min map-wide | per-officer | add map-wide gate |
| post-objective multiplier | ×3.6 rate | extraction phase floor | real multiplier |
| heat falloff | 50m full → 150m zero | — | copy when heat lands |
