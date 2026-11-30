# Assembly grammars — case study

Author: epsilon. Date: 2026-11-30. Sources: minecraft.wiki (Template pool, Jigsaw structure),
minecraftdocs.dev worldgen systems documentation, Microsoft Learn Minecraft creator reference.
Warframe tileset behavior from long-term community documentation. This is the theory backbone
for parameterized generation: how vocabulary + grammar produces endless valid variety.

---

## 1. Minecraft jigsaw: the reference implementation

The system that generates every village, bastion, ancient city, and trial chamber — battle-tested
across hundreds of millions of seeds:

### The pieces and the connectors

- Structures are **templates** (authored pieces) containing **jigsaw blocks** — connector
  markers embedded in the piece itself. Each jigsaw block declares: what pool it draws from
  (target pool), what connector type it accepts, and its orientation.
- **The connector travels with the piece.** This is the architectural key: pieces are
  self-describing. The assembler doesn't know anything about villages — it knows how to
  satisfy connectors. New pieces join the vocabulary without assembler changes.

### Template pools — the unit of choice

- A pool = **weighted element list + fallback pool**. Weights are relative (1 vs 3 = 25%/75%).
- Element types: `single` (one template), `list` (several placed as a unit), `feature`
  (a placed feature — how trees arrive), and **`empty` — a deliberate nothing that terminates
  a branch**. Negative space is an authored choice, not an accident.
- **Fallback pool**: when nothing in the main list fits, the fallback is tried — typically
  small filler pieces. And at the depth limit, ONLY the fallback is offered: branches end
  gracefully with terminators rather than hard-cutting.

### The assembly loop

1. Start piece chosen from `start_pool` at the origin chunk, random rotation.
2. A priority queue processes pieces: for each piece, its jigsaw blocks are shuffled then
   sorted by **selection priority** (authors control which connectors fill first).
3. For each connector: draw a weighted piece from the target pool, rotate/position to align
   the connector, **check intersection against the VoxelShape of occupied space** — collision
   rejection is structural.
4. Recurse to depth limit; terminate stragglers with fallback pieces.
5. Failure handling: if the start element is empty or padding checks fail, the structure
   simply doesn't generate — silent rejection, no broken output ever ships.

### Terrain projection — the part that matters most for us

Per-element `projection` field:
- **rigid** — keep the parent's vertical offset (interiors, connected structures)
- **terrain matching** — query ground height and apply a gravity processor: the piece
  conforms to the surface, column-by-column where needed

Minecraft solves in miniature exactly what our builders solve with per-piece raycast settling.
The lesson: terrain conformance is a *per-element decision*, not a global rule — rigid where
structural continuity matters, terrain-matching where ground contact matters.

### Processors — controlled internal variation

Pieces pass through processors at placement: block-rule randomization (cracked/mossy variant
swaps), decay simulation, capped random replacement. **The skeleton is fixed; the surface
varies.** This is HD2's "random groups" pattern in formal dress — and the direct answer to
"infinite variety vs recognizable vocabulary": variety lives in surface parameters and
arrangement, identity lives in skeleton.

## 2. Warframe tilesets and other examples

- Warframe missions assemble from **pre-authored tiles joined at door-frame connectors**.
  The assembler guarantees a path from spawn to extraction; objective tiles are inserted into
  the path with connector compatibility constraints. Tiles are large (whole rooms/complexes)
  and heavily authored — variety comes from arrangement and objective placement, not piece count.
  Lesson: when tiles are big and few, connector COMPATIBILITY is cheap; when pieces are small
  and many, constraint solving gets expensive. Scale of piece determines grammar complexity budget.
- Shape grammars / WFC in one line each: shape grammars = production rules over geometry
  (powerful, mostly academic); wave function collapse = constraint propagation over local
  adjacency (beautiful for texture-like output, wrong for functional structures — it optimizes
  local coherence, and fortifications need global functional logic: a keep, a perimeter,
  gates that make sense. WFC doesn't know what a gate is FOR).

## 3. The theory: what makes grammar-based assembly valid and varied

- **Validity by construction beats validation after the fact.** Jigsaw can't produce floating
  disconnected pieces because the connector mechanics make them inexpressible. Every check
  you can move into the grammar is a check that never fails.
- **But construction can't prove everything** — Minecraft still validates (biome, padding,
  intersection) and rejects silently. The layered answer: construction first, validation
  second, rejection third, and the player never sees a broken output.
- **Negative space is authored.** The empty pool element is the most underrated mechanic:
  "nothing here" as a deliberate weighted choice is what prevents density death.
- **Depth limits + fallback terminators** guarantee completion: no infinite recursion, no
  open connectors left dangling. Every branch ends in a designed ending.

---

## 4. Translations into our stamp system

First the honest architectural judgment: **jigsaw-style recursive snap-assembly does not fit
military fortifications directly.** Fortifications are not topology-accumulated — they are
*single-layout compositions* (perimeter + interior zoning) with strong global logic. Nobody
assembles a fortress room by room. The right frame for us is **constrained layout templates
with parametric connectors**, not recursive piece assembly. What transfers:

1. **Pools + weights + fallback as the parameterization frame.** Each structural role in a
   builder (wall arc, gate, nest cluster, interior clutter group, tower) becomes a pool of
   variants with weights — the seed draws per role. Fallback = the current hardcoded layout.
   *(parameterization)*
2. **Empty as an authored choice.** Clutter/nest/tower pools get empty elements at real
   weights — density varies per seed and restraint becomes normal. A stronghold with four
   nests instead of seven is variety, not absence. *(parameterization — beat 1)*
3. **Per-role terrain conformance decisions.** Rigid vs terrain-matching per element: keep
   and pad rigid (structural continuity), walls/nests/clutter terrain-matched (already true
   via raycast settling). Formalize as placement metadata per role. *(terrain-conformance)*
4. **Processors = our clutter layer.** Surface variation within fixed skeleton: crate stack
   heights, barrel/crate type mix, damage-state dressing drawn per seed. Cheap, high variety
   yield. *(parameterization)*
5. **Connectors as positional metadata, not snap joints.** Our pieces don't snap — but the
   connector CONCEPT transfers as *relationships*: gates connect interior to approach lanes,
   towers connect to wall arcs at flanking offsets, nests connect to lanes facing outward.
   Encode relationships, then solve positions against terrain. This is what orientation
   formalizes. *(orientation, parameterization)*
6. **Depth limiting = composition bounding.** Our equivalent: hard part budgets per role with
   graceful degradation — when budget exhausts, fallback to fewer/smaller pieces rather than
   dropping the site. *(validation, performance)*
7. **Silent rejection, never broken output.** Minecraft ships nothing when generation fails.
   Our contract: a site that fails validation is re-parameterized or relocated — never shipped
   broken with a warning. *(validation)*
8. **Scale-of-piece decision.** Warframe's lesson: big pieces = cheap compatibility. Our
   structural roles are already coarse (ring, nest, tower, keep) — keep the grammar at that
   scale; don't decompose into piece-level assembly. Composition of coarse roles is the right
   complexity budget for Xbox One anyway. *(parameterization — architecture)*
9. **Author the terminators.** Fallback-pool thinking applied to validation repair: when a
   wall arc can't complete (terrain failure), the designed ending is an authored partial-arc
   ruin state (Rubble pieces!) — graceful degradation that reads as intentional.
   *(validation, destruction-aftermath)*
