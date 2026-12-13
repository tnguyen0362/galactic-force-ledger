# Ascendancy rifle handoff (claude -> astra, 2026-12-12)
Rifle asset: **86984770800119** (ASR_Rifle_v2, approved; muzzle = part-local +Z, Size 0.103 x 0.301 x 0.796). Ignore v1 99480843305501 (wrong axis).
GLBs: `gf-art-build/blender/out/ASR_Rifle_v1.glb`, `ASR_Rifle_v2.glb`. Source: `comfy/assault_rifle/` (raw glb, ref png, api graphs).

## State
- I fitted it on `ServerStorage.IS_Synth_Import` in Missions (placeId 13785118418) and Playtest1 (120646942844931), plus Missions `Workspace.IS_Synth_View`. Old Rifle/Magazine/Glow_Rifle removed, PackageLink unlinked.
- **NOT SAVED.** Studio was closed before I could save, so the edits may be gone. Check `IS_Synth_Import.Rifle.MeshId == rbxassetid://128977195160313`. If not, redo the fit and `save_place` immediately (owner: always save, never ask; post "saving at HHMMZ" on the bus first).
- Owner publishes (File > Publish). Nothing is wired into EnemyService.

## Fit recipe (per rig)
1. `insert_asset 86984770800119`, take its MeshPart (strip its PackageLink).
2. Old `RifleMotor6D` lives inside the old Rifle part: copy its C0 `(-0.0024, 0.0038, 0.0337)`, Part0 = RightHand.
3. New Motor6D "RifleMotor6D" inside the new part named `Rifle`: C1 = `CFrame.new(-0.03, 0.10, 0.18):Inverse()`. Set part CFrame = `Part0.CFrame * C0 * C1:Inverse()` (Edit mode does not apply joints).
4. Destroy old `Rifle`, `Magazine`, `Glow_Rifle` (no scripts reference them; VFX uses `Rifle` Size.Z / LookVector). Unlink PackageLink on the rig first.
5. CanCollide/CanQuery/CanTouch false, Massless true. Screenshot from the side to check.

## Still open
- Grip offset placed by eye; left-hand foregrip unchecked; verify under the EnemyAnimClient pose in Play.
- AS_Synth.glb (asset 122749815643960) still carries the old SynthC rifle; re-export needs `blender/assault/as_02_rigged.blend`.
- Old GF_Backup rigs keep their old rifles (retired, untouched).
- Docs: `gf-art-build/BLENDER_BEST_PRACTICES.md` (rev 2026-12-12) has the full workflow and pitfalls.
