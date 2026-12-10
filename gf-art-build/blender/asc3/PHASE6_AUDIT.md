
## Update 3: GPU bake optimisation + v07 palette (measured, Synth, RX 7700 / HIP)
Bake time per unit (6 passes + composite + GLB):
| variant | time |
|---|---|
| CPU (Ryzen 7 8700F) | 222 s |
| GPU, all units visible (original) | 318 s, rising to 585 s by the 8th unit (bake copies accumulating in scene) |
| GPU, everything else render-hidden ("isolation") | 161-172 s flat, all 8 units |
| + persistent data | 166 s (no effect) |
| adaptive sampling off | 163 s (no effect at 12 spp) |
| 48 spp all passes | 191 s; AO hf-noise 8.4 -> 5.9, BC/RM/N unchanged (<0.6 mean diff) |
Findings: every pass costs ~24 s at 12 spp regardless of type (albedo has no rays), slope ~0.2 s per extra sample, so ~22 s/pass is fixed overhead (not scene upload, not margin: ~4 s). GPU compute 11-40% because the run is CPU-side-bound. HIP-RT was already enabled. Isolation also changed AO (the overlapping source meshes + other bake copies were occluding it). `AO_SAMPLES=64` added: only AO benefits from samples.
Palette: CORRECTION - the earlier back-view claims (ref legs cream/ours black, ref visor red/ours absent, arms raised) came from rendering the BACK of the models (camera at y=-40); they are withdrawn. Correct front view (camera y=+40, rot 90,0,180): BC ceramic texels (185,171,157) match the reference highlight (185,170,163); the darker look was the AgX view transform. Still open: front red share higher than reference (~7% vs 0.7%), boxier proportions than the reference's long chamfered plates.
Triangles LOD0/1/2/3: humanoids 9.2-10.9k / 4.1-4.9k / 1.6-1.9k / 549-656; Hound 2444, Walker 3088, Drone 1004.

## Update 4: joined-mesh bake + v08 texture pass
Per-object bake overhead confirmed (Synth albedo pass, 12 spp): 1 mesh 2.2 s, 5 meshes 7.6 s, 18 meshes 25.2 s (~1.4 s/mesh), joined throwaway mesh 4.3 s. `JOIN=True` in asc3_bake.py bakes one joined copy per pass (real meshes untouched). Full unit: 180 s -> 53-55 s (all 8 humanoids rebaked at ~54 s). Output vs per-mesh bake: mean diff <1/255 (BC 0.9, RM 0.29, N 0.34 on 0-255). Remaining per-unit cost: composite+save 18 s, AO (64 spp) 15 s.
v08 texture changes (post_process): metal capped at 0.55 and roughness floored at 0.40 (fixes chrome blotches; verified max metal 140/255, min rough 102/255), red "A" insignia on the +x pectoral plate. Front lineup render: lineup_v08_front.png (insignia visible on Synth/Assault/Support/Officer/Prime/Infiltrator; Shield shows its own emblem).
Not done: slimmer/chamfered plate remodel, red-share reduction, plate grain, Roblox import check, Hound/Walker/Drone palette.

## v14-v15 (2026-12-10)
- v14: chamfered plates, shin/ankle cleanup, foot fin removal (asc3_cleanup.py), all humanoids baked.
- v15: A-pose. Rigs posed (arms ~27deg out, rifle forward); asc3_bake.make_copy_collection now captures the posed mesh.
  Baked in A-pose: Synth, Assault. PENDING: Infiltrator, Support, Shield, Exo, Officer, Prime (open out_asc3/asc3_v15_apose.blend, rerun bake queue).
  Gotcha: pose bones need rotation_mode QUATERNION before pb.matrix assignment works.
