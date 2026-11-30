# Far Cry outposts — case study

Author: epsilon. Date: 2026-11-30. Sources: GameFAQs Far Cry 5 guide (SENIORBILL), Prima Games
FC3/FC5 outpost guides, GamerGuides FC3. Mechanically consistent across FC3/4/5/6 — the outpost
formula is the most iterated assaultable-position design in the industry.

---

## 1. Anatomy of an assaultable position

Far Cry outposts are **converted civilian/industrial infrastructure** — farms, packing
facilities, auto shops, fuel depots — occupied and fortified. This is a deliberate legibility
choice: players already know what a farm looks like, so the military layer (alarms, guards,
cages, defenses) reads instantly against the civilian backdrop. The visual language: black
smoke rising above hostile outposts, visible at long range — you can scout the map for smoke
columns (compare HD2's orange nest smoke — the genre agrees on this).

Typical composition:
- **1–3 alarm panels** per outpost — tall posts with red klaxons, control panel at the base
- **5–10 defenders** in light/medium outposts (more deeper in the game): mix of patrols,
  stationary guards, elevated snipers, heavies
- **caged animals** — releasable chaos weapons (they attack captors when freed)
- **hostages** — freeing them grants temporary allies
- flammables/explosives placed as environmental options (fuel tanks, ammo stashes)
- high grass/brush ringing many outposts — the stealth approach medium, deliberately grown
  right up to the perimeter
- interior verticality: warehouse roofs, watch towers, water towers — elevated defenders
  overlooking approaches

## 2. The alarm economy (precisely)

The alarm system is the load-bearing mechanic — everything else orbits it:

1. **If a guard spots you, their first reaction is often to RUN FOR THE ALARM.** The run is
   the counterplay window — you have seconds to drop them before they reach the panel. Position
   knowledge = power: knowing where panels are shapes target priority.
2. **Shooting a panel disables that panel only. Disabling one by hand shuts down ALL alarms
   in the outpost.** Two interaction verbs with different risk/reward: ranged disable is
   partial but safe, infiltration disable is total but committed.
3. **If the alarm sounds, reinforcements arrive via nearby roads in ~30 seconds** — travel
   time and a physical vector (jeeps on roads), not a spawn-in-place cheat. Reinforcements
   scale with campaign progress; can include infantry, gun trucks, aircraft at high tier.
   Nearby patrols join them.
4. **Reward tiers make the stealth arc explicit** (FC3): 500 XP base liberation / 550 XP
   no-alarm / **1500 XP undetected** — a 3× multiplier for perfect stealth. FC5 same shape in
   cash: $1000 undetected / $400 no-alarm / nothing if the alarm sounds — but liberation
   itself always pays. **The failure state is a lost bonus, never a punishment** — loud is a
   valid strategy with a price tag, not a fail state.
5. Detection semantics are precise: "undetected" can be earned even with bodies discovered —
   detection means being actively SEEN. Bodies raise suspicion but don't count as detection.
   This distinction creates the body-hiding metagame.
6. **Counterplay depth**: suppressors, bow, takedowns, stone-throwing to lure isolated guards,
   hiding bodies, killing elevated snipers first (they're watchful), disabling alarms before
   engaging. The entire player toolkit is relevant to exactly one question: can I keep the
   alarm silent?

## 3. Why it works

- **One mechanic, total clarity.** Every element of the outpost is legible through the alarm
  lens. Players understand outposts instantly and mastery is measurable (the bonus tiers are
  a skill ladder).
- **The scout-then-execute rhythm.** Tagging enemies, counting alarms, planning entry — the
  recon phase is real gameplay because the information is accurate and actionable. The outpost
  is a puzzle with a view (our north-star beat 1 — Far Cry is the proof this beat works).
- **Multiple valid approaches by construction.** Sniping from the hills, stealth through the
  grass, animal-release chaos, frontal assault — the SAME outpost supports all four because
  the mechanics are systemic, not scripted. Variety comes from player expression.
- **Escalation is failure-tolerant.** Loud doesn't end the mission — it changes it. The best
  Far Cry stories players tell are the botched stealth runs, and the design protects that.

---

## 4. Translations into our stamp system

1. **Per-installation alarm objects, physically embodied.** Each major site gets 1–3 alarm
   points (use Kit_Ascendancy_Beacon or a terminal variant) — destructible/interactable.
   Shooting one disables that one; reaching and slicing one silences the whole site.
   *(alarm-economy — beat 2/4)*
2. **The run-for-the-alarm behavior.** When a garrison member spots the squad, nearest
   alarm-capable unit pathfinds to the alarm point. The run IS the counterplay window.
   Requires: alarm positions as site metadata (builders emit them, like spawn markers).
   *(alarm-economy, garrison-manning — beat 2/4)*
3. **Reinforcements arrive with a vector and travel time.** No spawn-in-place: reinforcements
   come from off-site (nearest road-equivalent/terrain lane, or dropship insertion at distance)
   20–40 seconds after the alarm. The delay and direction are both counterplay surface.
   *(alarm-economy — beat 7)*
4. **Reward-quality tiers.** Track per-installation assault quality: undetected / no-alarm /
   loud. Pay it in the reward ledger — the multiplier is the stealth incentive HD2 lacks and
   Far Cry proves. Our reward pipeline already keys off installation types; quality multiplier
   is additive. *(alarm-economy — reward hook)*
5. **Detection semantics: seen vs heard vs bodies.** Our theater alert is purely noise/LOS
   driven globally. Installation-level detection needs the Far Cry distinction: suspicion
   (bodies/missing patrol members) ≠ detection (eyes on player). Suspicion raises patrol
   density; detection triggers the alarm run. *(alarm-economy)*
6. **The defensive roster shapes target priority.** Elevated watchful positions (our towers)
   should hold the enemies players most want to remove first — which means towers must be
   manned, which means spawn markers. Everything routes through stage B again.
   *(garrison-manning — beat 5)*
7. **Approach mediums as deliberate placement.** Far Cry grows stealth grass to the perimeter.
   Our equivalent: vegetation/concealment placement near installations should be a placement
   input, not luck — when tactical placement picks a site, prefer or plant concealment on at
   least one approach arc. *(parameterization, terrain-conformance — beat 3)*
8. **Civilian-infrastructure legibility lesson** — translated: our sites should read as
   functional military versions of their purpose. A supply cache should look like logistics
   (crates, canopy, manifest terminal) because it IS logistics. Already half-true in our
   builders; keep as a design rule. *(zoning — beat 1)*
9. **Loud-is-valid design.** Never punish the loud path mechanically beyond the reinforcement
   cost. The bonus economy carries the stealth incentive; the mission must remain completable
   and fun loud. *(alarm-economy — design rule)*
10. **Chaos options inside bases.** Far Cry's cages/flammables translate to: destructible
    munitions stockpiles inside artillery/supply sites that cascade, or captured-equipment
    release. Interior volatility gives the interior fight its texture. *(vocabulary — beat 5)*
