# 08 — Case study: Helldivers 2 vs ARC Raiders on structures, kits, the AAA bar, and budget balancing

Date: 2026-12-01. Scope: structure-kit production models, what "AAA quality" decomposes into
when you have to measure it, and how both teams balance visual density against frame time.
Companion to `01-hd2-outposts.md` (which covers HD2 outpost taxonomy in depth — not repeated
here) and `07-synthesis.md` (the decision layer for our stamp system).

Every factual claim is tagged **[V]** verified against a primary/secondary source listed at the
bottom, or **[I]** inference from those sources. Numbers are quoted only where a source states
them.

---

## TL;DR — five laws both games obey

1. **Neither game ships "a bunker asset."** Both ship *vocabulary + rules*, and the structure is
   assembled. HD2: authored `Stamp`s blended into procedural terrain, packed on a Voronoi grid
   **[V]**. ARC Raiders: grey boxes → in-game buildings via marked-up sockets and a press of a
   button **[V]**. The kit is a *grammar*, not a library.
2. **Art direction beat rendering features, measurably.** ARC Raiders shipped on a custom NVIDIA
   UE5 branch with **Lumen, Nanite and virtual shadow maps all disabled** **[V]**, and still won
   Best Multiplayer at TGA 2025 and sold 14M **[V]**. The fidelity came from photogrammetry,
   material discipline and composition — not from the expensive renderer.
3. **Small teams win by tooling, not hours.** HD2's entire biome material set: **one** materials
   artist, later **two** artists for 100+ assets **[V]**. ARC Raiders: **~20 people** for all 3D
   content (15 world, 4 character) at launch **[V]**. Both invested in generators instead of
   headcount.
4. **The quality bar is a *floor on generic assets*, not a ceiling on hero assets.** Embark's own
   photogrammetry doctrine: capture the mundane rocks/trees first at maximum quality, because
   those repeat everywhere and "define the base quality of your game world"; hero assets are the
   second pass **[V]**.
5. **Performance is balanced at the *scene* level, not the asset level.** HD2 tuned "map sizes,
   object counts, and player line of sight" to keep dense cities shipping **[V]**. No amount of
   per-asset LOD discipline saves a scene with the wrong sightlines.

---

## Part A — Two production models

### A1. HD2: authored stamps inside procedural terrain

The shipped pipeline is a **hybrid**, and the split is the important part **[V]**:

| Layer | Authored or generated | Owner |
|---|---|---|
| Planet surface, biomes, dunes, craters | Generated (procedural + generators) | Worlds team |
| Encounter spaces ("levels") | **Hand-authored**, confined to a max diameter, blended in | Level design |
| Outposts/fortresses/strongholds | **Hand-designed**, recombined from modular kits | Level design |
| Cities/factories (post-launch) | Generated from **zoning rules** + stamp packing | Level design + programmers |

Designer accounts of the same system, three levels deep:

- A "level" is a **confined authored area** blended into worldgen each drop, constrained by a
  maximum diameter; layout *shape* is varied deliberately so repeating circles don't read **[V]**.
- Mega Cities work by **zoning rules that decide layout, then fill zones with Stamps** — pre-made
  bits of level of varying size — **packed as 2D shapes on a Voronoi grid**. The designer's job
  included "defining the ideal Stamp sizes to maximize the packing" and deriving every other
  dimension from that **[V]**.
- Modular kits were built specifically to enable **verticality** and to be **kitbash-friendly**
  for "even wilder applications," explicitly carrying lessons from Bethesda's kits **[V]**.
- The toolchain is text-file-driven with **no visual editor**, so the design lives in the
  designer's head **[V]**. This is a real cost of the HD2 model and worth naming.

**The transferable structure:** `zone rule → stamp size → grid packing → assembly`. Density comes
from *packing efficiency*, not from adding bespoke geometry.

### A2. ARC Raiders: grey box in, building out

Embark inverted the problem. The kit is generated *from* a blockout **[V]**:

- A **concrete-wall tool** takes a box; the artist **paints/marks regions for damage, cables and
  vegetation**, and the tool builds the finished wall.
- A **building tool** converts grey boxes into game models through a series of steps that **add
  objects from data sockets at the press of a button** instead of manual detailing.
- Consequence: an **extraction point takes a few hours**; a **landscape scene can be assembled in
  ~20 minutes**.
- Landscape source: an internal **"custom Google Earth"** library of real-world terrain data, plus
  **RealityScan → auto-generated low-poly nature assets**; the last scan trip was **~120,000
  photos**.
- Concept art is made **in 3D from the start**, not as 2D then modelled.

**The transferable structure:** the artist authors *intent* (where damage goes, where cables run,
where vegetation clings) and the kit resolves detail. Detail is a **function of a markup**, so it
stays consistent across 20 people and cannot be forgotten.

### A3. What each model costs

| | HD2 stamp model | ARC Raiders socket model |
|---|---|---|
| Strength | Enormous variety from small authored set; predictable perf per stamp | Detail consistency at scale; fast iteration; small team |
| Weakness | Authoring space is designer-bound; no visual editor | Needs serious tool investment *before* any content exists |
| Failure mode | Stamps read as repeated set-pieces | Tool output reads as uniform / "stamped" if variation is weak |
| Our analogue | `Kit_BK` assembly + battlefield generator | A markup→detail pass we do not have yet |

**Verdict for us:** our existing `Kit_BK` model is the HD2 side and is the right first move. The
missing half is the ARC Raiders side — a *detail resolver* so that "damage here, cable there,
grime in this crevice" is a rule, not a per-piece manual decision. That is the single highest-
leverage tool we could build after the atlas is stable.

---

## Part B — Structure-kit anatomy

Distilled from both teams' accounts plus our own `STRUCTURES.md` conventions.

### B1. The grid is the contract

- Our kit: **14.28 × 1.4 × 10 studs** = a 4 m grid, bottom-centre pivot, fractions for partials
  (7.14 half-width, 5 half-height) — this is already the right discipline.
- HD2 derives **every other dimension from the ideal stamp size** once packing is optimized **[V]**.
  Same principle at a larger scale: pick the module, derive everything.
- ARC Raiders keeps **minimum metrics** for navigable space (corridor width, ceiling height) and
  treats going below them as "very uncomfortable for the players" **[V]**. Big enemies must fit:
  a Bastion must be able to walk the main tunnel, so main/side corridor widths are graded by
  traffic **[V]**.

**Rule:** every kit piece must declare its *footprint class* (grid units) and its *clearance
class* (how much navigable space it needs). Assembly code should reject a placement that violates
clearance, exactly as ours rejects off-grid placement.

### B2. Variant discipline

- Our existing rule — breached/cracked/scorched variants **keep the base piece's footprint so they
  swap without gaps** — is exactly how both games keep damage authorable **[I]**.
- ARC Raiders' wall tool does this explicitly: the artist marks the **"yellow part where there won't
  be any damage"**, i.e. damage is a masked region of a canonical piece **[V]**.
- HD2's stamps come pre-dressed with **decals, VFX, lights, random groups and enemy spawn markers**
  authored inside the stamp, and are validated for **navigation for all enemies, terrain paint
  across planets, and nighttime lighting** before enabling **[V]**.

**Rule:** a variant is the same mesh + a different damage mask/decal set, never a different
silhouette. Validation gates (nav, cross-biome readability, night lighting) belong to the *stamp*,
not to the individual piece.

### B3. Socket grammar

ARC Raiders' data sockets are the clearest published example of what our assemblies should be
**[V]**. A piece should expose typed sockets, and the assembler should only ever place through
them:

| Socket type | Accepts | Rejects |
|---|---|---|
| `wall_run` | walls, windows, doors, breaches | anything with a footprint ≠ grid |
| `corner` | outer/inner corner posts | straight runs |
| `roof` | slabs, gables, vents, masts | wall pieces |
| `ground_prop` | crates, tanks, barricades, debris | structural pieces |
| `detail` | cables, pipes, decals, grime cards, vegetation | anything load-bearing |
| `spawn` | enemy markers w/ facing + role | props |

`07-synthesis.md` already concluded spawn markers need **facing** and **role**, and that enemies
must anchor to structures rather than tables. Sockets are the mechanism that makes that checkable
instead of aspirational.

### B4. Trim sheets and shared materials

- HD2's material system: **high-frequency detail separated from low-frequency base colour**, with a
  **custom colour-balancing algorithm** and written **guidelines** so one artist can keep many
  biomes coherent; the foundation alone took **>4 weeks** **[V]**.
- Rock sets use **three tilers distributed by an RGB mask** — a small mask texture selecting
  between three tiling sets, which is far cheaper than unique materials per rock **[V]**.
- ARC Raiders: "many materials have been refined in stages and **used across the entire game**";
  building interiors are built from **window and other inset modules** rather than unique walls
  **[V]**.
- Both pipelines bake **colour grading into materials in real time** so albedo variations are
  derived, not repainted **[V]**.

**Rule:** one atlas + one trim per faction (already our plan). Detail variation comes from
**masks and tilers**, not from new textures. This is the only way 100+ kit pieces fit in a texture
budget.

---

## Part C — The AAA quality bar, decomposed

"The bar" is not a vibe. Across both games it decomposes into gates that can be *failed*:

| # | Gate | What it means concretely | HD2 evidence | ARC Raiders evidence |
|---|---|---|---|---|
| 1 | **Grid & scale honesty** | Every piece on grid; door/window/step heights match a human body | Min-diameter levels, kit-derived dimensions **[V]** | Corridor/ceiling minimums; Bastion clearance **[V]** |
| 2 | **Generic-asset floor** | The most-repeated assets are the highest quality, because they set the base impression | Biome assets captured to "highest possible quality" to "ensure a high visual quality-bar" **[V]** | Photogrammetry-first: mundane rocks/trees before hero props **[V]** |
| 3 | **Material coherence** | Shared, colour-calibrated materials across all biomes/zones | Colour chart in every scan; colour-matching algorithm; guidelines **[V]** | Materials shared across the entire game **[V]** |
| 4 | **Silhouette + value blocking** | Readable at distance from shape and 2-3 values, before detail | Faction/area differentiation via height, colour, framing, leading lines **[V]** | Major vs minor POI hierarchy; identifiable sub-themes for callouts **[V]** |
| 5 | **Ground integration** | Props sit *in* the ground, not on it | Terrain paint validated across planets **[V]** | **RVT** blends meshes into landscape **[V]** |
| 6 | **Lived-in finish** | Wear, grime, damage and cabling that follow plausible logic | Decals + VFX + lights authored into stamps **[V]** | Damage/cable/vegetation **marked regions** in the wall tool **[V]** |
| 7 | **Composition over scatter** | Clusters, landmarks, trails; never uniform distribution | Hundreds of mocked-up locations, best taken to production **[V]** | Major POIs as "giant eye catchers," minor as discoveries **[V]** |
| 8 | **Readable space for gameplay** | Sightlines, chokepoints and approach vectors are designed | S-shaped valley to break LOS; chokepoints at pillars **[V]** | Segmented wings so players can call out location **[V]** |

**The uncomfortable gate is #2.** It says the cheapest-looking thing in your game is a *generic*
asset, so generic assets are where the budget must go first. Our current kit is blockout-grade;
that means every wall is currently a failed gate #2, and no amount of hero-prop work fixes it.

---

## Part D — Balancing optimizations

Two different meanings of "balancing," and both teams work both.

### D1. Rendering budget balancing — the tradeoff ledger

ARC Raiders is the cleanest published example of *deliberately spending fidelity to buy frame
time*, on a custom NVIDIA UE5 branch **[V]**:

| Feature | ARC Raiders | Cost of the choice (measured by DF) |
|---|---|---|
| Nanite | **Off** | LOD pop-in visible; no virtualized geometry |
| Lumen | **Off** — replaced by probe-based **RTXGI/DDGI** | Light leaks, bounce errors, SSAO artifacts |
| Virtual Shadow Maps | **Off** — cascade shadow maps | Many objects cast no shadow; low max shadow resolution |
| Reflections | Screen-space + cube maps | Dated-looking on metallic surfaces and water |
| RVT + World Partition | **On, core to the pipeline** | — |
| Result | Best-in-class CPU thread scaling, no shader-comp stutter, clean frame times; traversal stutter remains **[V]** | |

Their own tuning data is equally instructive: dropping **dynamic RTXGI and GI resolution** one step
each recovered **~24%** combined, with "little discernible difference" **[V]**. Per-setting costs
measured: RTXGI Static→Dynamic Low/Med ≈ **8%**, High ≈ **13%**, Epic ≈ **30%**; View Distance
Low→Epic ≈ **14%**; Shadows Low→Epic ≈ **12%** **[V]**.

**Law:** the expensive features are the *first* thing to cut and the *last* thing players notice,
provided art direction and composition are carrying the image. Sharpness of intent > sharpness of
shadow.

### D2. Scene-level balancing — the three knobs

HD2's city work names the actual knobs: **map size, object count, player sightlines** **[V]**.
These trade against each other, and the trade must be made per *zone*, not per asset:

| Knob | Raise it and you get | But you pay |
|---|---|---|
| Map size | Vastness, landmark separation, approach variety | Streaming pressure, traversal time, empty-feeling middles |
| Object count | Density, cover, "lived-in" | Draw calls, shadow casters, collision, nav cost |
| Sightline length | Vista drama, sniper/AT value | Overdraw, shadow distance, culling failure, and it *hides* the POIs that sell the space |

HD2 explicitly **broke line of sight** as a design tool — an S-shaped valley was chosen *because*
it breaks LOS and lets key objects terminate the view **[V]**. Shortening sightlines is therefore
both a composition choice and a perf choice; that dual payoff is why it's the cheapest win
available.

**Our translation (Roblox has no RVT, no Nanite, no Lumen):**
- Sightline control is our *primary* perf tool, because we cannot buy our way out with virtual
  geometry. Cull distance, fog, and occluding geometry do the work Nanite does for them.
- Object count → **draw calls and texture memory**, not triangles. Shared atlas + shared materials
  is the whole game; every unique material is a permanent per-frame tax.
- Ground integration (gate #5) has no RVT equivalent, so it must be **authored**: skirt geometry,
  ground-blend decals, and buried bases. Budget for it explicitly.

### D3. Gameplay balancing — factions get different level design

The sharpest finding in the HD2 sources, and it contradicts a default instinct **[V]**:

> Adding cover objects **made it harder for players** against the Terminid (melee) faction,
> because cover prevented players from seeing bugs until too late. This was discovered in
> purpose-built test rooms ("a gym") and became the basis of bug-level design for the rest of the
> project.

Corollaries from the same accounts:
- Level design was **faction-differentiated** — bugs vs bots required different spaces that played
  to each faction's strengths/weaknesses; research was delegated, prototyped, then **codified** **[V]**.
- Defence was staged in **three layers (outer/middle/inner)** with *different gameplay per layer*,
  including deliberately **removing** a strong option (can't defend from the wall top) to force the
  intended behaviour **[V]**.
- Every authored level is validated for **navigation for all enemies** before shipping **[V]**.

**Law:** cover is not universally good. Cover density is a *faction-relative* variable, and it must
be playtested per faction, in a gym, before it goes into the kit's default assembly rules.

---

## Part E — What this means for Galactic Force

Concrete, in priority order. Each item maps to a gate or law above.

1. **Install a clearance + socket contract in `Kit_BK`** (B1/B3). Pieces declare footprint and
   clearance class; the assembler places only through typed sockets and rejects violations. This
   makes `07-synthesis`'s spawn-marker/facing/role decision enforceable. *(Effort: medium. Blocks:
   nothing.)*
2. **Fix gate #2 before any hero work** (C2). The most-repeated wall/roof/floor pieces must reach
   final material quality first. Currently every generic piece is blockout-grade, which caps the
   whole game's perceived quality regardless of hero assets. *(Effort: high. Highest ceiling.)*
3. **Build the detail resolver** (A2/A3). A markup pass: paint damage / cable / vegetation / grime
   regions onto a blockout, resolve to kit detail. This is the ARC Raiders half we lack, and it is
   what lets a small team hit consistent density. *(Effort: high. Do after atlas is stable.)*
4. **Adopt the variant-as-mask rule** (B2). Breached/cracked/scorched = same mesh + damage mask,
   with a "no-damage" safe zone painted per piece. Preserves swap-without-gaps. *(Effort: low.)*
5. **Sightline budget as a first-class number** (D2). Define max sightline per zone and enforce it
   in the battlefield generator; it pays twice (composition + perf). *(Effort: low-medium.)*
6. **Run a faction gym before locking assembly rules** (D3). Two rooms, one per enemy faction, to
   test whether our default cover density helps or hurts against melee vs ranged. Cheap, and it
   prevents a global design error. *(Effort: low. High information.)*
7. **Write down the tradeoff ledger** (D1). One page: what we deliberately don't do (no per-pixel GI,
   no unique materials, no high-res shadow casters on small props) and what we accept visually as a
   result. Prevents re-litigating the same cuts every milestone. *(Effort: trivial.)*

**What NOT to copy:** the text-file-driven, no-visual-editor authoring of HD2's city generator
**[V]**. It works for a studio with designers who live in it daily. For us it would mean every
layout bug is invisible until runtime. Our generator needs a preview.

---

## Sources

Verified **[V]** claims come from:

- **GDC 2025 / Adobe Developer Summit — "Helldivers 2: Diving into Biome Material Creation with a
  Tiny Team," Romain Lemaire (Arrowhead)** — gdcvault.com/play/1035421 ; summary at
  forum.gameaify.com/t/…/102 (2 artists, 100+ assets, colour-matching algorithm, layered
  high/low-frequency materials, 4-week foundation, deformation logic/reuse).
- **Romain Lemaire, ArtStation "Helldivers II – Sandy Biomes"** — rlemaire.artstation.com/projects/V2VNBb
  (dune + crater generators, three tilers on an RGB mask, World Machine vistas, real-time colour
  grading of materials, biome variants: mineral/acid/spiky/moon).
- **Michiel Werring, "Helldivers 2 – Tech. World Design"** — michielwerring.com/helldivers-2.html
  (modular kits for verticality, Bethesda-kit lessons, hundreds of mocked locations, faction-
  difference research delegated then codified, reusable fighting position kit).
- **Kevin Miles, "Helldivers 2"** — kevmiles.net/helldivers.php (Stingray; procedural Mega Cities &
  Factories; zoning rules → Stamps; Voronoi 2D packing; ideal stamp sizing; tuning map size, object
  counts, sightlines; text-file authoring with no visual editor).
- **Simon Sundström, "Helldivers 2"** — simonsundstrom.com/helldivers-2 (stamp-as-confined-area and
  max diameter; spatial composition; fortress anatomy; three-layer defence with removed options;
  S-valley for LOS breaking; enemy-nav validation; the "cover hurts vs bugs" gym finding).
- **Nexon Developers Conference talk, reported by Dot Esports** — dotesports.com/arc-raiders/news/arc-raiders-art-creation
  (~20 people for all 3D content: 15 world / 4 character; custom landscape-data library; RealityScan
  auto low-poly; ~120,000 photos; auto-placement of grass/pebbles; 20-minute landscape scenes;
  box→concrete-wall tool with marked damage/cable/vegetation zones; data-socket building tool;
  extraction point in a few hours).
- **Unreal Engine developer interview, "Embark Studios build the award-winning ARC Raiders"** —
  unrealengine.com/developer-interviews/… (RVT + World Partition as core; Unreal Insights profiling;
  14M copies; TGA 2025 Best Multiplayer).
- **Digital Foundry, "ARC Raiders PC strips back UE5 features for performance"** —
  digitalfoundry.net/reviews/… (Lumen/Nanite/VSM disabled; RTXGI probe GI; CPU thread scaling; no
  shader-comp stutter; traversal stutter persists; shadow/LOD/light-leak costs; ~24% from RTXGI+GI
  resolution).
- **Embark Studios, Pontus Ryman, "Working with Photogrammetry in Practice"** —
  medium.com/embarkstudios/… (colour chart per scan; break biome into granularity layers;
  capture mundane/generic assets first to set the quality bar, hero assets second).
- **Michael Anderson, ArtStation "Arc Raiders – Buried City"** — michgregand.artstation.com/projects/4NGyoL
  (procedural Old Town building system; window/inset modules; materials shared game-wide; individual
  artists owning specific buildings).
- **ARC Raiders official "Evolution" dev diaries (S2 EP2/EP3)** — Alpine reference-scanning trip;
  major/minor POI taxonomy; minimum corridor metrics; Stella Montis verticality, segmented wings and
  callout legibility; lighting a windowless map.

## Not verified / deliberately omitted

- HD2's frame-rate target and exact per-stamp object budgets — no primary source found; the
  "60fps" figure circulates without attribution, so it is not used here.
- Any specific ARC Raiders triangle/draw-call/VRAM numbers — DF and the optimization guides describe
  *relative* costs only.
- HD2's Stingray fork specifics (streaming granularity, HLOD scheme) — not public.
- ARC Raiders' exact kit piece counts and grid module — not published.
