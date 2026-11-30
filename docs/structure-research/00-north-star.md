# 00 — North star: what a great assault feels like in Galactic Force

Date: 2026-11-30. Author: epsilon (Devin). Status: vision frame for the structure-research series.
This document is the filter: every case-study translation (docs 01–06) and every stamp-system
stage is evaluated against whether it serves one of these beats. If a proposed feature serves
no beat, it's ornament. If a beat has no serving feature, that's the real gap list.

Grounding: SPEC_RAW design priorities (shooting feel > complete loop > readability > Xbox One
performance > cinematic presentation > replayability), OPERATION_ARCHITECTURE pacing targets
(standard op 15–20min; primary engagement 3–5min), ART_DIRECTION_HD2 faction identity, and the
tactical-placement pipeline already built (docs/terrain-rework/10, stages 1–2 shipped).

---

## The fantasy in one sentence

You are four soldiers hundreds of meters from a hostile military position that you can *see*,
and everything between here and there is a decision.

Not a maze. Not a shooting gallery. A *problem with a view*.

## The eight beats of a great assault

### 1. The read (30–90 seconds, before any shot)

The squad crests a ridge or rounds a canyon bend and the installation is *there* — visible,
legible, already dangerous. Before committing, a good squad reads it: where are the walls,
where are the guns, where do the patrols walk, which approach is suicide and which is merely
deadly. The game *rewards the read*: everything you can scout from outside is real information
that holds when you go in.

**Systems requirements**: installations must be legible at battlefield range (silhouette +
lighting language, not UI markers). Interior layout partially inferable from exterior structure.
Terrain must offer observation positions — which is why overwatch-aware placement matters.
What defenders are doing must be visible (patrols, posted sentries), not hidden in spawn tables.

### 2. The plan (10 seconds of voice chat)

"Take the relay down first or they call in reinforcements. We go in through the south gate,
marksman on that tower. Hit the core and get out." A great installation produces a plan — it
has *exploitable structure*: dependencies (shield generator protects the keep), vulnerabilities
(a blind gate, an unmanned flank), and assets worth prioritizing (the mortar before the crates).

**Systems requirements**: installations need functional interdependence (physical coupling —
the generator actually projecting the shield), graded target value, and approach asymmetry.
Uniform positions with uniform defenses produce no plans, only attacks.

### 3. The approach (1–3 minutes of rising tension)

Movement toward the position under increasing exposure. The terrain gives way — concealment
thins, sightlines open, the last hundred meters are naked. This is where stage-2 tactical
placement already pays off: the concealed approach exists but ends *before* the wall, not at it.
Patrol timing matters. Someone is always the first to be seen.

**Systems requirements**: installations sited so approach space exists at multiple exposure
levels (already shipped). Defender patrols external to the walls. Contact-before-the-objective
as a designed feature, not noise — the patrols ARE the outer defense layer.

### 4. The breach (the loudest ten seconds of the mission)

The moment the squad commits: a gate blown, a wall segment dropped, a sprint across the kill
zone, a sentry silenced half a second too late. Everything before was setup; this is the hinge.
The breach must be a *decision with a cost* — which is why entrances matter, why gate width
and orientation toward lanes matter, why "which wall arc do we come over" is a real question.

**Systems requirements**: multiple physically distinct breach options per installation (gates,
blind arcs, vertical options). Defenses oriented — meaning orientation is load-bearing, which
today it is not at all (yaw never passed). Alarms/reinforcement logic that makes a *loud*
breach expensive and a *quiet* breach possible but fragile.

### 5. The interior fight (2–4 minutes, the core engagement)

Inside, the position becomes a close-quarters problem: cover lanes between the keep and the
wall, defenders repositioning to manned positions, the objective visible but not free. This is
the beat the current system fails hardest: defenders spawn on a ring in the court instead of
manning the nests and towers, so the interior fight is geometry-less. The position should fight
back *through its layout* — that's what the fortifications are FOR.

**Systems requirements**: manned fortifications (stage B — spawn markers at nests/towers/gates,
defenders using cover facing the threat direction). Interior zoning that creates lanes and
pockets rather than one open court. Cover budget scaled to exposure. The interior must be
navigable under fire — clearance validated, not hoped for.

### 6. The objective act (the reason you came)

The core exploding, the console captured, the gun breech burning. Combat-first per the spec:
the satisfying version is physical destruction — the emitter core shattering, the artillery
brewing up — with aftermath: rubble, fire, smoke plume visible across the map. The act should
change the position, not just check a box.

**Systems requirements**: destruction aftermath (vocabulary exists: Rubble piece unused).
Physical coupling consequences — the shield actually drops, the reinforcement stream actually
thins when the relay dies. The objective act must be legible at range: other squads/teammates
a kilometer away should see the plume and know.

### 7. The turn (30 seconds of reversal)

The position is spent and the mission inverts: defenders become attackers as reinforcements
vector in, the squad's ammunition and ability economy is depleted, and the installation they
just took becomes either a temporary fortress or a trap depending on what's left of it. The
best moments in the genre are this inversion — you came to break the fort, and now the fort
is the only cover you have.

**Systems requirements**: reinforcement response keyed to the alarm/noise economy. Installations
that remain *useful* as defensive positions for the players — cover works both ways, which is
free if manning is position-based rather than spawn-table-based. An extraction crescendo that
threatens the exit.

### 8. The exfil (the remembered minute)

The run to the extraction pad under pressure, the last stand on open ground (extraction siting
already seeks high exposure — correct). What the squad remembers is almost always this minute,
and it's shaped by everything before: how much the approach cost, whether the turn went loud.

**Systems requirements**: already largely shipped (extraction exposure preference, pad design).
The missing piece is continuity: the extraction fight should inherit the consequences of the
assault — dead garrisons don't respawn, triggered alarms echo forward.

---

## Design axioms derived from the beats

1. **The installation is a puzzle with a view.** If you can't scout it, it's noise. If scouting
   doesn't pay, it's decoration.
2. **Defense is positional, not numerical.** Doubling garrison count is never the answer;
   manning the wall correctly is. Enemy quality-of-position is the difficulty knob.
3. **Every approach is a cost curve, not a gate.** No impossible approaches, no free ones.
   Concealed approaches end before the wall — stealth gets you close, not inside.
4. **Interdependence creates plans.** A position made of independent objects is a list; a
   position made of coupled systems is a puzzle. Physical coupling over conceptual coupling.
5. **The objective act must change the world visibly.** Aftermath, plume, dropped shield —
   legible at range, permanent for the mission.
6. **The fort is a weapon whoever holds it.** Cover and fortification are faction-neutral
   physics. If defenders can use a position, players can turn it.
7. **Orientation is meaning.** A wall ring rotated to face the real threat direction is a
   different position than the same ring at yaw zero. Orientation is the cheapest variety
   and the cheapest tactical depth in the system.
8. **Budgets are beats, not bookkeeping.** Xbox One part budgets constrain how MUCH position
   we build; the beats constrain WHAT we build first. When in conflict, beats win and the
   position gets smaller, not dumber.

## What this document is not

Not a feature list. Not a rejection of the catalog's staged plan — the stages A–F in
docs/terrain-rework/12 map onto these beats (orientation → beats 3/4, manning → beat 5,
validation → all, vocabulary → beats 1/6, parameterization → replayability pillar). The case
studies that follow test whether other games' solutions serve these beats better than what
the catalog proposed in the abstract.
