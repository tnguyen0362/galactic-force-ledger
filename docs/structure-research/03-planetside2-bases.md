# Planetside 2 bases — case study

Author: epsilon. Date: 2026-11-30. Sources: cmdrcyrious.com bases guide, official
planetside2.com "How to Capture a Tech Plant" tactics article, planetside.fandom.com
(Amp Station, Generator), wiki.planetside-universe.com (SCU). PS2 is the industry's most
developed reference for physical sub-objective coupling — systems that interlock spatially,
not just logically.

---

## 1. The sub-objective stack (the core lesson)

PS2's defining structural mechanic: **physical systems that depend on physical systems,
forming a destructible dependency stack inside one position.**

### Shield generators

- Force fields come in two types: **non-transparent** (block everything) and **transparent**
  (block projectiles, infantry can pass). Same shield can be non-transparent one side,
  transparent the other.
- **The icon on the shield surface corresponds to the generator projecting it.** The coupling
  is *legible in the world* — you can read which generator feeds which barrier by looking at
  the barrier. No UI needed.
- Generators are **immune to damage**. The only attack: walk up, hold interact for 10 seconds
  to overload → the generator dies over **2 minutes** → **defenders can stabilize it back**
  with the same interaction. The sub-objective is a *tug-of-war timer*, not a HP pool —
  destruction is a process the defense can contest.
- Directional placement: gates and lift-shields have their own generators, positioned near
  what they protect — the attacker can infer system topology from geography.

### The SCU (Spawn Control Unit) — the decapitation objective

- Powers the defenders' spawn room AND its protective shield/pain field. Kill the SCU and
  **defenders can no longer spawn at the base** — the siege's decisive act.
- The SCU is itself nested behind shields, which drop either at ~50% capture progress or
  behind their own dedicated shield generator. The dependency chain: *gate shields → interior
  → capture progress → SCU shield → SCU*. Depth of stack varies by base type.

### The layered assault sequence this produces (official Tech Plant guide — six steps)

1. Get through the gates — vehicle shields flanked by towers; use Gate Shield Diffuser
   vehicles (equipment bypass) or infantry infiltration to reach the generator
2. Secure a base of operations — capture the watchtower sub-base for a forward spawn +
   terminals: **attackers capture staging positions inside the siege**
3. Suppress the defender's spawn point — containment before destruction
4. Kill the two shield generators (in outlying buildings) — main building opens
5. Capture the point (second floor — interior vertical fight)
6. Kill the SCU — the base stops resisting

The sequence is not scripted — it emerges from the physical dependency stack. Different squads
run steps in parallel or different orders; the structure permits rather than dictates.

## 2. Base anatomy and attacker/defender asymmetry

**Archetypes**: amp stations (single shielded point, hardest shell), tech plants (open
complex, distributed outbuildings), bio labs (interior-focused, airpads), containment sites
(SCUs protecting surface spawns). Defender advantages: spawn proximity, interior positions,
shield asymmetry (friendly forces pass freely). Attacker advantages: numbers concentration,
vehicle superiority in the exterior, initiative, equipment bypasses.

**Vehicle-infantry zoning** is explicit: vehicle shields pass infantry but block vehicles —
the wall becomes a filter, sorting the assault into an infantry problem inside and a vehicle
problem outside. Gate Shield Diffusers are the equipment-keyed bypass — preparation beats the
filter, creating a loadout-level decision.

**Failure modes documented publicly**: bio lab airpads and tower fights degenerate into
meat-grinder stalemates when the interior fight has too few approach vectors — lesson:
interior positions need multiple simultaneous approach lanes or sieges stall.

## 3. Why it works (and when it fails)

- **The dependency stack IS the mission design.** No scripting needed: the physical
  interlocking of shields/generators/SCU produces a natural assault sequence with real
  decision points. Compare our THRONEFALL family, where the shield-generator→stronghold
  dependency is a pure quest gate with zero physicality.
- **Tug-of-war sub-objectives keep the defense playing.** Because overloads can be stabilized,
  the defense has meaningful counter-play at every layer — the assault is a conversation, not
  a countdown.
- **Legible coupling** (shield icons) turns system topology into scouting information — players
  plan the attack order by reading the base.
- **When it fails**: single-lane interiors stall; bases where the sub-objectives are too close
  together collapse into one fight instead of a sequence.

---

## 4. Translations into our stamp system

1. **Physical coupling is the flagship missing system.** Our shield-generator objective sets
   a write-only attribute; implement the actual projection: stronghold gains shielded arcs/
   gate barriers while the paired shield-generator site lives. The capture gate then becomes
   a physical barrier, not a refusal message. *(physical-coupling — beat 2/4)*
2. **Legible coupling geometry.** Whatever projects the shield must be inferable: energy
   conduits/cables drawn physically from the generator direction, or the shield surface
   tinted to match the generator's glow. Players should deduce "kill that first" by looking.
   *(physical-coupling — beat 1/2)*
3. **Tug-of-war destruction for infrastructure objectives.** Overload-and-defend beats
   HP-pool destruction for coupled objectives: interact to start a 60-120s destruction
   cascade, defenders can interrupt/reverse. Converts destroy objectives into contested
   processes — and the defend mechanic already exists in our vocabulary. *(physical-coupling,
   alarm-economy — beat 6)*
4. **Directional shield types as breach design.** Transparent (infantry-pass) vs solid
   (vehicle/class-blocking) shields let a walled site filter *how* it can be assaulted —
   cheap to implement as CanCollide rules per team/class once shields exist. *(physical-coupling)*
5. **Sub-objective spatial distribution matters.** PS2 puts generators in outlying buildings —
   the sub-objective is at a DIFFERENT position than the prize. Our prereq sites are already
   separate positions (correct); keep them within supporting sightline of the primary so the
   defense reads as one system. *(zoning — beat 2)*
6. **Decapitation objectives.** The SCU lesson: the most valuable target is the one that ends
   reinforcement. Our comms relay already gates reinforcement globally — embody it: the relay
   site's destruction should visibly stop reinforcement calls *from that region*, making it a
   true decapitation target worth prioritizing. *(alarm-economy, physical-coupling — beat 2/6)*
7. **Attacker staging inside the assault.** PS2's watchtower foothold: consider optional
   capturable forward positions near primaries (a supply cache the squad can flip into a
   resupply point). Ambitious — flag as later work, but the pattern is proven.
   *(parameterization — beat 7)*
8. **Multiple simultaneous approach lanes are a validity requirement.** PS2's stalemate
   failures are the negative proof: our validation should reject sites where the objective
   interior has fewer than two distinct approach lanes — the lanes metric already exists in
   tactical profiling. *(validation)*
9. **Equipment-keyed bypass.** Gate Shield Diffusers = preparation beats the filter. Translate
   loosely: squad equipment/ability choices should interact with site defenses (a support
   tool that temporarily drops shield arcs). Defer to abilities work — note the pattern.
   *(physical-coupling — later)*
