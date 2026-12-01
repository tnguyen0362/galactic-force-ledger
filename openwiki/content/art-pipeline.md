---
type: "Reference"
title: "Art pipeline: kits, rigs and the Blender arsenal"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-5ac5586612050f8adc1361fc
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/WeaponVisuals.luau
  - id: openwiki-source-7a0a04659dd3dfbcc8540983
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/ArtService.luau
  - id: openwiki-source-e9b530a102cd065bd789351f
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/RigBuilder.luau
  - id: openwiki-source-eb6990455a08b66b8d8297fe
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/Weapon.luau
  - id: openwiki-source-ae49cc292e70049a9ede3cf3
    resource: repo://gf-art-build/blender/gen_human_arsenal.py
  - id: openwiki-source-c3fab00b5ea9daeb46ea990f
    resource: repo://tools/art/arsenal/arsenal_data.luau
  - id: openwiki-source-f7e395d2c20a3d96c3e1c0be
    resource: repo://tools/art/arsenal/install_arsenal.luau
  - id: openwiki-source-73ca7eefafabf23cc5714adc
    resource: repo://tools/art/kit/BASEKIT_V1_HANDOFF.md
  - id: openwiki-source-17a6862dd8746144a857f693
    resource: repo://tools/art/kit/gen_kit.py
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Art pipeline: kits, rigs and the Blender arsenal

Art arrives in three stages: **Blender/Python generates meshes**, an **edit-mode Luau installer** places them in the DataModel, and **runtime code only clones templates**. Nothing in gameplay generates meshes, and nothing in gameplay depends on an asset being present — every art lookup is allowed to return `nil` and fall back.

## ArtService: the single runtime access point

`ServerStorage.GF.Art` is the library. `ArtService` exposes the operations other services use:

| Function | Behaviour |
|---|---|
| `exists(id)` | Is there a child with that name? |
| `firstExists(ids)` | First id in a preference list that exists — lets legacy names keep working |
| `measure(id)` | Bounding-box size of a stored template without placing it (layout math) |
| `clone(id)` | Clone a `Model`, tag it `GF_ArtInstance`, return `nil` when absent |
| `place(id, position, opts)` | Clone, optionally uniform-scale by target height or factor, sink into ground by half-height, yaw, parent |
| `placeKit(id, position, opts)` | Place using the piece's own bottom-centre pivot, `ScaleTo` rather than resizing parts, and preserve authored textures |
| `reskin(model, color, material)` | Strip textures and surface appearances, apply a flat palette color |

Two details matter operationally. `placeKit` deliberately **never reskins** kit pieces, because they carry authored palette textures that a naive reskin strips; it only multiplies color for the Ascendancy kit under jungle weather, and it skips `Neon` parts so glow survives. And `ArtService.actorsFolder()` find-or-creates `workspace.ActiveActors`, because objective and outpost art can build before the first enemy exists — a direct index crashed the relay build at mission start.

Because `clone` and `place` return `nil` instead of throwing, a missing asset degrades to "that prop is not there" rather than a failed boot.

## Rigs: built in-place by RigBuilder

`RigBuilder` constructs the `AscendancyTrooper` rig directly in `ServerStorage.GF.Art`, once, in an edit-mode session. It is a code-built rig, not an imported one:

- Limb parts are declared as size + bind CFrame + color, with feet at y=0 and roughly 5.3 studs of height before tier scaling.
- Joints are `Motor6D` instances whose `C0`/`C1` express the **same world pivot** in each part's bind frame, so `Transform` rotations pivot at shoulders, hips, elbows, and knees rather than at part centers.
- Tapered torso and layered armor shells are intentional: the file's stated directive is "no chunky boxes, anatomically correct joints."

Enemies then pick the rig up through the ordinary `ArtService.clone` path, so no enemy behavior code needs to know the rig was built by a tool.

## The Blender arsenal

The weapon viewmodels come from a Blender build, not from Roblox primitives. `gf-art-build/blender/gen_human_arsenal.py` is the entry point:

- It loads `ar01_v1.blend` and appends the `AR01` collection, then builds `P01`, `SMG03`, `SG04`, `GL22`, `MR07`, `LMG12`, `RL09` from builder functions.
- Each weapon has a triangle budget (`AR01` 2000, `LMG12` 3000, `P01` 1000, and so on); the script reports tris, part counts, Y extent, and whether the result is within budget.
- Output is a combined `arsenal_individual_v1.blend` plus a render sheet.

The bridge from Blender to Roblox is data, not binary: `tools/art/arsenal/arsenal_data.luau` is generated from `guns.blend` v3 LOD0 assets. Each weapon row carries its uploaded `assetId` and the attachment offsets in weapon-root-local studs, in a frame that **faces -Z** after a 180-degree Y correction (imported assets arrive rotated).

`tools/art/arsenal/install_arsenal.luau` is the edit-mode installer:

1. `InsertService:LoadAsset(assetId)` per weapon.
2. Strip `PackageLink` noise, anchor parts, choose the largest part as `PrimaryPart`, weld the rest to it.
3. Rotate 180 degrees about Y so the muzzle faces the project convention.
4. Create attachments at the recorded offsets: `Grip_Primary`, `Grip_Secondary`, `Magazine_Grip`, `Muzzle_Attachment`, `Trigger_Attachment`, `Ejection_Effect_Attachment`, and weapon-specific extras such as `Bolt_Attachment` or `Drum_Attachment`.
5. Tag the model with `GF_AssetId` and `GF_ArsenalVersion`.

The mirror carries the installer and the data table, not the imported models: those live in the place under `ServerStorage.GF.Art.Arsenal`. The installer's own header notes it has not been run everywhere, and the mirror's `ServerStorage/GF/Art` contains only the rig script — so treat arsenal presence as a per-place installation state, not a repository fact.

## The viewmodel contract

`WeaponVisuals.build(weaponId)` looks up `ReplicatedStorage.GF.Art.Arsenal.<WID>` and wraps a clone in a `GF_Viewmodel` model:

- **Invisible `Grip` root part as `PrimaryPart`**, positioned at the mesh pivot. The mesh pivot *is* the legacy grip-root frame (`Grip_Primary ≈ (0, -0.22, 0.1)`), which is what lets the new meshes drop into code written for primitive placeholders.
- Every descendant part is anchored, non-collidable, non-query, massless, and shadowless — the assembly is `PivotTo`-driven per frame, never physics.
- If the template is missing, `build` returns `nil` and `Weapon.luau` constructs its primitive fallback viewmodel with the same `Grip`/`PrimaryPart` convention. Muzzle flash then finds `Muzzle_Attachment` by recursive search, with a fallback path.

That contract is the seam: combat, animation, and VFX code bind to a `PrimaryPart` plus an attachment name, not to a specific mesh.

## Kits and architecture pieces

The structure kit has its own producer: `tools/art/kit/gen_kit.py` runs headless Blender and generates **two independent faction kits** — Human (graphite/navy/steel/ceramic with cyan and muted gold) and Ascendancy (obsidian/violet-gray with bronze and ivory) — deliberately different silhouettes rather than recolors.

Kit conventions, stated in the generator and the BASEKIT handoff:

- **One mesh, one material, one embedded 128×128 palette PNG** per faction, laid out as a vertical dark→light gradient so hard surfaces get free base darkening.
- Modeled in metres, scaled ×3.57 so one Blender unit equals one stud at the game's character scale.
- **Origin = bottom centre**, so `placeKit` and assembly recipes can pivot at ground level.
- Naming `Kit_<Faction>_<Piece>`; props 100–900 tris, buildings under 2500.
- BASEKIT v1 extends the module set to 103 pieces on a fixed 14.28 × 1.4 × 10 module grid, with fractions allowed and pivots/footprints frozen so damage and variant pieces match their base piece.

Installation is again a script, not a build step: `install_kit.luau` / `install_bk.luau` place kits into `ServerStorage.GF.Art`, `build_assemblies.luau` composes guard posts, checkpoints, depots, compounds and strongholds from module recipes, and `normalize_installed.luau` fixes up installed pieces. The Studio runbook (`tools/art/STUDIO_WINDOW_RUNBOOK.md`) records the expected install count (17 pieces) and the manual verification steps.

## Why this split exists

Roblox cannot write binary assets from a script run, and the repository cannot carry uploaded mesh binaries. Splitting the pipeline this way keeps every step reproducible:

- Blender scripts are deterministic and versioned in git.
- The uploaded asset ids and attachment offsets are generated into a Luau data module, so the install is repeatable.
- The runtime sees only `ServerStorage`/`ReplicatedStorage` templates, accessed through one fallback-safe service.

See [[openwiki/systems/presentation.md]] for what happens once these assets are animating, and [[openwiki/systems/combat.md]] for the muzzle/hit math that consumes the attachment contract.
