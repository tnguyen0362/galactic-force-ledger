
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
Palette (pixel comparison vs reference sheet, Synth front): lit ceramic top-15% (172,164,156) vs ref (186,170,163); median brightness 56 vs 83; ref trooper front is only ~0.7% red (ours 4%); ref legs are mostly cream, ours black; ref visor is bright red emissive, ours absent; arms rest pose raised (ref: arms low). Texture noise patches (L forearm, helmet seam, boots) are bake artefacts.
Triangles LOD0/1/2/3: humanoids 9.2-10.9k / 4.1-4.9k / 1.6-1.9k / 549-656; Hound 2444, Walker 3088, Drone 1004.
