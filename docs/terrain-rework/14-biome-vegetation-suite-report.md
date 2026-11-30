# Biome vegetation asset suite - inventory and technical report

Generated from `gf-art-build/blender/out_<biome>/report.json` (headless Blender 5.3, deterministic crc32 seeds). Asset-level metrics only; **no runtime FPS claims** - profile in Studio before making any.

Budgets: LOD0/1/2/3 triangle caps per category (see `veg_lib.BUDGET`). Every asset passes; build exits non-zero on any violation.

## Forest (15 species)

| Species | Budget cat | LOD0 | LOD1 | LOD2 | LOD3 | Dims LOD0 (x,y,z studs) | LOD0 GLB KB |
|---|---|---|---|---|---|---|---|
| Veg_Forest_Canopy_A | large_tree | 784/1200 | 348/600 | 148/200 | 38/60 | 10.5 x 11.6 x 39.8 | 230 |
| Veg_Forest_Canopy_B | large_tree | 396/1200 | 176/600 | 76/200 | 42/60 | 11.3 x 12.2 x 36.2 | 193 |
| Veg_Forest_Canopy_C | large_tree | 960/1200 | 416/600 | 148/200 | 54/60 | 20.6 x 20.1 x 39.4 | 242 |
| Veg_Forest_Mid_A | medium_tree | 464/700 | 216/350 | 80/120 | 32/40 | 9.4 x 9.3 x 15.9 | 204 |
| Veg_Forest_Mid_B | medium_tree | 288/700 | 108/350 | 54/120 | 30/40 | 7.3 x 6.6 x 18.0 | 190 |
| Veg_Forest_Mid_C | medium_tree | 312/700 | 134/350 | 60/120 | 30/40 | 6.9 x 6.3 x 13.2 | 192 |
| Veg_Forest_Scrub_A | large_shrub | 316/350 | 140/160 | 54/60 | 12/16 | 6.0 x 6.6 x 4.3 | 188 |
| Veg_Forest_Scrub_B | large_shrub | 284/350 | 132/160 | 60/60 | 12/16 | 6.9 x 6.7 x 3.7 | 188 |
| Veg_Forest_Scrub_C | small_shrub | 149/180 | 63/80 | 24/30 | 12/12 | 5.0 x 5.0 x 1.6 | 181 |
| Veg_Forest_Ground_A | ground | 108/120 | 30/60 | 20/20 | cull | 3.5 x 3.4 x 1.3 | 179 |
| Veg_Forest_Ground_B | ground | 90/120 | 54/60 | 10/20 | cull | 3.3 x 3.3 x 1.6 | 175 |
| Veg_Forest_Ground_C | ground | 90/120 | 50/60 | 16/20 | cull | 3.3 x 3.2 x 0.6 | 177 |
| Veg_Forest_Log_A | log | 200/400 | 87/180 | 42/64 | 16/24 | 13.6 x 2.2 x 2.5 | 174 |
| Veg_Forest_Log_B | log | 139/400 | 66/180 | 16/64 | 16/24 | 12.9 x 1.7 x 2.1 | 173 |
| Veg_Forest_Log_C | log | 261/400 | 127/180 | 54/64 | 12/24 | 13.1 x 5.0 x 2.7 | 176 |

## Grassland (8 species)

| Species | Budget cat | LOD0 | LOD1 | LOD2 | LOD3 | Dims LOD0 (x,y,z studs) | LOD0 GLB KB |
|---|---|---|---|---|---|---|---|
| Veg_Grassland_Mid_A | medium_tree | 678/700 | 274/350 | 116/120 | 30/40 | 12.6 x 13.0 x 14.2 | 178 |
| Veg_Grassland_Mid_B | small_tree | 415/450 | 195/220 | 66/80 | 12/24 | 9.9 x 9.2 x 5.7 | 154 |
| Veg_Grassland_Scrub_A | grass | 64/64 | 32/32 | 12/12 | cull | 2.5 x 3.4 x 3.3 | 133 |
| Veg_Grassland_Scrub_B | grass | 60/64 | 30/32 | 12/12 | cull | 5.6 x 5.8 x 2.3 | 132 |
| Veg_Grassland_Scrub_C | grass | 62/64 | 32/32 | 12/12 | cull | 3.0 x 3.2 x 4.2 | 132 |
| Veg_Grassland_Ground_A | ground | 90/120 | 54/60 | 18/20 | cull | 2.7 x 2.4 x 1.1 | 134 |
| Veg_Grassland_Ground_B | ground | 80/120 | 46/60 | 20/20 | cull | 1.7 x 1.5 x 0.8 | 135 |
| Veg_Grassland_Ground_C | flower | 70/100 | 42/48 | 14/16 | cull | 1.1 x 1.4 x 1.3 | 133 |

## Arid (17 species)

| Species | Budget cat | LOD0 | LOD1 | LOD2 | LOD3 | Dims LOD0 (x,y,z studs) | LOD0 GLB KB |
|---|---|---|---|---|---|---|---|
| Veg_Arid_Canopy_A | large_tree | 392/1200 | 177/600 | 94/200 | 44/60 | 18.1 x 16.3 x 15.1 | 189 |
| Veg_Arid_Canopy_B | large_tree | 560/1200 | 228/600 | 88/200 | 32/60 | 15.2 x 15.0 x 15.9 | 211 |
| Veg_Arid_Canopy_C | large_tree | 558/1200 | 238/600 | 80/200 | 42/60 | 20.7 x 14.9 x 22.8 | 187 |
| Veg_Arid_Mid_A | medium_tree | 441/700 | 200/350 | 78/120 | 12/40 | 8.6 x 9.8 x 8.1 | 197 |
| Veg_Arid_Mid_B | medium_tree | 360/700 | 68/350 | 22/120 | 18/40 | 9.2 x 7.0 x 6.7 | 191 |
| Veg_Arid_Scrub_A | large_shrub | 243/350 | 105/160 | 54/60 | 12/16 | 4.3 x 3.8 x 2.8 | 183 |
| Veg_Arid_Scrub_B | large_shrub | 224/350 | 100/160 | 36/60 | 12/16 | 4.7 x 5.4 x 1.4 | 185 |
| Veg_Arid_Scrub_C | large_shrub | 279/350 | 132/160 | 48/60 | 12/16 | 3.1 x 2.9 x 2.9 | 178 |
| Veg_Arid_Scrub_D | small_shrub | 162/180 | 72/80 | 24/30 | 12/12 | 3.4 x 3.2 x 3.5 | 176 |
| Veg_Arid_Scrub_E | large_shrub | 256/350 | 108/160 | 36/60 | 12/16 | 4.5 x 3.9 x 2.2 | 183 |
| Veg_Arid_Scrub_F | small_shrub | 141/180 | 54/80 | 24/30 | 12/12 | 1.1 x 2.9 x 2.3 | 173 |
| Veg_Arid_Ground_A | ground | 84/120 | 48/60 | 18/20 | cull | 2.7 x 2.8 x 1.2 | 173 |
| Veg_Arid_Ground_B | ground | 102/120 | 51/60 | 18/20 | cull | 2.4 x 1.9 x 0.3 | 174 |
| Veg_Arid_Ground_C | ground | 64/120 | 32/60 | 16/20 | cull | 1.4 x 1.8 x 1.2 | 172 |
| Veg_Arid_Log_A | log | 173/400 | 87/180 | 42/64 | 16/24 | 12.4 x 2.4 x 1.9 | 172 |
| Veg_Arid_Rock_A | big_rock | 192/600 | 90/280 | 36/100 | 24/32 | 11.0 x 9.0 x 7.6 | 182 |
| Veg_Arid_Rock_B | rock | 75/200 | 60/96 | 15/32 | 12/12 | 7.8 x 6.0 x 3.0 | 174 |

## Tundra (14 species)

| Species | Budget cat | LOD0 | LOD1 | LOD2 | LOD3 | Dims LOD0 (x,y,z studs) | LOD0 GLB KB |
|---|---|---|---|---|---|---|---|
| Veg_Tundra_Canopy_A | medium_tree | 540/700 | 212/350 | 104/120 | 36/40 | 11.6 x 11.2 x 20.4 | 218 |
| Veg_Tundra_Canopy_B | medium_tree | 380/700 | 160/350 | 68/120 | 30/40 | 9.1 x 10.1 x 17.9 | 205 |
| Veg_Tundra_Canopy_C | medium_tree | 248/700 | 92/350 | 40/120 | 30/40 | 6.3 x 6.5 x 23.9 | 194 |
| Veg_Tundra_Mid_A | small_tree | 348/450 | 148/220 | 51/80 | 12/24 | 9.8 x 7.2 x 3.9 | 204 |
| Veg_Tundra_Mid_B | small_tree | 216/450 | 92/220 | 40/80 | 18/24 | 5.5 x 5.0 x 8.9 | 191 |
| Veg_Tundra_Scrub_A | large_shrub | 180/350 | 72/160 | 24/60 | 12/16 | 2.9 x 2.9 x 2.3 | 187 |
| Veg_Tundra_Scrub_B | large_shrub | 224/350 | 100/160 | 36/60 | 12/16 | 3.8 x 4.0 x 1.4 | 195 |
| Veg_Tundra_Scrub_C | small_shrub | 75/180 | 15/80 | 15/30 | 12/12 | 1.8 x 1.6 x 0.9 | 182 |
| Veg_Tundra_Ground_A | ground | 84/120 | 48/60 | 18/20 | cull | 2.2 x 1.9 x 1.0 | 183 |
| Veg_Tundra_Ground_B | ground | 108/120 | 54/60 | 18/20 | cull | 3.1 x 2.6 x 0.2 | 185 |
| Veg_Tundra_Ground_C | ground | 64/120 | 32/60 | 16/20 | cull | 0.9 x 1.0 x 1.0 | 182 |
| Veg_Tundra_Log_A | snag | 119/500 | 56/240 | 26/80 | 6/24 | 2.4 x 2.0 x 11.6 | 180 |
| Veg_Tundra_Log_B | snag | 93/500 | 39/240 | 26/80 | 8/24 | 1.9 x 1.9 x 6.7 | 179 |
| Veg_Tundra_Log_C | log | 139/400 | 66/180 | 16/64 | 16/24 | 10.7 x 1.6 x 1.6 | 181 |

## Coastal (9 species)

| Species | Budget cat | LOD0 | LOD1 | LOD2 | LOD3 | Dims LOD0 (x,y,z studs) | LOD0 GLB KB |
|---|---|---|---|---|---|---|---|
| Veg_Coastal_Canopy_A | medium_tree | 280/700 | 116/350 | 40/120 | 18/40 | 13.2 x 11.4 x 14.4 | 191 |
| Veg_Coastal_Canopy_B | large_tree | 496/1200 | 212/600 | 104/200 | 30/60 | 14.1 x 15.7 x 29.9 | 209 |
| Veg_Coastal_Canopy_C | medium_tree | 344/700 | 160/350 | 68/120 | 30/40 | 10.4 x 13.2 x 20.4 | 196 |
| Veg_Coastal_Scrub_A | grass | 48/64 | 28/32 | 12/12 | cull | 3.9 x 4.5 x 2.9 | 175 |
| Veg_Coastal_Scrub_B | large_shrub | 224/350 | 100/160 | 36/60 | 12/16 | 4.1 x 4.3 x 1.3 | 189 |
| Veg_Coastal_Ground_A | ground | 108/120 | 54/60 | 18/20 | cull | 3.1 x 2.8 x 0.2 | 179 |
| Veg_Coastal_Ground_B | ground | 48/120 | 28/60 | 10/20 | cull | 1.4 x 0.9 x 0.8 | 175 |
| Veg_Coastal_Rock_A | big_rock | 255/600 | 60/280 | 15/100 | 15/32 | 7.5 x 8.6 x 4.0 | 177 |
| Veg_Coastal_Rock_B | rock | 75/200 | 60/96 | 15/32 | 12/12 | 6.0 x 5.4 x 2.5 | 178 |

Total species: 63; total GLB payload (all LODs): 39.6 MB.

Note: Arid includes the three Arid-Dune supplements as `Veg_Arid_Scrub_D/E/F` (same biome id). Tundra has no rocks (reuse terrain rocks per brief).

## Foliage approach: opaque geometry vs alpha cutout vs hybrid

All foliage is real opaque, double-sided geometry (tiered plates, blades, card leaves) textured from one 512x256 palette atlas per biome. Rationale: Roblox MeshParts do not give reliable sorted alpha; cutout cards cost overdraw and shimmer at distance, and silhouette quality at the triangle budgets comes from shape, not texture. Trade-off accepted: foliage reads as faceted/stylised rather than leafy-detailed, matching the Helldivers/Destiny/Astroneer direction. A hybrid (opaque core + cutout fringe) was not needed to meet the budgets.

## LODs / runtime

LODs are exported as `lod/<name>_LOD1..3.glb`, outside the discovery pattern, so they are never registered as species. Roblox Automatic RenderFidelity is the runtime LOD; no custom LOD system.

## Known soft spots

- Several Forest assets and logs sit well under budget (room for more detail).
- Rocks are low-poly faceted/stacked-slab; Arid Rock_A reads as layered strata but is blocky.
- Each GLB embeds the 512x256 atlas (130-250 KB each); a Roblox-side shared texture would cut payload.
- Forest ECO has no Log role (engine lane); Tundra snags are vertical (`Log_A/B`).
- `gen_forest.py` not yet refactored onto `run_main`.

## Remaining integration validation (not done here)

- Import to Studio (owner approval needed - no upload/install performed), check scale vs Jungle assets and R15, ECO min/max rescale, collision.
- Runtime profiling for any FPS/memory claim; verify RenderFidelity LOD switching distances.
- Engine lane items out of scope: Industrial, Grassland/Coastal ECO, Arid-Dune ecology, foundation mapping, BiomeLook, coastal water, Jungle pin removal.
