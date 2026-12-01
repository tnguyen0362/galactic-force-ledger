# Galactic Force human arsenal — handoff

## Owner intent and current state

The owner requested **eight human weapons**, not the 11-weapon Ascendancy roster in the earlier arsenal handoff. The controlling brief is `C:\Users\tnguy\.codex\attachments\cfa6dfd1-f303-4d2d-97d9-ad046d5b6465\goal-objective.md`. The supplied image is `C:\Users\tnguy\Downloads\Galactic Force Arsenal Reference Board-1.png`; use it for visual inspiration, not its faction branding or weapon names.

**Only one unfinished AR-01 draft has been made. The other seven new Blender assets have not been built.** The AR-01 still looks like a simple blockout and does not meet the owner's quality bar. The owner is angry that extensive usage went into incremental tests, LODs, and exports before a convincing weapon or the wider arsenal existed. Do not call the AR-01 finished or present the technical measurements as visual approval.

Authorized roster: AR-01 Service Rifle, SMG-03 Jackal, LMG-12 Suppressor, SG-04 Breacher, MR-07 Ranger, GL-22 Arcus, RL-09 Atlas, and P-01 Service Pistol. Existing primitive in-game weapon builders exist for all eight; they are not the requested new Blender assets.

## Latest recoverable work

- Latest saved working copy: `C:\Users\tnguy\gf-art-build\hero_wip\human_ar01_wip_v8_details.blend`. The shared live Blender file was `C:\Users\tnguy\gf-art-build\dropship_interior_wip1.blend` and was already dirty; all saves were `copy=True`. Verify the live state and coordination bus before changing anything, and do not overwrite the live file.
- Editable source collection: `GF_Human_AR01_Codex`. Two-mesh assembly study: `GF_Human_AR01_ExportDraft`; separate draft LOD scenes/collections include `GF_Human_AR01_LOD1_Study_v4` and `GF_Human_AR01_LOD2_Study_v4`. The user did not approve the design.
- Latest source review: `C:\Users\tnguy\gf-art-build\human_ar01_threequarter_v3.png`. Earlier side and opposite-side reviews are `human_ar01_side_v1.png` and `human_ar01_opposite_v2.png`; they predate some edits. The current rifle has a skeletal stock, simple receiver, magazine, trigger guard, optic, handguard and recessed muzzle, but lacks the craftsmanship, silhouette, material nuance and actual hand-fit proof requested.
- Latest GLB **study**, not a production-ready asset: `C:\Users\tnguy\gf-art-build\blender\out_human_arsenal\AR01_export_study_v4.glb`. Blender reimport retained the two-bone rig and sampled magazine travel. It has not been imported or tested in Roblox.
- WIP atlas files: `human_weapon_basecolor_v2.png` and `human_weapon_roughmetal_wip.png` in `out_human_arsenal`. They are flat palette swatches, not final UVs, authored wear or validated Roblox SurfaceAppearance assets. The earlier `human_weapon_basecolor_wip.png` is too dark due to incorrect color encoding.
- Blender source scripts are in `C:\Users\tnguy\gf-art-build\blender\`: `gen_human_ar01_codex.py`, `refine_human_ar01_codex.py`, `rig_human_ar01_codex.py`, `refine_human_ar01_v3_codex.py`, `assemble_human_ar01_codex.py`, `atlas_human_ar01_codex.py`, `refresh_human_ar01_export_codex.py`, and `lod_human_ar01_codex.py`. They are separate from the Git repo; several refuse to overwrite existing collections or atlas outputs. Inspect before rerunning. The LOD generator was last configured to create v4 collections and cannot be blindly rerun against a file that already has them.
- Detailed source audit: `C:\Users\tnguy\galactic-force\docs\human-arsenal-ar01-audit.md` (currently untracked). It contains historical values as well as the latest count; use the latest entry and verify current scene state.

## Contracts that must be preserved

- Authoritative gameplay definitions are `game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Weapons.luau`. Do **not** independently change stats, ammunition, firing modes, reload timings, unlocks, or behavior.
- Existing rendering code is `ReplicatedStorage/GF/Shared/WeaponVisuals.luau`; weapon-local `-Z` is forward, `-Y` down. The model uses an invisible `Grip` BasePart as PrimaryPart and a `Muzzle` BasePart. AR-01 has a separately named `CosmeticMagazine` BasePart that the client moves during reload.
- `WeaponPose.luau` defines AR01 primary grip `(0,-0.16,0.12)`, support grip `(0,-0.08,-0.50)`, and magazine grip `(0,-0.21,-0.38)` in Roblox weapon-local coordinates. `Weapon.luau` uses the same pose module as the server character animator, whose hands use IK. Markers in the GLB are **empties with prefixed names and metadata**, not verified Roblox BaseParts; an import/assembly adapter and actual R15 animation validation are still required.
- The draft is authored Blender +Y forward, +Z up. The exported glTF muzzle marker was `(0,0.015,-1.70)`; that confirms the glTF axis conversion only, not Roblox import scale, hand placement, or runtime behavior.
- Prior measurements of an actual Studio `GFSoldierRig` and the installed player armor are historical context, not an actual AR-01 hold validation. The project Blender `PLAYERKIT_PROXY` is a proxy; do not call it the real live R15 character.

## What was and was not verified

- Latest AR-01 draft: **1,836 evaluated triangles** (1,664 body + 172 magazine), two assembled meshes and two material slots in the export study. Draft LOD1 v4 is 716 triangles; LOD2 v4 is 350, exactly the ceiling. These numbers are for this unfinished model and do not establish visual quality or game performance.
- AR-01 source closed meshes were checked for inward normals/nonmanifold boundaries and corrected before the final detail pass; recheck after edits. The v4 GLB had one scene, two meshes, one two-joint skin, two materials/images, and one animation. A Blender reimport reproduced magazine travel at frames 1/25/48. This is a Blender/glTF check only.
- No production R15 grip/aim/reload/locomotion visual validation, no actual-character lineup, no runtime LOD switching, no representative combat performance profiling, no Roblox weapon import, and no owner acceptance have been established.

## Recommended next actions

1. Read the governing brief and reference, inspect the current Blender/session state and the latest render. Prioritize making a credible, polished **AR-01 weapon** before more pipeline work; the existing draft may require significant rebuilding. Keep the human graphite/navy/steel/ceramic/cyan identity and the eight-item roster.
2. Validate against the actual production player rig and armor, including both hands, stock, chest, idle/aim/reload/movement, without interrupting a user playtest. Inspect the current Devin comms/claims before any Studio or Blender use.
3. Once the first weapon establishes the requested standard, complete the other seven distinct silhouettes and production assets. For all eight, deliver compatible rigid assemblies, attachments, optimized LODs, shared material/texture work, game-compatible exports, review renders and evidence as required by the brief.
4. Rebuild/remeasure the LODs and GLBs after every source geometry change. Preserve separate magazine assembly and the runtime BasePart conventions; do not claim Studio integration or target-device performance without actually demonstrating them.
