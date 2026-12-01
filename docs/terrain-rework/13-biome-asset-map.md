# Biome asset production spec — Blender lane (2026-11-30, epsilon)

> **DELIVERY STATUS 2026-12-01: ALL SUITES DELIVERED + LIVE-VERIFIED.** Forest 15, Tundra 14,
> Arid 17 (incl. dune-variant Scrub_D/E/F), Grassland 8, Coastal 9 — cloud-uploaded, installed
> in ServerStorage.GF.Art, and confirmed planting in live fv2/fv6/fv10/fv11 verification boots.
> Asset IDs + installer: tools/art/vegetation/asset_manifest.csv + install_veg.luau (69 species).
> AridDune needs no separate suite: the Arid suite's dune supplements cover it by design
> (chain-fallback AridDune -> Arid in VegetationService).

Everything the Blender lane needs to build, per biome. No engine work in this doc — that
side is handled separately. The quality bar is the jungle suite (`gen_jungle.py` pattern):
mesh-authored, low-poly with shaped silhouettes, variants that differ in STRUCTURE not scale,
palette-disciplined. Output contract per species: one GLB per asset, named exactly
`Veg_<Biome>_<Role>_<Letter>.glb` (letters A, B, C...), same as the jungle suite.

Roles: **Canopy** (large trees, 20-50 studs), **Mid** (small trees/large shrubs, 5-24),
**Scrub** (bushes/clumps, 2-7), **Ground** (tufts/patches/floor cover, 1-3),
**Rock** (boulders, 3-16), **Log** (fallen/standing deadwood, 9-18 long).

Species counts are minimums for a complete suite; more variants are always welcome.

---

## 1. Forest — 15 species

Temperate montane forest (Teton front range is the reference terrain: coniferous forest
with aspen mixed in). The most-used biome in the pool.

| asset | count | look |
|---|---|---|
| Veg_Forest_Canopy_A/B/C | 3 | tall conifers (spruce/fir/pine forms) — distinct silhouettes: one narrow spire, one broad layered, one irregular lodgepole-ish |
| Veg_Forest_Mid_A/B/C | 3 | young conifers + one aspen-ish broadleaf small tree |
| Veg_Forest_Scrub_A/B/C | 3 | understory bushes — rounded leaf shrubs, berry-thicket forms |
| Veg_Forest_Ground_A/B/C | 3 | fern tufts, grass-and-forb patches, mossy ground mats |
| Veg_Forest_Log_A/B/C | 3 | fallen deadwood: one mossy rotting log, one bare weathered log, one broken stump-snag |

## 2. Grassland — 8 species (NEW biome)

Nebraska sandhills + Valles Caldera valles. The biome IS grass — no canopy role at all.
Openness is the point; these species are accents, not walls.

| asset | count | look |
|---|---|---|
| Veg_Grassland_Scrub_A/B/C | 3 | bunchgrass clumps — THE core species. big dense tufts, waist-high, seed-head variants |
| Veg_Grassland_Ground_A/B/C | 3 | grass carpet patches, wildflower spots, low creeping mat |
| Veg_Grassland_Mid_A/B | 2 | rare lone trees: one cottonwood-ish broadleaf, one shrub thicket clump — sparse swale accents |

## 3. Arid — 14 species

Dry basin/canyon country (basin-and-playa, canyon plateau). Pinyon-juniper woodland
is the real-world reference.

| asset | count | look |
|---|---|---|
| Veg_Arid_Canopy_A/B/C | 3 | junipers/pinyons — short gnarled spreading trees, NOT tall: one twisted juniper, one broad pinyon, one half-dead skeleton tree |
| Veg_Arid_Mid_A/B/C | 3 | shrub-trees: sagebrush-large, mesquite-ish, yucca/cluster forms |
| Veg_Arid_Scrub_A/B/C | 3 | sagebrush clumps, dry brittlebush, prickly pear / cactus pad clusters |
| Veg_Arid_Ground_A/B/C | 3 | dry grass tufts, scattered stone-lichen mats, desert-forb sparse patches |
| Veg_Arid_Log_A/B | 2 | bleached deadwood — sun-bleached grey, twisted |

## 4. Arid-Dune — 3 species (Death Valley variant)

Mesquite Flat dunes. Near-barren rippled sand; plants are rare events.

| asset | count | look |
|---|---|---|
| Veg_AridDune_Scrub_A/B/C | 3 | creosote bush (sparse open branching), mesquite clump, dead skeleton shrub — all sparse enough to read as exceptions on bare sand |

## 5. Tundra — 14 species

Alpine, above and near treeline (glaciated valleys, high alpine). Hardy, stunted,
rock-dominated.

| asset | count | look |
|---|---|---|
| Veg_Tundra_Canopy_A/B/C | 3 | stunted subalpine fir/spruce — krummholz forms: wind-cropped, flag-tipped, dense-low |
| Veg_Tundra_Mid_A/B | 2 | dwarf pine thickets, low juniper mats |
| Veg_Tundra_Scrub_A/B/C | 3 | heather/berry low shrubs, dwarf willow clumps, sedge tussocks |
| Veg_Tundra_Ground_A/B/C | 3 | alpine grass tufts, moss cushions, lichen-field patches |
| Veg_Tundra_Log_A/B/C | 3 | snags: one standing silver snag, one fallen weathered trunk, one splintered stump |

## 6. Coastal — 9 species (NEW biome)

Oregon coast — Pacific City/Cape Kiwanda. Wind is the sculptor: everything flagged
or cropped.

| asset | count | look |
|---|---|---|
| Veg_Coastal_Canopy_A/B/C | 3 | shore pine / wind-flagged spruce — crowns blown one-sided away from the sea, the biome's signature |
| Veg_Coastal_Scrub_A/B/C | 3 | dune grass clumps (tall bladey), saltgrass mats, beach-salal low shrubs |
| Veg_Coastal_Ground_A/B/C | 3 | beach strand plants, sand-creeping mats, driftwood-side grass tufts |

---

## Cross-cutting notes

- **Rocks**: intentionally absent from this spec. The existing Kit_Terrain_Rock series
  covers all biomes. If a biome wants signature rock later (arid strata, coastal sea-stack
  texture), that's a separate optional pass.
- **Scale discipline**: canopy assets should read at battlefield range — strong silhouette
  trumps detail. Players see vegetation mostly at 100+ studs or not at all.
- **Collision**: same contract as jungle — trunk/primary mass collides, crowns don't.
- Reference the jungle GLBs in `gf-art-build/blender/out_jungle/` for poly budgets and
  export conventions.

## Status (2026-11-30) - vegetation suites built

Forest (15), Grassland (8), Arid (14 + 3 Arid-Dune Scrub D/E/F), Tundra (14), Coastal (9) generated headless in `gf-art-build/blender/gen_<biome>.py` with outputs in `out_<biome>/` (GLB + LODs + review renders). All within triangle budgets. Not uploaded or installed. See `14-biome-vegetation-suite-report.md`.
