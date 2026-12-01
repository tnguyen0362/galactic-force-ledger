# Human arsenal - status (2026-12-01)

All eight weapons built (AR01, SMG03, SG04, MR07, GL22, LMG12, RL09, P01) via gf-art-build/blender/
(`human_arsenal_lib.py`, `gen_human_ar01.py`, `human_weapons.py`, `gen_human_arsenal.py`,
`finalize_human_arsenal.py`, `pose_check_human_arsenal.py`).

## Done (measured, headless Blender 5.3)
- LOD0/1/2 tris all under budget; see `final_report.json`. LOD1 ~50%, LOD2 ~20% of LOD0 (collapse decimate).
- 1024x1024 palette atlas (color/metalness/roughness PNG in `atlas/`), 2 materials per weapon (Atlas + cyan Glow).
- Per weapon: Body + (Mag where the weapon has a CosmeticMagazine) meshes under `<WID>_Weapon_Root` with
  Grip_Primary / Grip_Secondary / Magazine_Grip / Muzzle_Attachment / Ejection_Effect_Attachment empties.
- GLB for LOD0/1/2 and FBX for LOD0 in `export/<WID>/`.
- QA renders in `renders/`: side R/L, 3/4 front/rear, wireframe, LOD comparison, lineups.

## NOT verified
- Nothing imported into Roblox or tested in-engine. Export axis/scale conventions in Studio unverified.
- glTF exporter warns about 3 texture nodes (color/metal/rough separate); Roblox SurfaceAppearance needs the maps assigned manually.
- Poses (`poses/`, `pose_report.json`) are an OFFLINE check on an R15 block proxy using WeaponPose.luau numbers
  (shoulder positions approximate). Grip contact is vertex-distance, reach <= 1.89 with waist yaw. Not the production rig,
  not animated; real hold/aim/reload still needs a Studio pass (Studio was claimed/hands-off).
- Aim = camera zoom only (no sights wired), so aim pose = ready/aim transform; reload shown with class pose offsets, magazine not animated.
- Looks have not been approved by the owner.
