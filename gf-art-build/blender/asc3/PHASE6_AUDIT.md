# ASC3 Phase 6 audit (2026-12-09) - rigging / animation / visual review

Working file: `C:\Users\tnguy\gf-art-build\blender\out_asc3\asc3_v06.blend` (copy of v05; v04 and v05 untouched).
All numbers below were measured live in Blender 5.3 over MCP, not copied from the manifest.

## Verified OK (all 11 units)
- Skinning: every mesh has exactly one Armature modifier targeting its own rig, one vertex group that is a real bone,
  weight 1.0 on every vertex (rigid whole-part skinning, correct for hard-surface machines).
- Rigs: 20/21 bones humanoid, Hound 14, Walker 15, Drone 2; 38 actions present; walk loops close (first/last pose match).
- Idle actions already sit on the ground (foot-mesh min z = 0.000).

## Defects found and fixed
| Action | Before (foot mesh vs ground) | After (every frame) |
|---|---|---|
| Synth_Walk | -6.8 cm into ground, floats +2.9 cm | 0.000 / 0.000 |
| Exo_Walk | -15.4 cm, +5.4 cm | 0.000 / 0.000 |
| Prime_Walk | -17.5 cm, +9.0 cm | 0.000 / 0.000 |
| Hound_Walk | -9.6 cm (all 4 feet sunk) | 0.000 / 0.000 |
| Walker_Walk | floats 2.4-5.7 cm; Walker_Idle floats 8.7-9.5 cm | 0.000 / 0.000 |
Other humanoids (Assault/Infiltrator/Support/Shield/Officer) had the same class of error and were fixed the same way.
Fix = per-frame root-bone height lock (`asc3_groundlock.py`, keys inserted every frame, LINEAR). Planted foot is now exactly
on z=0 on every frame of every Walk action (verified over all frames, not just keys).

## Findings NOT fixed (documented)
- Animations are not exported anywhere downstream (GLB export_animations=False; data luau has no keys). The ground-lock
  therefore lives only in the .blend until an animation export path exists (B6 / Roblox KeyframeSequence).
- Walk cycles are in-place; measured mean stance-foot speed 1.33-1.72 m/s (Synth 1.33, Exo 1.59, Prime 1.72) but irregular
  (cv ~0.5, heel/toe roll plus lowest-vertex switching) - match runtime WalkSpeed to these or feet will skate.
- Walk loops include a duplicate end frame (frame 0 == frame 24); trim on export or the loop hitches one frame.
- Meshes are not parented to rigs (modifier-only). `asc3_audit_export.py` temp-parents on export, so the GLB warning is
  cosmetic. 82 attachment empties are unparented static objects (named, not bone-bound).
- Visual vs the owner's reference sheet (viewed lineup_textured.png): silhouettes and roles read, rigs are clean, but the
  palette is under-delivered: atlas red-paint coverage 2.4% (Synth) vs ~10% in the reference; ceramic reads grey-white,
  median lit plate texel (126,119,113) vs reference ceramic (167,153,146); geometry is still box/hull primitives with
  little chamfer-plate depth. Fixing this needs generator changes (larger red tabard/pauldron fields, darker warmer plate
  base) and a rebake per unit (live CPU, one unit per call) - not done this pass.
- Known residuals carried over: Prime rifle same scale as trooper rifle, Walker feet small/black, Hound head/neck simple,
  LOD3 decimation spikes, per-unit 2048 atlases (99 MiB textured GLBs; shared atlas is an owner decision, no savings claimed).
- No before/after render pairs were produced; the verified improvement is numeric (foot clearance).

## Update (same day, follow-up pass)
- Walk/Idle loops: dense-baked every frame and the duplicate end frame removed (Walk 0-23, Idle 0-71, Walker 0-71/0-95);
  re-verified foot z = 0.000 on every frame of all 20 Walk/Idle actions (Walker_Idle included).
- Meshes (205) now parented to their rigs; 80/82 attachment empties bone-bound (ATT_Drone_Optic, ATT_Hound_Optic left free).
- Animations exported: `out_asc3/anim/ASC3_<Unit>_anim.glb` x11 (all actions, skins 20/21/14/15/2 joints verified from GLB JSON).
  Exported without applying modifiers (edge-split not baked), so shading differs slightly from static GLBs.
- Foot skating: NOT solved. Foot-bone stance speed (~0.3 m/s humanoid) disagrees with lowest-vertex speed (~1.3 m/s), so
  the cycle's travel speed is ambiguous; tune runtime WalkSpeed in-engine.
- Still open: palette/red coverage/geometry rebuild (needs generator edits + per-unit live rebake).
