# Ghost Recon compounds — case study

Author: epsilon. Date: 2026-11-30. Sources: Prima Games Wildlands guides (Unidad Forces,
F.O.B. Armadillo walkthrough, mission-planning tips), Steam community mission-planning guide,
developer portfolio confirmations (Mihai Ionita, Wildlands level designer). Wildlands is the
deepest reference for *credible military* installation design in open-world shooters.

---

## 1. Military zoning anatomy

Ghost Recon compounds read as functioning military positions because their internal layout is
**functional zoning**, not decorative scatter. Recurring zones and their spatial logic:

- **perimeter** — walls/fences with a small number of formal entry points; barricade lines
  with firing slits facing the gates ("stacked barricade defenses with tiny windows" at
  F.O.B. Armadillo's main gate — defense shapes the approach even before the wall)
- **gate/checkpoint** — guard hut, vehicle barrier, the disciplined face of the base. Gates
  can't be climbed but can be rammed or blown — physical loud options built into the geometry
- **towers at the perimeter** — sniper positions overlooking approaches; F.O.B. Armadillo
  fields three snipers on different towers covering different arcs. Tower placement is arc
  coverage, not decoration
- **command/HQ** — interior, often the largest or most protected structure; officers and
  objectives live here
- **motor pool / hangar** — vehicles parked in rows, often near the gate for sortie logic
- **supply/logistics** — crates, fuel, ammo — frequently volatile (explosive hazard by design)
- **infrastructure** — generators, alarm towers, drone jammers, comms equipment. These are
  spatially distributed and *power-coupled*: alarms can be killed at the panel OR by killing
  the generator feeding them
- **civilian presence** — workers/canteens/noncombatants inside some bases, complicating
  loud approaches (a soft constraint that shapes tactics without a fail state)

Zoning relationships: command deep inside, logistics near motor pool, infrastructure at
power/distribution logic positions, towers at perimeter high points. The layout is *readable
as a system* — a scout can infer where the generator must be from where the alarms are.

## 2. Manning the defense (the core lesson for us)

- **Defenders hold positions tied to the structures**: snipers in towers, checkpoint guards at
  gates, patrols on routes between zones, stationary posts at infrastructure. Nobody just
  stands in a ring around the center.
- **Tower snipers are the priority target** — Prima's guide says it outright: "Snipers should
  always be the first priority whenever entering enemy territory." The design EXPECTS target
  prioritization and positions defenders to create it.
- **The scope-glint telegraph**: sniper scopes shine in the light, brightening until the shot
  fires. Threat readability at distance — you can scout which towers are occupied by looking
  for glints. Geometry + behavior = information.
- **Patrol routes connect zones** — guards walk between functional areas (gate ↔ motor pool ↔
  command), creating timing windows the stealth assault exploits. The patrol isn't random
  ambient motion; it services the base's logic.
- Alert response is positional: when the base goes loud, defenders USE the fortifications —
  barricades, towers, interior cover — rather than abandoning them to charge.

## 3. The recon and assault loops

**Recon doctrine** (documented in guides as the intended loop): stop outside the mission area,
then inventory — entrances/exits, hostile count, enemy assets, infrastructure (generators,
alarms, jammers), civilians, patrol patterns, cover, LZs. The Tacmap/tags make the inventory
shareable across the squad. **"The obvious entrance to a base is rarely the one you should
take"** — gaps, pipes, rooftop routes, and drive-through options are deliberately present.

**Reconnaissance by fire** is a real tactic: deliberately alert the base and observe the
response — where reinforcements vector in from, which positions defenders man. The defense
plan being *consistent* is what makes this possible — and consistency is a design choice.

**The escalation ladder**: Unidad calls reinforcements "as soon as they perceive they are
being overwhelmed" — first vehicles along roads, then attack helicopters as the patrol level
rises. Escalation is graduated and vehicle-class-based, and crucially it responds to perceived
imbalance, not just detection — aggressive tactics against a stronghold are "simply met by
more and more reinforcements until you're overwhelmed." Loud is punished by escalation math,
not by failure states — matching Far Cry's loud-is-valid philosophy but with a harsher cost
curve against hard targets.

**The stealth-to-violence spectrum**: graded options (ignore enemies entirely → sync shots →
suppressed fire → loud) rather than binary stealth/loud. Sync shot is the co-op signature:
simultaneous takedowns of mutually-watching guards solve the witness problem.

## 4. Translations into our stamp system

1. **Zoning is the stronghold's missing layer.** Our keep+crates are decoration; zone the
   interior functionally: command (keep), logistics (crate clusters), motor/staging area,
   infrastructure (power/comm), gate checkpoints. Crates cluster near the staging area, not
   wherever they fit. *(zoning — beat 1/5)*
2. **Alarm infrastructure should be power-coupled.** When alarms arrive (Far Cry study):
   alarm points + a generator/power object — killing either attack vector works. Two
   physically distinct sabotage paths per site. *(alarm-economy, physical-coupling — beat 2)*
3. **Towers must be manned by the units players most want to kill first** — marksmen. The
   glint lesson: make occupied towers readable at range (a scope glint, a scanning light).
   Scouting quality-of-information is beat 1's entire substance. *(garrison-manning — beat 1/5)*
4. **Gate checkpoint anatomy.** Our gates are wall omissions with posts — add the checkpoint
   layer: a guard post position, barricade lines with firing positions facing the entrance
   approach. The gate is where the defense is *supposed* to be strong — make it strong, and
   make other entries exist because of it. *(vocabulary, zoning — beat 4)*
5. **Perimeter defense arc-coverage.** Three towers covering the same arc is waste; towers
   should distribute across approach arcs. When orientation lands (stage A), tower arcs should
   bias toward lane-heavy directions. *(orientation, garrison-manning)*
6. **Escalation responds to overwhelm-perception, graduated by class.** Our reinforcement
   economy already scales with alert — extend: reinforcements escalate in composition
   (infantry wave → heavier wave → walker/elite response) with sustained loudness, and the
   first response vectors along terrain lanes with travel time. *(alarm-economy — beat 7)*
7. **Non-obvious entries must exist because the obvious one is strong.** Validation should
   check: at least one non-gate entry option per walled site (a low wall arc, a terrain
   overlap, a blind approach) — the "obvious entrance is rarely the right one" principle.
   *(validation — beat 4)*
8. **Defense consistency enables recon-by-fire.** Positional manning + consistent patrol
   logic means observing players can LEARN the defense. Never randomize defender positions
   mid-assault — the plan players form must remain valid. *(garrison-manning — design rule)*
9. **Volatile logistics.** Supply zones inside bases should be destructively volatile —
   munitions cook off, fuel burns. Interior volatility rewards the loud breach with spectacle
   and gives the interior fight texture. *(vocabulary — beat 5/6)*
10. **Witness spacing as stealth difficulty.** Ghost Recon's sync-shot problem (guards
    watching each other) is difficulty design: mutually-visible posts resist stealth. When
    spawn markers land, their sightline overlap becomes a tuning knob — higher difficulty =
    more witness overlap. *(garrison-manning, parameterization)*
