# HD2 outposts & fortresses — case study

Author: epsilon. Date: 2026-11-30. Sources: Simon Sundström level-design portfolio
(simonsundstrom.com/helldivers-2 — primary, an actual HD2 level designer), helldivers.wiki.gg
(Automaton Outpost, Automaton Fabricator, Bug Nest, Bug Hole, Bug Breach, Dropship),
helldivers.fandom.com (Spawn Mechanics — community reverse-engineering, marked as working
theory), N4G/Reddit commissar-flare analysis, Steam forums.

---

## 1. How HD2 builds installations

### The architecture (confirmed by a level designer)

A "level" in HD2 is **a confined authored area inserted into procedural world generation** —
exactly our stamp architecture. Designer constraints (Sundström, primary):

- maximum diameter per level; **avoid circular layouts** because perfect circles become
  visible as artificial in the world generation — shape variety is camouflage
- designers hand-place: meshes, objective logic, **enemy spawn markers**, decals/VFX, lights,
  and **"random groups"** — randomized element groups inside authored levels, i.e. controlled
  variety within a fixed stamp
- pre-ship validation: navigation for ALL enemies, terrain paint across planets, nighttime
  lighting — a validation culture with named checks

### Spatial composition (the core layout method)

Sundström's stated method: break the level into **clearly defined areas** (a Super Earth base:
storage area / living area / work area), then use **height variation, color, and gameplay to
make each area distinct** so players can digest the space at a glance. **The objective area
gets extra weight — typically the highest point in the level.**

### The outpost taxonomy (wiki-confirmed)

| tier | contents | reward scaling |
|---|---|---|
| light outpost | 1 fabricator, barbed wire, contact mines, MG turret, trooper guards | 5 XP / 50 req |
| medium | 2–3 fabricators, walls, cages, multiple turrets incl. fusion repeaters, pillboxes, towers sometimes topped with heavy cannon | 10 / 100 |
| heavy | large area, pits/bridges/staging platforms/high walls, paired fabricators, multi-level pillboxes, elite garrison (tanks, factory striders), cannon towers | 20 / 150 |
| fortress | Super-Helldive-only magnitude, medium cannon turrets at disadvantageous points, sometimes a **Detector Tower at center** | — |

Terminid nests parallel this: light/medium/heavy/mega nests with 1–14 bug holes, holes
clustered (3–5 visible clusters), mega nests adding mutated-egg loot incentives.

### Fortress design principles (Sundström's own highlights)

- **Layered**: "the deeper you go, the more fortified it becomes" — defense-in-depth is the
  organizing principle, not a uniform perimeter
- **Multiple ways to enter the base** — explicitly designed, not emergent
- Large tower as centerpiece — the landmark organizing the layout
- **Start symmetrical, then break symmetry on one side** — asymmetry as deliberate craft
- Terminid fortress: giant central pillar landmark, the level spirals around it down into
  the nest core — verticality as descent-into-danger narrative
- S-shaped valley layout: breaks line of sight AND puts key objects at both ends of the S —
  geometry doing double duty

### Defense-in-depth for defense missions (Evacuate High-Value Assets)

Three explicit layers (outer/middle/inner), **each layer deliberately different gameplay**.
The inner "last stand" layer **removes the option to defend from the wall top** and places
turrets/ammo inside to force the intended within-walls defense — subtraction as a design tool.
Chokepoints pushed hard around objective pillars: enemies funneled into designed kill zones.

### The destructible-spawn-infrastructure pattern (the mechanical heart)

**Fabricators and bug holes continuously produce units until destroyed.** This is the single
most important structural mechanic in HD2:

- fabricator HP 1500, two destruction paths: grenade/explosive INTO the vent (demo force 20)
  vs raw exterior demolition (demo force 40) — a skill path and a power path
- bug holes same pattern: grenade inside vs heavy ordnance outside; you can physically fall
  into a hole and die — hazard detail
- destruction is visible and persistent: the orange smoke column stops, the nest goes quiet
- **produced units gather into roaming patrols** — installations are the SOURCE of map-wide
  pressure, not just a static garrison. Kill the factory and the patrol pressure in the whole
  region actually thins
- loot incentive embedded: samples inside nests/outposts, malfunctioning hellpods, eggs in
  mega nests — reward placed inside danger

### Turret anatomy

Cannon turrets/mortars follow automaton design philosophy: **glowing weak spot on the back** —
positioning counterplay. Attack angle matters; stealth approach grants weak-point access.
Consequence: turret ORIENTATION is a real defense decision and flanking is always live.

### The reinforcement alarm economy (the genre-defining mechanic)

Verified across wiki + community reverse-engineering:

1. An enemy unit spots the player → the unit performs a **visible, readable, interruptible
   signal**: automatons fire a red flare into the sky; terminids rear up and scream pheromones
   (orange mist). The tell is the counterplay window.
2. ~10 seconds later reinforcements arrive near the signaler (bot dropships / breach holes).
3. **Killing or staggering the signaler before the call completes prevents the wave entirely.**
   Perfect play can theoretically prevent all reinforcements.
4. Map-wide cooldown 2–5 minutes (scales with difficulty and player count), one event at a
   time; a booster exists to extend the cooldown.
5. Detection model: sound + LOS — one distant shot doesn't find you, sustained noise within
   ~150m does; scout armor shrinks detection radius. Alarmed squads propagate to squads in
   their line of sight.
6. **Design-evolution lesson**: originally only Commissars (a distinct, identifiable unit) could
   fire flares — creating a priority-target metagame. A later patch spread the ability to most
   bots. Community consensus (N4G/Reddit) is that this was a mistake: it destroyed the strategic
   removal layer — "that cherry is getting popped whether you like it or not." **Concentrating
   alarm capability in identifiable specialists creates gameplay; distributing it removes gameplay.**

---

## 2. Why it works

- **Destruction is the objective language.** Everything important can be shot apart with
  weapons, the act is visible at range (smoke column stops), and the consequence is real
  (spawning stops). No abstract completion — the world physically changes.
- **Installations are engines, not arenas.** Because fabricators produce patrols, the outpost
  matters even if you never enter it — it is the reason the region is dangerous. Destroying it
  is map-level impact, which makes an optional objective feel mandatory in a good way.
- **The alarm economy creates the stealth-then-loud arc for free.** Every encounter begins as
  a puzzle (can I kill the flare-unit first?) and degenerates into chaos (the drop is coming
  anyway) — and BOTH states are fun. The failure state is a different game, not a punishment.
- **Layering creates the deepening-commitment narrative.** Players feel themselves going
  deeper into danger because the fortification literally deepens. The level tells the story
  the mission script doesn't have to.
- **Legibility at battlefield range**: orange smoke columns, glowing weak points, detector
  towers, landmark pillars — HD2 never uses UI markers where geometry can speak.

---

## 3. Translations into our stamp system

1. **Destructible spawn-infrastructure is the missing objective type.** Our destroy objectives
   are static cores. Add: sites gain a spawner element (the stronghold keep or a dedicated
   fabricator-equivalent structure) that produces patrols in the region until destroyed —
   making optional destruction objectives regionally meaningful. *(vocabulary, alarm-economy —
   beat 2/6)*
2. **Two-path destruction.** Cores should have a weak-point path (flank/angle/inside shot —
   low cost, high skill) and a brute-force path (heavy ordnance — high cost). Our cores currently
   have uniform HP — add armor-facing directionality: rear/vent weak point with multiplied
   damage. *(vocabulary — beat 4/6)*
3. **Alarm capability concentrated in identifiable specialist units.** When we build per-base
   alarms: the flare-popper must be a distinct, recognizable unit type (our Officer is the
   natural fit), never distributed across all units. The HD2 commissar lesson is a proven
   negative example. *(alarm-economy — beat 2/4)*
4. **The visible interruptible tell.** Alarm calls need a seconds-long readable animation/effect
   (flare, signal beam) with a kill-or-stagger interruption window. Never instant, never
   invisible. *(alarm-economy — beat 2)*
5. **Alarm cooldown + one-at-a-time budget.** HD2's 2-5min map-wide cooldown prevents alarm
   spam from cascading into noise. Copy this exactly: per-base cooldown + global concurrent cap.
   *(alarm-economy)*
6. **Layered defense-in-depth for the stronghold.** Rezone the stronghold interior: outer wall
   (layer 1) → interior defenses/nests (layer 2) → keep (layer 3, most fortified). Today nests
   are at one radius in one ring — layering means graded density, and the keep/court as the
   final layer. *(parameterization, zoning — beat 5)*
7. **Multiple authored entrances, always.** HD2 designs multiple ways in explicitly. Our
   stronghold has 3 gates (good) but other sites have one or zero meaningful entry decisions —
   every walled site needs ≥2 physically distinct breach options. *(validation — beat 4)*
8. **Asymmetry as craft.** Start symmetric, break one side — cheap variety and better gameplay
   (memorable orientation cues). Implement as parameterization: one wall arc gets different
   treatment per seed. *(parameterization)*
9. **Turret weak-point facing = orientation is defense.** When TurretHead joins the vocabulary,
   turrets must face lanes — their weak backs must be flanking-vulnerable. Orientation of
   defensive pieces toward threat directions is a correctness issue, not polish.
   *(orientation, garrison-manning — beat 4)*
10. **Spawn markers are hand-authored data in HD2** — designers place them per level. Direct
    validation of stamp stage B: our builders must emit markers at nests/towers/gates.
    *(garrison-manning — beat 5)*
11. **"Random groups" inside stamps.** HD2 stamps contain randomized element groups — fixed
    skeleton, variable dressing. Our parameterization should randomize clutter/clutter-groups
    within fixed structural logic, not randomize structure. *(parameterization)*
12. **No perfect circles.** HD2 avoids circular layouts because they read as artificial in
    procgen. Our wall rings ARE perfect circles — vary radius per arc (polygonal/elliptical
    perturbation) when parameterized. *(parameterization — beat 1)*
13. **Loot inside danger.** Samples sit inside nests. Our installation loot (once the scan bug
    is fixed) already does this — reinforce: the best containers belong in the most defended
    positions, not the periphery. *(alarm-economy adjacent — beat 2/7)*
14. **Objective area gets the height.** Sundström puts the objective zone at the layout's high
    point for legibility. Our keep is interior-center — when parameterizing, interior vertical
    hierarchy should peak at the objective structure. *(zoning — beat 1)*
15. **Validation named checks.** HD2's pre-ship list is navigations-all-enemies, paint-across-
    planets, night lighting. Ours should be: entrances-reachable, largest-agent-navigates,
    markers-valid, terminals-unobstructed — same culture, named and automated. *(validation)*
