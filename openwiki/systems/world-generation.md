---
type: systems
title: Procedural world generation and terrain writing
description: How a seed becomes terrain — foundation selection and validation, the compressed heightfield format, adaptive voxel writing, biome and vegetation coupling, the offline bake tool, and the readiness gate.
tags: [terrain, procedural, geography, heightfield, voxels, vegetation]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-a9113e74870ca10bf86e562c
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Bake/BakeDriver.luau
  - id: openwiki-source-8be64b7e9cff79510b02c22b
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Bake/HeightfieldCodec.luau
  - id: openwiki-source-53662faf6232d5f0c4f8f704
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/GeographyService.luau
  - id: openwiki-source-04920ddf85f80c9ed5866125
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/SectorBuilder.luau
  - id: openwiki-source-8c49c83b55fd97f5d5d64686
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/TerrainService.luau
  - id: openwiki-source-9fa884eb05f63957c002ad65
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/VegetationService.luau
  - id: openwiki-source-9c476d85045e04241228a265
    resource: repo://geo-pipeline/export_modules.py
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Procedural world generation and terrain writing

Terrain is generated from **real-world elevation data**, not from noise. The pipeline is:

```
seed + template + territory pool
  → foundation spec (which real crop, rotation, mirror, height scale)
  → validation gate (must be playable before writing)
  → decode compressed heightfield chunks
  → adaptive voxel writes into workspace.Terrain
  → terrain analysis publishes anchors
  → vegetation planted from the same heightfield
  → GF_TerrainReady
```

## Foundations: real places, not noise

`GeographyService` registers twelve foundations (`fv1`…`fv12`), each a real elevation crop:

| id | Character | Biome |
|---|---|---|
| `fv1` | Teton valley (approved prototype / regression reference) | Forest |
| `fv2` | Forest hunter terrain | Forest |
| `fv3` | Alpine crop — **retired** (failed validation repeatedly) | Tundra |
| `fv4` | Forest | Forest |
| `fv5`, `fv6`, `fv8` | Arid canyon/plateau | Arid |
| `fv7` | Valles caldera bowl + rim | Grassland |
| `fv9` | Tundra hunter | Tundra |
| `fv10` | Nebraska sandhills (only gentle pool entry) | Grassland |
| `fv11` | Oregon coast (sea level 58.73) | Coastal |
| `fv12` | Death Valley mesquite dunes | AridDune |

Every entry shares the same grid contract: 36 chunks, `n = 1250` samples per side, `base = 24`, `quant = 0.25`, `rawlen = 1563750` (two entries differ by 102 bytes). The terrain extent is 5000 studs.

`fv3` is kept in the registry but excluded from the active pool. Retiring it was a data decision, not a code change: every roll burned a validation cycle and cascaded to another foundation anyway.

## Specification from a seed

`specFromSeed(seed, template, foundationPool)` is deterministic:

```lua
rng = Random.new(seed * 7919 + 13)
foundation = weighted pick over the active pool
rotation   = 0..3 (90° steps)
mirror     = coin flip
heightScale = 1 + (rng() - 0.5) * 0.10   -- ±5%
```

Two constraints shape the roll:

- **Operation-family weighting.** Sabotage favors concealment terrain (`fv2`, `fv9`, `fv12`), Defense favors defensible elevation (`fv7` caldera), Conquest favors the arena (`fv7`, `fv11`), etc. The pick is a pure function of `(seed, template)` — no extra randomness source.
- **Territory pool.** A region's `foundations` list constrains candidates to its pinned landforms. Unknown or retired ids are filtered silently; an empty effective pool falls back to the global rotation so a bad config can never produce no world at all.

Biome comes from the foundation entry itself (`biomeForSpec`), which is why biome and landform cannot diverge: they read the same spec.

## Validation gates writing

Before any voxel is written, `validateSpec` decodes the candidate (~0.1 s) and analyses it:

| Check | Requirement |
|---|---|
| Mission anchors | must exist and be connected |
| LZ → objective distance | 450–1500 studs |
| LZ → objective route | no longer than `max(1400, distance * 1.8)` |
| Objective → extraction distance | 450–1800 studs |
| Objective → extraction route | no longer than `max(2000, distance * 1.65)` |
| Passable area fraction | ≥ 0.45 |
| Largest connected traversable component | ≥ 0.75 |
| Placement sites | ≥ 120 |

A failing spec triggers a deterministic fallback chain through the active foundations, capping height scale at 1.02; `fv1` with neutral orientation is the last resort because it passes conservative worst-case validation. The fallback is visible: `GF_GeoValidationPass`, `GF_GeoValidationFallback`, and the original rejection reasons are published.

## The heightfield format contract

The compressed format is shared by the Python exporter and the Luau decoder, and the contract is written in both files:

1. Heights are quantized to **0.25 studs**, offset so the minimum is 0.
2. Each row starts with an **absolute uint16 LE** value.
3. Every subsequent column is a **signed byte delta** from the previous value.
4. A delta outside ±120 uses **escape byte 127**, followed by an absolute uint16 LE.
5. The byte stream is padded to a multiple of 4 and encoded in a custom 91-character base85 alphabet.
6. The encoded text is split into chunks (55,000 chars each; 36 chunks for a full foundation), each emitted as a Luau module returning a string.

Why this shape:

- **No compression library.** The decoder is pure arithmetic (`buffer` reads plus `bit32`-free integer math), which works identically in Roblox and the standalone CLI.
- **Row deltas** turn smooth terrain into mostly small bytes; the escape handles cliffs without widening every value.
- **A custom alphabet** avoids backslashes, quotes, and brackets that would complicate Lua long strings.
- **Chunking** keeps each module small enough to require and concatenate, and lets the bake tool decode only the slices it needs.

`HeightfieldCodec.decode` reverses the process into a `uint16` buffer-backed sampler (`sample(x, z)`, `raw(row, col)`). The header records the exporter path (`gf-geo/export_modules.py`), and both sides must change together.

## Writing voxels

`SectorBuilder.write` is the writer:

- **128-stud tiles**, each expanded to the 4-stud voxel grid (`CELL = 4`) and written with `Terrain:WriteVoxels`.
- A **fractional-occupancy shell** rather than solid columns, preserving slope/material continuity at tile boundaries.
- `task.wait()` between tiles so a large write cannot monopolize a frame.
- The runtime geography writer additionally follows the surface: large rectangles in flat country, recursively split rectangles in high-relief country, cutting dense input volume roughly in half without changing any non-air voxel.

Performance work in the header is specific and measurable: delta+b85 decode avoids a multi-megabyte concatenated string copy; sampling is direct buffer arithmetic; each 4-stud height sample is computed once per tile instead of up to five times; empty z-columns share immutable rows. Memory stays bounded by the decoded heightfield plus one small tile cache.

## Runtime versus bake

There are three terrain paths, selected by attributes:

| Path | Trigger | Behaviour |
|---|---|---|
| Runtime geography (default) | normal boot | decode + validate + adaptive write, async |
| Baked foundation | `GF_ForceBakedTerrain == true` or a baked place | skip runtime writes, plant vegetation over the baked foundation |
| Battlefield plan | `GF_BattlefieldGen == true` | use `BattlefieldService.plan` sampler for a 1500-stud sector |

The **bake tool** (`BakeDriver`) is an edit-mode utility: it decodes the full-resolution heightfield once, caches it, and writes terrain slices (`BakeDriver.slice(tx0, tx1, tz0, tz1)`) — useful for producing a persistent reference world without paying runtime cost.

## Readiness and ordering

`TerrainService.build(seed)` sets `GF_TerrainReady = false` immediately, then dispatches generation:

1. `GeographyService.generate(spec)` validates, clears terrain, writes, and publishes `GF_GeoFoundation`, `GF_GeoSeed`, validation flags, timings, and memory delta.
2. Terrain analysis publishes `GF_AnchorLZ`, `GF_AnchorObjective`, `GF_AnchorExtraction`, and a grounded `GF_ExtractionLZ`. This happens **before vegetation** (density follows the corridor) and **before readiness** (arrival reads anchors at release).
3. `VegetationService.plant` runs against the same in-memory heightfield.
4. Only then `GF_TerrainReady = true`.

If generation fails, the failure path still sets `GF_TerrainReady = true` — a broken generator must never hang mission boot waiting for a signal that will not come. Callers additionally cap their waits (35 s in `Mission`, 40 s in arrival control), so a hung generation degrades to an incomplete world rather than a stuck server.

## Biome-driven vegetation

`VegetationService` is a biome ecology layer over the heightfield:

- Stratified 24-stud cell scan with low-frequency forest-region noise, a noise-modulated treeline, slope rejection, and a valley-moisture proxy.
- Species are **authored mesh models** in `ServerStorage.GF.Art`, named `Veg_<Biome>_<Role>_<Letter>` (`Veg_Forest_Canopy_A`, `Veg_Arid_Rock_B`). Roles are Canopy, Mid, Scrub, Ground, Rock, Log.
- No part-built trees: if a role has no authored species, it is simply not planted ("quality assets or nothing"). Shrub/stone roles keep a palette-tinted primitive fallback so the ground is never bare.
- Frame-sliced work, and every planted instance carries `GF_VegTier` (1 always visible, 2 Balanced+, 3 High only), so the client can cull density per graphics tier without the server knowing the device.

## Region-bound worlds

When a deploy crosses into a different territory, `WorldRegenService` republishes `GF_FoundationPool` and triggers regeneration so the world matches the chosen operation's planet. Battlefield props are rebuilt through the same service so they ground on whatever terrain actually exists instead of surviving as floating boot residue.

See [[openwiki/systems/battlefield-planning.md]] for the plan-driven sector path, and [[openwiki/systems/mission-lifecycle.md]] for how the seed and region reach this pipeline.
