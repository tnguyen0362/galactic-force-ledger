# 12 — Installation stamp catalog, gap analysis, and tactical-stamp design

Date: 2026-11-30. Author: epsilon (Devin). Status: catalog + proposal; no implementation yet.
Companion docs: 05-rework-plan.md §5 (the stamp contract), 10-tactical-placement-design.md (the
tactical profiles this design consumes).

---

## 0. Executive summary

The previous working hypothesis — "a complete installation construction system exists but was
never wired in" — is **wrong**. The truth is more interesting and more useful:

1. **The six installation builders are live production code.** Every operation activation
   physically builds every objective site plus the extraction pad. The wiring has existed since
   the original OperationService commit (`94ab354`); the earlier miss was an extraction-script
   artifact (the `require` is lazily inside `activate`, not at the top of file).
2. **Every kit piece the builders reference exists in the live asset library** (verified in the
   Missions Studio edit session 2026-11-30), so sites render in authored masonry, not blockout.
3. **The system is wired end-to-end but tactically blind.** Sites are built with `siteYaw = 0`
   always — the orientation parameter exists in the API and is never passed. Entrances face the
   same compass directions on every mission regardless of terrain, approach lanes, or overwatch.
4. **The asset vocabulary is ~3× richer than the grammar uses.** 21 Ascendancy kit pieces exist;
   the builders use 7. Gate, WallCorner, Stairs, TurretHead, Bulwark, Spire, Beacon, Monolith,
   Rubble, and a dedicated Relay structure are all present and unused.
5. **Garrisons ignore the fortifications.** Defenders spawn on a naive ring around the site
   center — they do not man the sandbag nests, watchtowers, or gates the builder just constructed.
   The defensive geometry is scenery, not a defense plan.
6. **One genuine integration bug found**: installation loot conversion never fires for operation
   sites (shallow workspace scan vs. the `OperationSites` folder). Details in §5.
7. **The stamp contract metadata is half-present but inert**: sites carry `FootprintRadius`,
   `SitePartCount`, `GFMissionSite`, `SiteType` attributes — and nothing consumes them.

The stamp work is therefore not greenfield construction and not mere wiring. It is:
**parameterize + orient + man + validate** — turning a working construction library into a
tactical-stamp system driven by the terrain profiles that stages 1–2 already compute.

---

## 1. The construction library (MissionSites.luau, 847 lines)

### 1.1 Foundations — what every builder stands on

| Helper | What it does | Why it matters |
|---|---|---|
| `ground(x,z)` | TerrainService sampler → terrain raycast → world raycast → fallback | Every piece settles onto real terrain individually; structures step with slopes instead of floating as rigid layouts |
| `localXZ` / `rotateXZ` / yaw helpers | Local-frame placement rotated by `siteYaw` | The entire library is already parameterized on orientation — the input is simply never used |
| `partOnGround` | Places part underside EMBED=0.42 studs into terrain | Slope tolerance without terrain mutation |
| `supportUnder` | Vertical support column from terrain up to a requested Y | How the extraction pad stays flat on slopes without flattening voxels |
| `kit(ids, …)` / `kitMeasure` | ArtService authored-piece placement, height-driven uniform scaling | **Fallback contract: every authored piece has a blockout backup.** If the asset is missing the site still builds, uglier but functionally identical |
| `addWallRing` | Fixed-arc perimeter wall with true entrance omissions; authored pieces chain edge-to-edge measured per-arc, wraparound runs merged | The most sophisticated piece of the library — real masonry chaining, not segment spam |
| `addSandbagNest` | Three-piece shallow arc, flanks turned back 28° | Real infantry cover facing *away* from the installation — defenders' positions |
| `addTerminal` | Pedestal + nonblocking neon screen, carries `GFInteract`/`InteractPrompt` attributes | The interaction contract anchor |
| `finishSite` | Tags model `GFMissionSite`+`SiteType`+`SitePosition`, counts parts into `SitePartCount` | Contract metadata — presently inert (no consumers) |

Design contract stated in the file header: representative blockout construction, final art
deferred per owner directive, no terrain mutation, pieces step with slopes.

### 1.2 The six installation builders

#### stronghold — the flagship (footprint radius 85)

- **Perimeter**: wall ring r=66, height 5.4, 48 segments, **three gates** at local angles
  90°/225°/315° (widths 14/11/11). Gate posts flank each entrance at exact clear widths
  (comfortably above the 8-stud agent minimum — width math is deliberate).
- **Defense**: seven outward-facing sandbag nests inside the wall at r=50, angles chosen to
  keep the three approach lanes clear; four watchtowers at r=74 (0°/135°/180°/270°) rotated off
  gate center-lines so they flank rather than plug approaches.
- **Keep**: three-tier central structure (26×8×18 base → 18×6×13 → 11×5×8) offset toward the
  rear, corner buttresses, battlements, door detailing, comm mast rising to ~35 studs with a
  lit cyan tip — the landmark silhouette.
- **Interaction**: capture dais + `CaptureConsole` terminal ("Secure the stronghold") in the
  open court south of the keep — the court is deliberately left readable.
- **Clutter**: four crate stacks arranged away from firing lanes.
- Authored pieces used: Wall (ring), Pier (gate posts), Tower (watchtowers), Barricade (nests),
  Crate (stacks).

#### shield_generator (footprint 30)

- Emitter pad → base → tower (authored Pier) → **destructible cyan core** (`GFStructure`,
  integrity 400) framed by four corner rails, crown cap.
- Three radial power conduits with junction boxes — visual "this is infrastructure" read.
- Light defense: three single sandbags + four low perimeter barriers; maintenance crates.
- Destruction target for SABOTAGE/AEGIS families; interaction-free (shoot the core).

#### comms_relay (footprint 35)

- Mast: pad → base → lower/upper mast → crossarms → cylinder dish canted 14°, lit cyan beacon
  at ~20 studs.
- `CommsRelay` terminal ("Disable relay").
- Low perimeter wall ring r=24 h=2.3 with two wide access omissions — explicitly "a small
  outpost enclosure, not a fortress"; one sandbag nest; three crate stacks.
- The workhorse site — used by SABOTAGE_RELAY, RECOVERY_ARCHIVE, DEFEND_BEACON, DEFENSE_UPLINK,
  ELIM_TALON.

#### supply_cache (footprint 20)

- Pad + ten crates in varied stacks + `SupplyCache` terminal ("Secure supplies") + two sandbag
  lips on the natural approaches + camo canopy on four posts with amber lamp.
- Reads as a field logistics dump — deliberately minimal defense.

#### extraction_pad (footprint 30)

- 56-stud-diameter cylinder pad held intentionally flat by eight dynamic perimeter supports
  (the no-terrain-mutation contract), ten cyan pad lights, flush amber H marking.
- No defenses, no walls — the crescendo arena is meant to be open. (The extraction console
  itself is added by OperationService, not the builder.)

#### artillery (footprint 30)

- Low berm ring r=22 h=2.2 with one rear access opening.
- **Destructible gun breech** (`GFStructure`, integrity 500) on a TurretBase, 11-stud barrel
  elevated 8°, muzzle, recoil rails, gun shields.
- Munitions crates staged behind the gun outside the recoil path; one nest + two flank bags.

### 1.3 The objective-depth props (exported individually)

ObjectiveService composes these into its own compounds rather than instantiating whole sites:

- **buildCapturePylon** — armored base, mast, cyan holo-lamp, whip antenna. The visible anchor
  of one capture point in multi-point seize; no interaction (capture is presence-based).
- **buildSalvageSled** — hover flatbed with neon underglow, side rails, amber beacon post.
  Returns the bed part so crates can be seated without height guessing.
- **buildIntelPost** — kneeling-height console, canted amber screen, field-expedient power cell.
  Deliberately small: finding it is part of the sweep.

### 1.4 The builders table and build()

`MissionSites.build(siteType, position, opts)` — opts carries `parent` and **`yaw`**.
Unknown types error loudly (good). `destroy` is a trivial wrapper.

---

## 2. The wiring map — family definition to physical completion

```
OperationFamilies.<FAMILY>(seed, frame)
    nodes carry: id, mechanic, siteType, position, requires, state
        │
        ▼
StationService:1539  deploy fan-out
        │ OperationService.activate(def)
        ▼
validate graph → debounce → wipe+recreate Workspace.OperationSites folder
        │
        ├─ for each node: MissionSites.build(node.siteType, node.position, {parent=folder})
        │     ⚠ yaw never passed → siteYaw = 0 always
        ├─ MissionSites.build("extraction_pad", def.extractionRegion, …)
        ├─ ExtractionConsole part added separately (GFInteract="ExtractCall")
        ├─ destroy-mechanic wiring: GFStructure parts → GFDestroyed listener → completeObjective
        ├─ garrisons: naive ring spawn r=14–32 around node.position, comp by siteType+difficulty+circumstance
        └─ route patrol zones along deploy→primary corridor
        │
        ▼  interaction at runtime
InteractRequest remote → OP_TARGETS whitelist (CaptureConsole/CommsRelay/SupplyCache/ExtractCall)
        → range-validated (<14 studs) → hold-to-complete (capture 4s, others 2.5s,
          re-checked every 0.15s, released on leaving/downing)
        → completeObjective → dependency graph unlocks → extraction vote → dropship
```

Mechanic-to-physical mapping:

| mechanic | physical anchor | completion |
|---|---|---|
| destroy | `GFStructure` part (emitter core / gun breech) | part destroyed via shared combat pipeline |
| capture | CaptureConsole terminal | 4s hold |
| disable / activate / restore / recover | CommsRelay / SupplyCache terminals | 2.5s hold |
| defend | terminal start + timer | survive timer |
| eliminate | tagged spawn roster at site | all tagged dead |
| extraction | ExtractionConsole | squad vote → dropship |

Family inventory (all 15 families, all nodes carry valid siteTypes — no error paths):

| family | sites used |
|---|---|
| SABOTAGE_RELAY | shield_generator + comms_relay |
| SABOTAGE_ARSENAL | artillery ×2 + stronghold |
| SABOTAGE_AEGIS | shield_generator → stronghold |
| RECOVER_TECH | supply_cache |
| RECOVERY_ARCHIVE | comms_relay ×2 (disable then recover — same physical site, two phases) |
| RECOVERY_CONVOY | supply_cache ×2 |
| DEFEND_BEACON | comms_relay (activate then defend) |
| DEFENSE_POWER | shield_generator (restore then defend) |
| DEFENSE_UPLINK | comms_relay (activate then defend) |
| ELIM_COMMANDER | stronghold |
| ELIM_WALKER | artillery |
| ELIM_TALON | comms_relay + supply_cache + shield_generator (three simultaneous) |
| CONQUEST_FOUNDRY | stronghold + comms_relay (capture mechanic) |
| CONQUEST_THRONEFALL | shield_generator → stronghold capture → stronghold eliminate (three-phase) |
| (reference) CONQUEST_DOMINION | separate skeleton — does not use frame() |

---

## 3. Live asset inventory (verified in Missions Studio edit session, 2026-11-30)

ServerStorage.GF.Art — Ascendancy kit line:

| piece | used by builders? | notes |
|---|---|---|
| Kit_Ascendancy_Wall | ✅ wall rings | measured chaining path active |
| Kit_Ascendancy_Barricade | ✅ sandbag nests | |
| Kit_Ascendancy_Crate | ✅ crate stacks | + Kit_Human_Crate fallback |
| Kit_Ascendancy_Pier | ✅ gate posts, emitter tower, pylon mast | |
| Kit_Ascendancy_Tower | ✅ watchtowers | |
| Kit_Ascendancy_TurretBase | ✅ artillery gun base | |
| **Kit_Ascendancy_Gate** | ❌ | actual gate structure — builders currently fake gates with pier posts |
| **Kit_Ascendancy_WallCorner** | ❌ | corner pieces — ring currently chains straight pieces around arcs |
| **Kit_Ascendancy_Stairs** | ❌ | **verticality access** — towers/keep currently unclimbable, no interiors |
| **Kit_Ascendancy_TurretHead** | ❌ | pairs with TurretBase — artillery gun is blockout above the base |
| **Kit_Ascendancy_Bulwark** | ❌ | heavy defense piece |
| **Kit_Ascendancy_Spire** | ❌ | landmark piece |
| **Kit_Ascendancy_Beacon** | ❌ | natural fit for DEFEND_BEACON objectives |
| **Kit_Ascendancy_Monolith** | ❌ | landmark |
| **Kit_Ascendancy_Rubble** | ❌ | destruction aftermath dressing — destroyed sites currently just stop |
| **Kit_Ascendancy_Relay** | ❌ | dedicated relay structure — comms_relay mast is pure blockout |
| AscendancyOutpostWall / Relay / Watchtower / Barricade | legacy names | kept as fallbacks in kit() preference lists |

Plus: the entire Kit_Human_* line (Bunker, Barrier, Watchtower, Wall, Crate, Catwalk, TurretGun,
Generator, PowerCore, CommMast, Dish, Platform, Hedgehog, BlastDoorLeaf, DoorFrame…), the
Kit_Terrain_* line (CliffB, RockMid), and claude's Kit_POI_* set (SupplyCache, LootCase,
RepairConsole, RadarTower, AlarmBeacon — approved + installed 2026-11-28).

**The vocabulary/grammar gap in one number: 7 of ~21 Ascendancy pieces are used.**

---

## 4. Gap analysis vs the stamp contract (05-rework-plan.md §5)

Contract item-by-item — what exists today vs. what the contract requires:

| contract field | status today | gap |
|---|---|---|
| kind | ✅ `SiteType` attribute | — |
| footprintRadius | ✅ attribute present | **inert — nothing consumes it** (spacing, placement validation) |
| footprintShape | ❌ | everything is implicitly circular |
| maxSlopeCenter / maxSlopeFootprint | ❌ | placement picks flat-ish pads but sites never verify; pieces individually settle so large slopes produce stepped-but-incoherent layouts |
| validRotations | ❌ | worse than unconstrained: rotation is *fixed at zero* — the yaw parameter exists and is never passed |
| entrances (direction/width/required) | 🟡 half | entrances exist as data inside builders (angle+width) but are hardcoded per-builder, never validated, never oriented, never reported as metadata |
| interiorClearance / exteriorClearance | ❌ | no clearance validation; stronghold interior is clear by construction luck, not verification |
| navClearanceRadius | 🟡 implicit | gate widths deliberately exceed 8-stud agent minimum (commented) — but never tested with actual pathfinding |
| interactionClearanceRadius | 🟡 implicit | terminals sit in open spots by layout convention; no validation anything can reach them |
| coverBudget | 🟡 implicit | nests/barriers exist per-builder in fixed counts — never scaled to exposure, never validated |
| landmarkHeight | 🟡 implicit | mast/beacon/tower heights exist visually, not as metadata |
| requiresLineOfSightBreak | ❌ | stage-2 tactical placement now *prefers* such sites — but the stamp itself neither requires nor verifies it |
| requiresHighGroundNearby | ❌ | same — placement preference exists, stamp contract doesn't |
| **spawnMarkers** | ❌ **absent entirely** | garrisons spawn on a naive ring around site center; defensive positions (nests/towers/gates) are unmanned scenery |
| patrolRoutes | 🟡 external | route zones along deploy→primary corridor exist in OperationService but are disconnected from site geometry |
| performanceTier | ❌ | SitePartCount is counted but never budgeted or tiered |

Validation checks — **none of the ten exist**: no entrance reachability, no interaction
unobstructed check, no spawn validity, no largest-agent navigation test, no spawn-in-collision
check, no dead-end detection, no cover sufficiency, no extraction-choke analysis, no exposure
validation, no edge-clearance spacing. Debug visualization: **none** — no footprint outlines,
entrance corridors, route graphs, or validation failure display.

## 5. Additional gaps found outside the contract

1. **The orientation hole (the big one).** `activate` calls `build(siteType, position, {parent})`
   — yaw omitted, `siteYaw = 0` every time. Every stronghold on every mission on every
   foundation faces the same compass directions. The entire library is rotation-parameterized
   and the parameter is never used. Terrain-aware orientation is a *one-argument* change at the
   call site plus a yaw-choice heuristic — the cheapest large tactical win in the system.
2. **Garrisons don't man the defense.** Ring spawn r=14–32 (stronghold walls are at r=66 —
   defenders spawn inside the court, not at the wall). Nests at r=50, towers at r=74, gates —
   none garrisoned. The builders construct a defense plan and the spawner ignores it.
   Elimination targets spawn on an even smaller ring (r=12).
3. **Installation loot conversion never fires (bug).** LootService.scanSites iterates
   `workspace:GetChildren()` for `MissionSite_*` models — but OperationService parents all sites
   inside the `Workspace.OperationSites` folder, so they are grandchildren and never matched.
   `GF_InstallationLoot` is never set in production; the §16 installation-loot economy is dead
   code in practice. Fix is mechanical (scan the folder / recurse).
4. **No destruction aftermath.** GFStructure destruction completes the objective but the site
   visually persists unchanged (Kit_Ascendancy_Rubble exists exactly for this).
5. **No verticality.** Stairs exist in the kit but towers/keep have no interior access — the
   stronghold is a shell you fight around, not a structure you fight in. (Deliberate for
   blockout phase, but worth naming as a boundary.)
6. **Extraction pad is orientation-blind too** — and unlike other sites it *wants* maximum
   exposure, which stage-2 placement now seeks; the pad's flat support system already handles
   slopes, so this mostly matters for consistency.
7. **Two-phase sites share one physical build** (e.g. RECOVERY_ARCHIVE disable→recover at the
   same comms_relay). That's correct and good — but the terminal prompt never changes phase
   ("Disable relay" even during the recover phase). Minor polish gap.

## 6. Design proposal — tactical-profile-driven installation stamps

Ordering principle: each stage is independently shippable, reversible, and verifiable with the
probe infrastructure already built. No stage requires later stages.

### Stage A — orientation (small, immediate)

- Pass `yaw` at the activation call site, chosen per site from the tactical profile + geometry:
  - **stronghold**: orient the main gate (widest entrance) toward the most open approach lane
    (max lanes/exposure direction) — the attacker gets a "front door" the terrain actually
    supports, and the nests' outward facings rotate with real threat directions.
  - **comms_relay / shield_generator / artillery**: orient entrances away from the dominant
    overwatch direction where possible, so the assault isn't shooting fish in a bowl — or
    deliberately toward it on DEFENSE-family sites where *we* hold the position.
  - **extraction_pad**: yaw irrelevant visually, skip.
- Data needed: dominant approach direction per site. TerrainAnalysis already computes lanes
  per-direction — extend the tactical profile to retain the *best lane azimuth* and the
  *dominant overwatch azimuth* (currently only counts are kept). Small additive change.
- Verification: same offline transliteration harness + attribute probe on a live mission.

### Stage B — manned fortifications (the gameplay heart)

- Builders emit **spawn markers** as first-class output: each sandbag nest, watchtower, gate
  post, and keep position produces a marker {position, facingYaw, role} — the defense plan
  made explicit. Store as attributes/child parts on the site model (invisible, non-colliding).
- Garrison spawning reads markers instead of the ring: riflemen at nests facing outward,
  marksman in a tower, officer at the keep. Overflow (entrenched/fortified circumstance
  reinforcements) falls back to ring logic inside the walls.
- Elimination targets spawn at the keep/command position, not r=12 ring.
- This is the change that makes installations *fight like positions*. The defenders currently
  behave as if the walls don't exist; after this they use them.
- Marker emission is per-builder authored data (the builders know where their own defenses
  are — no inference needed).

### Stage C — contract validation + debug visualization

- Post-build validation pass per site, results to attributes + warnings:
  entrance reachability (raycast/probe walk from outside each gate to the court),
  interaction clearance, spawn-marker validity (grounded, not in collision),
  largest-agent nav check at gates (8-stud width is already designed-in — verify).
- Debug viz behind a workspace attribute flag (`GF_SiteDebug`): footprint rings, entrance
  corridor wedges, spawn markers, validation failures — per the contract's viz list.
- This is the harness that makes stages D–F safe.

### Stage D — vocabulary expansion

- Gate: real `Kit_Ascendancy_Gate` pieces at stronghold main entrances.
- WallCorner where ring arcs turn sharply; TurretHead on the artillery base.
- Bulwark pieces as stronghold gate flanks on fortified/entrenched circumstances.
- Beacon for DEFEND_BEACON comms sites; Spire/Monolith as rare landmark variants.
- Rubble: destruction aftermath swap — destroyed GFStructure pieces spawn rubble dressing.
- Human-line pieces (Barrier, Hedgehog) for variety in light-defense sites.
- Each addition keeps the blockout fallback contract — missing asset degrades gracefully.

### Stage E — parameterized generation (the "infinite structures" answer)

- Promote hardcoded layout constants to per-build parameters: ring radius, height, segment
  count, entrance count/widths/angles, nest count/positions, tower count, keep tier count.
- Parameter choice driven by: tactical profile (exposure-scaled cover budget — exposed sites
  get more nests/barriers; lane count scales entrance count), family, difficulty, circumstance
  (fortified = +1 wall height tier, entrenched = extra nests), and seed.
- The grammar stays fixed; the arrangements multiply. Variety that is gameplay-real because it
  responds to terrain.

### Stage F — loot wiring repair (independent bugfix, can land any time)

- scanSites recurses or scans OperationSites; verify `GF_InstallationLoot` attribute live.

### Explicit non-goals for now

- Interiors / climbable towers (needs stairs + navmesh validation — a later frontier)
- Multi-tile compounds / connecting walls between sites (the "outpost network" idea)
- Terrain mutation (flattening, berms cut into voxels) — the no-mutation contract holds
- CONQUEST_DOMINION skeleton unification (separate parked cleanup, but stamps benefit it too)

### Sequencing recommendation

**A+B together first** — they are small, share the same verification path, and together they
transform how every mission fights without adding a single new asset. Then C (the harness),
then D/F in either order, then E as the long-term generative payoff.
