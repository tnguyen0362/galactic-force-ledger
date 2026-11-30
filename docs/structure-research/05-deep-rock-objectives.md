# Deep Rock Galactic — case study

Date: 2026-11-30. Author: epsilon (Devin). Subject: fully procedural objective structures embedded in fully procedural caves, and the
validation culture that keeps them completable. Feeds stamp-contract stage C (validation harness) primarily; stages A/B/D/E secondarily.
DRG is the genre's proof that procedural objective spaces can be trusted at scale: ~150,000 new caves generated per day on Steam alone,
500M+ since 2018 **[dev — Below Decks at Ghost Ship: Cave generation in Deep Rock Galactic, Steam News, Sep 2024]**.

Source-confidence key: **[dev]** = Ghost Ship Games statement; **[datamine]** = community reverse-engineering (DRG modding scene);
**[obs]** = community-documented observed behavior; **[inf]** = my inference. DRG's runtime validation internals are NOT publicly
documented in detail — where the record is thin, that is stated.

## 1. Generation architecture and objective embedding

**Terrain kernel.** Custom code inside UE4: the world is a 3D grid where each cell is a BSP tree; CSG operations make the world fully
destructible; the render mesh is re-tessellated from the BSP representation on every change. A custom navmesh system handles
arbitrary-angle surfaces and runtime terrain mutation at low CPU/network cost — which is what permits high creature counts
**[dev — DTF interview with CTO Henrik, designer Fran, lead programmer Jonas, Aug 2019]**.

**Pearls on a string.** Caves are hand-crafted room *templates* (~119 rooms × 10 biomes) stitched by narrow winding tunnels; templates can
be warped, mirrored, and overlapped during stitching, and each carries internal randomizer elements, so one template yields dozens of
variants. Lundgaard: "procedural level design — a nice mix between hand-crafted components and code… we decided to take a pragmatic
approach and not over-design" **[dev — Below Decks Sep 2024; GamingBolt interview, Nov 2017]**.

**Room template anatomy** (datamined format, consistent with the dev blog's wireframe walkthrough): rooms are built from `FloodFillLines`
— chains of semi-ellipsoid points, material carved between chained points — plus `FloodFillPillars` that add material *back* for columns,
bridges, decorations. Points carry HRange/VRange, CeilingHeight, FloorDepth, **FloorAngle** (built-in slopes), and per-surface noise
ranges. Crucially, rooms carry **Entrances**: nodes with a position, a type (`Entrance`/`Exit`/`Secondary`), and a *direction vector*.
The tunnel system connects Exits to Entrances automatically and honors the node's direction *even when that means the tunnel intersects
the room* — connectivity is prioritized over local geometry **[datamine — DRG Room Editor docs, vonacht.github.io/drg-room-editor-docs]**.

**Mission recipes are grammars, not noise.** Per-mission-type "DNA" assets contain ordered tag queries — e.g. a 225-morkite mission is
`Rooms.Linear.Small → Rooms.Linear.Medium → Rooms.Linear.Small`, first tag picks first room, and so on. Single-cavern missions (Point
Extraction) bypass tags entirely and draw from a curated valid-room list in a ProceduralLevelSetup (PLS) asset; the *starting room* of
linear missions likewise comes from a curated start-room list, not the general pool **[datamine — Room Editor docs]**. Escort missions
parameterize cavern count by mission length (5/5/7/7 caverns across the length matrix) **[obs — wiki/Escort Duty]**.

**Objective embedding is anchor-based.** Point Extraction room templates embed `PE_MiningHead` and `PE_PodDropDown` fields: *one or more
candidate positions* for the objective structure and extraction pod; the game picks one at random. Where anchors are absent the fallback
is the room origin — the system degrades to a default rather than failing **[datamine — Room Editor docs; fallback behavior inf]**.
The Salvage escape pod has its space carved "as part of cave generation," not placed into finished terrain **[dev — Update 32 patch
notes, Oct 2020]**. Structures that arrive mid-mission (drop pods, resupply pods, hacking pods, the Drillevator) *carve their own space* —
embedding is guaranteed by terrain mutation at placement time, not by finding valid pre-existing geometry **[obs]**.

**Scale/performance.** DRG shipped on Xbox One in 2018 — the architecture is Xbox One-class-native. The binding constraint is memory, not
GPU: "we are pretty wasteful with how we use memory. So it takes up many, many gigabytes. It's also a problem on the Xbox One, we've been
battling that" **[dev — wccftech Q&A, May 2020]**; terrain memory cost killed the Switch port outright **[dev — thegamer, Feb 2021]**.
Generation runs during the drop-pod descent, so generation time is budgeted by a ride cinematic and has needed per-biome optimization
("Optimized cave generation time for Hollow Bough," U33 Hotfix 2) **[dev]**. Complexity is bounded by construction: fixed template pool,
fixed per-mission object counts (3 wells, 2–3 mini-MULEs, ≤1 machine event), tag-filtered room sizes.

## 2. The validation culture (the core lesson — as precise as sources allow)

The honest summary: **GSG has never published a validation spec, because DRG's guarantee does not come primarily from post-hoc validation —
it comes from construction invariants, curated ingredients, human-in-the-loop template vetting, and aggressive graceful degradation.**
What is publicly visible:

**Connectivity is guaranteed by construction, not verified after.** Rooms declare typed entrance/exit nodes; tunnels are generated *to
connect them*; the connector honors the node's direction vector even at the cost of cutting through the room **[datamine]**. The graph
can never be disconnected because the graph is the generator's skeleton, not its output. Tunnels intersecting each other is a deliberate
feature ("creating large and unpredictable chasms") **[dev — DTF]**. Yet even construction guarantees need regression maintenance:
"Squashed a bug with a bunch of old caves not behaving correctly causing tunnel generation to fail" **[dev — U33 patch notes]**.

**Scatter placement is constraint-checked.** Generation uses "noise functions and other systems which check that everything is in its
place — for example, platforms on walls must not intersect each other" **[dev — Fran, DTF]**. This is the one explicit developer
confirmation of automated placement validation: pairwise constraint checks on procedurally scattered content.

**Templates are human-validated per traversal class.** The room designer playtests every new room repeatedly as each class: "Sometimes I
play through it and it really sucks. Then I've got to figure out what doesn't work… I can only set the framework for the space before
the generator gives its own spin on it, so there's a lot of trial and error" **[dev — Anders Heindorff Frederiksen, Below Decks]**.
Validation effort concentrates at the *ingredient* level, where it is cheap and human-scale, because output-level validation is
combinatorially impossible.

**Patch-note archaeology shows iterative constraint accumulation** — the real validation culture. Edge cases are reported from the wild,
then converted into permanent placement rules: "Tweaked the procedural generation to ensure the Drop Pod does not spawn on top of
mission-critical items" (overlap exclusion) **[dev — U32 Hotfix 7]**; "improved the spawning logic to prevent [Machine Events] from
spawning in locations that block entry to the Drop Pod" — note: *access* validation, not just overlap **[dev — U32]**; "Improved the
spawning logic of Mini M.U.L.E. so they are only placed on rock" (surface-type constraint) **[dev — U32]**; "Fixed cave generation where
items can spawn 'under' items" **[dev — U25 hotfix, Oct 2019]**; "Fixed issue where gunkseed could spawn on top of the drop pod causing
issues when they meet" **[dev — U33 Hotfix 6]** — the exclusion rules themselves need maintenance years later.

**Seed reproducibility is debug infrastructure.** "Added a Global Seed to Escape menu so we better can reproduce maps with generation
issues and find the bugs" **[dev — U32 Hotfix 7]**. Every player is a potential fuzzer; the seed in the menu is the bug-report handle.

**Graceful degradation is the load-bearing guarantee.** Extraction never soft-locks: the MULE pathfinds home over walls/ceilings and
through tiny holes using deliberately simple pathing; if blocked "the M.U.L.E. can sometimes walk through walls, though in other cases
may get stuck in a loop" — *and the drop pod doors open 10–15 seconds before the timer regardless of whether the MULE ever arrives*
**[obs — wiki/Drop Pod, M.U.L.E.]**. An "Escape Pod failsafe position" exists and is referenced when drops mis-land **[dev — S04 Patch
5]**. Players occasionally get unfollowable extraction routes; community verdict includes "it's working as intended" — GSG accepts rare
imperfect output as the cost of variation and backstops it with failsafes rather than pursuing hard guarantees **[obs — Steam forums
2021–2023]**.

**Designed invariants replace validation where it matters.** Escort's Drilldozer "will only ever run out of fuel in the middle of a room"
— fuel stops constrained to where the refuel loop is guaranteed playable **[obs — wiki/Escort Duty]**. The Ommoran Heartstone "is found
in a larger room" — the boss arena is structurally guaranteed big **[obs]**. Refinery/Point Extraction single-cavern layouts have
offshoots that "wrap around back to the main cave" — loops instead of dead ends **[obs — wiki/On-site Refining]**.

## 3. Objective structure anatomy

**Minehead (Point Extraction).** Heavy central platform dropped into a single large cavern at a template-authored anchor: four ramps,
two deposit grinders, launch button, rotating headlights, three defensive turrets (600 rounds each, non-replenishing). It *replaces* the
MULE — the structure is the deposit point, so it must sit in open ground reachable from the whole cavern; the curated single-room list
makes that a curation problem rather than a runtime validation problem **[obs — wiki/Point Extraction, Missions]**.

**Mobile Refinery + pumpjacks + pipelines — the terrain-conformance case.** The refinery lands center or edge of one big spherical
cavern; three liquid-morkite wells spawn randomized, in *harder-to-reach spots as Cave Complexity rises* — placement difficulty is a
parameter **[obs — wiki/On-site Refining]**. Players build pipelines across whatever terrain exists under explicit placement validation:
nodes must be on solid ground (but become self-supporting — they survive the ground later being mined away), ≤9m apart, ≤30° segment
angle, not blocked by terrain — and on valid placement **the segment automatically carves terrain out of its own way**. Feedback is a
blue(valid)/red(invalid) hologram *visible to all players*. Segments intersect freely, are grindable (they become movement
infrastructure), and suffer timed leaks during refining that force players back out along the lines **[obs — wiki; karl.gg U32
analysis]**. Refinery caves deliberately generate vertical terrain to make routing interesting **[obs — karl.gg]**. Lesson: validation
feedback + bounded autonomy (auto-carving) + player traversal tools turns "structure must conform to hostile terrain" from a correctness
problem into *gameplay*.

**Transmitter nodes (Industrial Sabotage) — live re-validation.** Thrown nodes attach to surfaces and form beams to the hacking pod only
within range (green sphere feedback) and with terrain line-of-sight: "connections will not be formed if obstructed by terrain." Because
terrain is destructible, a link can be severed mid-event by an explosion and must be re-established — validity is continuously
re-evaluated against mutating terrain **[obs — wiki/Industrial Sabotage]**.

**Drilldozer (Escort Duty) — the structure that manufactures its own validity.** Doretta doesn't need navigable space — it *creates* it,
carving tunnels toward the Heartstone while prioritizing open chambers; escort rooms aren't even tunnel-connected, because the dozer's
path is the only route **[obs — wiki/Escort Duty]**. Its pathing deliberately ignores hazards (lava, exploders) — a documented, accepted
simplification **[obs]**. Deep Scan's Drillevator (Season 05, 2024) repeats the pattern vertically: drills a shaft straight to a
pre-placed geode chamber "far below the main caves," and the carved shaft plus jet boots become the extraction route **[obs — wiki/Deep
Scan]**.

**Machine events and the Caretaker — defense events on procedural ground.** At most one machine event per mission, spawn chance scaled by
Mission Scale (~15–27%); they spawn "in wide-open areas" and activate only when players opt in — never forced, always preparable
**[obs — wiki/Machine Events]**. Placement is good but imperfect ("sometimes covered in snow, or stuck in a wall partially. This is rare
though" **[obs — itemlevel.net]**); community advice is to terraform the arena before starting — the game hands players the tools to
repair fairness themselves **[obs — steamsolo guide]**. Event enemies spawn position-anchored, within 15m of the event structure
**[obs — wiki]**. The Caretaker fight is staged in a structured main room with two branching sub-rooms housing the power stations, power
*lines physically drawn* from vault to stations as wayfinding, ceiling-mounted turrets exploiting verticality, and arena terrain itself
generation-tuned in patches ("Tweaked the terrain generation around the caretaker to improve variety," S04) **[obs — wiki/Industrial
Sabotage; dev — S04 notes]**. Salvage's uplink/fuel-cell holdout adapts to arbitrary terrain by making the defense zone a *radius around
the equipment* rather than authored geometry — progress scales with players inside, decays when empty, mission fails at zero
**[obs — wiki/Salvage Operation]**.

**Failure handling in the aggregate.** Across half a billion caves, documented breakage clusters around: placement overlaps (fixed by
constraint accumulation), tunnel-generation failures in legacy rooms (fixed per-template), MULE pathing edge cases (never fully fixed —
backstopped instead), and player-sealed holes mis-registered as rooms, which caused drops to mis-land and even triggered the pod failsafe
(fixed) **[obs — patch-note synthesis, inf]**. Broken missions are real but rare, and recovery behavior — failsafe positions, timed door
opens, wall-clipping MULE — is treated as a first-class system rather than an embarrassment.

## 4. Translations into our stamp system

Numbered proposals, each tagged with the gap/stage it feeds. Insertion points per 00-receptor-map.md.

1. **[validation / stage C] Guarantee connectivity by construction, then verify — never verify instead.** DRG's room graph can't
   disconnect because connections are the generator's skeleton. Our builders already place gates as layout grammar; stage C should treat
   entrance reachability as *verification of an invariant* (probe-walk outside-gate → court), where failure means a builder bug, not bad
   luck. Verifying invariants is cheap; inferring connectivity from scratch is not. **[datamine-anchored]**

2. **[validation / stage C] Publish a repair-vs-reject ladder per check, ordered: re-seat → alternate → drop → reject.** DRG degrades
   rather than fails (anchor fallback to room origin; pod doors open regardless). For us: (a) re-seat the piece within a small nudge
   radius; (b) swap to the next candidate position (see #6); (c) drop the piece — a missing nest never blocks a mission; (d) reject and
   re-roll the whole stamp only for entrance or interaction-point failure. Site-level rejection must be rare enough to never stall
   mission generation, and logged as a defect every time. **[inf from DRG degradation patterns]**

3. **[validation / stage C] Seed-surfacing as debug infrastructure.** Copy U32's Global Seed in spirit: write generation seed + site id +
   failure type to attributes/output on every validation failure, and expose the seed in the debug UI. Every playtester becomes a fuzzer
   with a reproduction handle. Cost: trivial. **[dev-anchored]**

4. **[validation + parameterization / stages C/E] Human-and-harness ingredient vetting.** DRG validates templates, not outputs. Our
   ingredients are builder × parameter-matrix × terrain-profile. The offline transliteration harness should sweep that matrix and run the
   full validation battery per combination, so shipping a parameter set means it passed hundreds of generated instances — the automated
   analog of Anders playing every room as every class. Live validation remains the safety net, not the primary gate. **[dev-anchored]**

5. **[validation / stage C] Validate obstruction-of-use, not just overlap.** The strongest DRG precedent: machine events were fixed to
   not spawn where they *block entry* to the drop pod — the check is about access, not intersection. Our spawn-in-collision and clearance
   checks should include corridor-wedge tests at gates and interaction points (can the largest agent physically arrive and fit), not
   merely bounding-box non-intersection. **[dev-anchored]**

6. **[validation + vocabulary / stages C/D] Emit multiple candidate anchors per role; pick the first that passes.** The `PE_MiningHead`
   pattern: rooms carry several candidate positions, game picks one. Builders should emit ranked candidates for terminals, nests, towers;
   the validator walks the list. This turns repair from nudge-and-hope into authored alternation — the builder knows which alternates
   preserve the defense plan. **[datamine-anchored]**

7. **[terrain-conformance] Self-supporting placement semantics.** DRG pipeline nodes are valid if grounded at placement time *and remain
   valid if the ground later changes*. Our no-mutation contract means pieces raycast-settle; stage C should validate settle *quality*:
   contact fraction, max tilt vs. design tolerance, no floating corners beyond a threshold — failing pieces re-seat or drop per #2.
   Never require flat terrain; require conformance within tolerance. **[obs-anchored]**

8. **[terrain-conformance + validation / stage C viz] Hologram-grade validation feedback.** DRG's blue/red placement holograms make
   validity *visible in-world*. Our `GF_SiteDebug` visualization should use the same language: green/red wedges for entrance corridors,
   rings for clearance spheres, marked failure positions — validation output readable in-world in five seconds, per the contract's viz
   list. **[obs-anchored]**

9. **[orientation / stage A] Direction-carrying anchors as the primitive.** DRG entrance nodes carry direction vectors and the connector
   honors them — orientation is data, not hope. Stage A's yaw-pass is confirmed correct in principle; extend it so gates/nests carry
   facing data that validation (corridor wedges) and garrison manning (defender facing) consume from one source. **[datamine-anchored]**

10. **[garrison-manning / stage B] Anchor defense events and garrisons to positions, not tables.** Machine-event enemies spawn within
    15m of the event structure; Caretaker appendages ring the vault; sniper turrets take the ceiling. Translation: spawn markers at
    fortifications (already stage B) plus reinforcement/event spawning referenced to the *site* position — the precursor to
    per-installation alarms. Defense-of-place is what makes holdouts fair on arbitrary terrain: the fight shapes around the structure,
    not vice versa. **[obs-anchored]**

11. **[vocabulary / stage D] Radius-adaptive defense design for holdout content.** Salvage's uplink defense works on any terrain because
    the zone is a radius around the object with occupancy-scaled progress. Any future defend-the-installation event should copy this:
    radius zones + progress scaling, never authored-arena assumptions. **[obs-anchored]**

12. **[vocabulary / stage D] Draw the coupling physically.** The power lines from Data Vault to power stations are wayfinding *and*
    dependency exposition in one object. When physical coupling ships (shield generator → stronghold), it should be a visible
    cable/conduit/emitter-arc vocabulary piece conforming to terrain between sites — serving north-star beat 2 (the plan).
    **[obs-anchored]**

13. **[parameterization / stage E] Make placement difficulty a first-class parameter.** DRG scales well-obscurity by Cave Complexity,
    machine-event frequency by Mission Scale, cavern count by Length. Stage E should likewise tie cover budget, entrance count, and
    garrison density to difficulty/circumstance — and the offline harness (#4) must validate the *corners* of that parameter space, since
    that is where breakage will live. **[obs-anchored]**

14. **[validation / stage C] Reserve hard curation for the highest-criticality stamps.** DRG uses free tag-based assembly for linear
    missions but curated room lists for single-cavern missions and start rooms — curation effort proportional to criticality. Extraction
    pads and stronghold cores should draw from offline-verified parameter sets; free parameterization is for low-criticality dressing.
    Extraction-not-choke-trapped becomes a curation guarantee backed by the validation net, not a runtime hope. **[datamine-anchored]**

15. **[validation / stage C + performance] Budget checks are validation too.** DRG's memory blowout ("many, many gigabytes" on Xbox One)
    is the cautionary tale: procedural freedom without numeric budgets lands on the weakest platform. The harness should count parts per
    stamp against an Xbox-class budget and fail oversize builds at generation time — a free numeric check protecting the performance
    pillar. DRG also caps objective object counts per mission; we should cap pieces per stamp. **[dev-anchored]**

**Open uncertainty to carry forward:** whether DRG runs any global post-generation reachability simulation is simply not public **[inf:
unlikely to be load-bearing, given the by-construction graph and the accepted imperfection rate]**. The meta-lesson: a shipping game at
150k generations/day validates *less* than our stamp contract proposes — because it invests more in construction invariants, curation,
and failsafes. Our contract should adopt the same ordering: construction first, curation second, verification third, failsafes always.
