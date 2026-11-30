# Biome asset map — what each terrain needs beyond jungle (2026-11-30, epsilon)

The blocker in one line: `Mission.luau` pins `biome = "Jungle"` for every mission
("owner directive 2026-11-28: everything is jungle — rotation suspended"), so Death Valley
dunes, Oregon coast, Nebraska sandhills and the caldera all grow the same jungle. The pin
exists because of the owner's quality bar — jungle is the only biome with complete authored
species coverage (3 variants per role). This doc maps exactly what stands between here and
unpinning: per-foundation biome assignment, the species gaps per biome, and the production
pattern that already worked once.

## 1. The species contract (existing system, no changes needed)

`VegetationService` discovers `Veg_<Biome>_<Role>_<Letter>` in ServerStorage.GF.Art,
letters A-F, stops at first gap. Roles: **Canopy / Mid / Scrub / Ground / Rock / Log**.
Ecology parameters per biome (density, treeline, forest noise) already exist for all five
biomes in `ECO` — the planting machinery is done. Missing biome/role combos fall back to
Forest assets, except where `NO_FOREST_FALLBACK` blocks it (pines in a jungle read wrong;
the same logic will apply in reverse — jungle assets in a desert read wrong).

The Jungle quality bar (what "done" looks like per the owner's directive): 3 variants per
role, authored meshes, ~15 species per biome plus kit-rock fallback coverage.

## 2. Current inventory (measured in the saved place, v244)

| biome | Canopy | Mid | Scrub | Ground | Rock | Log | total | state |
|---|---|---|---|---|---|---|---|---|
| Jungle | 3 | 3 | 3 | 3 | 0* | 3 | 15 | complete — the reference |
| Forest | 2 | 2 | 2 | 1 | 2 | 0 | 9 | thin — needs +1 variants, logs, ground cover |
| Tundra | 2 | 1 | 1 | 1 | 3 | 0 | 8 | thin |
| Arid | 1 | 1 | 2 | 1 | 3 | 0 | 8 | very thin — 1 canopy = every tree identical |
| Industrial | 1 | 1 | 1 | 1 | 2 | 0 | 6 | skeletal — and arguably a non-jungle outlier biome |

*Jungle rocks use the Kit_Terrain_Rock* fallback series, which is fine everywhere.

## 3. Per-foundation biome assignment

Foundations are real places; the biome should honor the place. Variety within a foundation
comes from the biome's internal noise, not from rolling unrelated biomes on it.

| fv | real place | assigned biome | rationale |
|---|---|---|---|
| fv1/bfh | Teton front + Jackson basin | **Forest** | montane valley forest, the archetype |
| fv2 | corrugated ridge-and-valley | **Forest** | forested ridges, flank-and-hunt |
| fv3 | high alpine glaciated | **Tundra** | above-treeline alpine, snags and rock |
| fv4 | massif + eastern plains | **Forest** | treed massif, open plains east — treeline ecology already handles the split by elevation |
| fv5 | basin-and-playa + butte | **Arid** | dry basin, sparse scrub |
| fv6 | parallel ridges + giant basin | **Arid** | semi-arid basin country |
| fv7 | Valles Caldera NM | **Grassland** (NEW) | valles are grass meadows with ponderosa rim — the real place is famous for exactly this |
| fv8 | incised canyon plateau | **Arid** | canyon country, strata rock |
| fv9 | glaciated valley corridors | **Tundra** | alpine valleys |
| fv10 | Nebraska Sandhills | **Grassland** (NEW) | grass dunes — trees are nearly absent in the real place; grass IS the biome |
| fv11 | Oregon coast | **Coastal** (NEW) | shore pine headland, dune grass beach — plus the open water question below |
| fv12 | Death Valley dunes | **Arid-Dune variant** | creosote/mesquite sparse xerophytes; mostly bare rippled sand |

Industrial has no natural foundation — it was a pre-geogen biome for the old procedural
terrain. Recommendation: retire it from terrain rotation (keep assets for installation
dressing — dead snags and scrap fit battlefield-set dressing around Ascendancy structures).

## 4. The asset production list

Per-biome gaps against the 3-variants-per-role bar. Counts are NEW species to author.
Roles a biome legitimately lacks (e.g. no canopy in grassland) are marked —

### Forest (biome for fv1, fv2, fv4 — highest usage, do first)
- Canopy +1 (3 total): a third large broadleaf/conifer mix form
- Mid +1, Scrub +1, Ground +2 (ground cover is what makes forest floors read)
- Log +3 (fallen deadwood — jungle has them, forest floors need them more)
- **total: 11 species**

### Tundra (fv3, fv9)
- Canopy +1 (stunted spruce/fir form), Mid +2, Scrub +2, Ground +2
- Log +2 (dead snags standing/fallen — the biome's signature)
- Rock is already strong (3)
- **total: 9 species**

### Arid (fv5, fv6, fv8 — heavy usage)
- Canopy +2 (only 1 exists — junipers/pinyon shapes), Mid +2, Scrub +1, Ground +2
- Log +1 (deadwood/snag)
- **total: 8 species**

### Grassland (NEW biome — fv7, fv10)
No canopy role at all — the biome's truth is openness. Roles: Mid (rare lone trees /
shrub thickets in swales), Scrub (bunchgrass clumps — the core species), Ground (grass
carpet patches, wildflower spots), Rock (light).
- Mid +2 (lone cottonwood/shrub forms), Scrub +3 (bunchgrass variants — THE species),
  Ground +3, Rock reuse kit
- ECO entry needed: forestScale high, forestBase very low, treeline n/a — noise-driven
  meadow texture instead of forest regions
- **total: 8 species + 1 ecology definition**

### Coastal (NEW biome — fv11)
- Canopy +2 (shore pine / wind-flagged spruce — flagged crowns are the signature)
- Scrub +2 (dune grass, saltgrass), Ground +2 (beach strand plants), Rock +2 (sea-stacked
  barnacled? no — keep simple: shoreline boulders)
- ECO entry + the water decision below
- **total: 8 species + 1 ecology definition**

### Arid-Dune variant (fv12)
Not a new biome — an Arid ecology variant: budgets cut hard (dunes are near-barren),
species reused from Arid plus:
- Scrub +2 (creosote bush, mesquite — the actual Death Valley species)
- **total: 2 species + ecology variant entry**

### Grand total: ~46 new species + 2 new biome definitions + 1 ecology variant

## 5. Production pattern (proven, cheap)

The jungle species came from Blender python generators (`gf-art-build/blender/gen_jungle.py`
pattern) exporting GLBs, uploaded via the asset pipeline into ServerStorage.GF.Art.
Measured cost of the jungle suite: one generator script, 15 species. Per-biome cost is
therefore roughly one focused generator session each — this is Blender-lane work (delta's
lane, or claude-art), not engine work.

Species quality bar from the jungle set: mesh-authored, low-poly but shaped silhouettes,
variants differ in STRUCTURE not just scale.

## 6. Beyond species — what unpinning actually takes

Species are necessary but not sufficient. The full unpin checklist:

1. **Biome-per-foundation wiring** — `Mission.luau` reads `GF_GeoFoundation` (already
   published by GeographyService) and maps through the table in section 3 instead of the
   jungle pin. ~15 lines.
2. **BiomeLook per biome** — lighting/atmosphere/terrain-material palettes exist for the
   five current biomes; Grassland/Coastal need entries, and terrain materials must follow
   the foundation (sand for fv12/fv11-beach, grass for fv10/fv7, rock/snow for alpine).
   Verify what the geo writer already does per-foundation before assuming gaps.
3. **fv11 water decision** (carried from the foundation inventory): the ocean zone decodes
   as flat low ground. Options: paint water terrain voxels (a writer pass keyed on
   elevation below sea level — the heightfield knows exactly where the ocean is), treat as
   out-of-bounds, or leave as salt flat. Painting water is the correct answer for a
   beachhead fantasy and the data fully supports it.
4. **Encounter/dressing ecology coupling** — WorldDressing already reads GF_Biome; verify
   its per-biome behavior covers the new biomes or degrade gracefully.
5. **Unpin rotation** — the actual one-line change, last.

## 7. Sequencing proposal

| phase | content | why first/last |
|---|---|---|
| 1 | Forest completion (11) | covers fv1/fv2/fv4 — most-rolled terrain |
| 2 | Grassland biome + species (8+eco) | fv10 already in rotation growing jungle dunes right now — the most wrong-looking live terrain |
| 3 | Arid completion (8) + dune variant (2) | covers fv5/6/8/12 — biggest terrain-count per species |
| 4 | Tundra completion (9) | fv3/fv9 |
| 5 | Coastal biome + species (8+eco) + fv11 water | depends on the water decision; newest terrain |
| 6 | wiring + BiomeLook + unpin | one small engine pass at the end |

Phases 1-5 are parallelizable art-lane work; phase 6 is an hour of engine.
