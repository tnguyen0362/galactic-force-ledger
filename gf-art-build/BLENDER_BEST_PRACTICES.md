# Blender best practices for Galactic Force (Phase 15 art)

Rev 2026-12-12 (full rewrite by claude after the IS_Synth, ASSAULT SYNTH and Ascendancy rifle jobs). Previous versions: `BLENDER_BEST_PRACTICES.pre_2026-12-12.md`, `.pre_2026-12-10.md`, `.pre_2026-12-01.md`.
Read this before driving Blender. The generic gate standard (G0-G9, manifest, dependency table, completion report) is `LLM_TO_BLENDER_MCP_PIPELINE.md` in this folder.
Scripts: `C:\Users\tnguy\gf-art-build\blender\` (untracked in the home repo except what is committed; repo copies under `galactic-force\...`).

Sections: 1 owner rules, 2 who drives Blender (bus), 3 MCP behaviour, 4 how a unit is made (including the INF02 continuous-mesh example in 4.1), 5 units/axes/export contract, 6 upload, 7 Studio import and fitting, 8 weapons, 9 verification, 10 pitfalls, 11 GPU baking, 12 live-Blender rigging/audit lessons, 13 legacy hero/elite/ASC2/environment pipelines, 14 state.

## 1. Owner rules (non-negotiable)
1. **Live Blender over MCP only.** Never `blender -b` / `--background`. The owner watches the live window. (Old headless pipelines in section 13 are historical.)
2. **Never plain-save over a working .blend.** Snapshot with `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)` or save a new file. Never `taskkill /IM blender.exe` (kills the owner's session); kill your own stray process by PID only.
3. **The owner generates, I clean up.** Models come from the owner's generator pipeline (Pixal3D/TRELLIS 2 via ComfyUI, TRELLIS/Hunyuan) from the owner's reference art. My job is cleanup/refit/polish, remove-only where possible, not regeneration "to improve quality".
4. **One unit end to end.** Reference lock -> blockout/cleanup -> UV/bake -> rig -> animate -> LOD/export -> engine proof, with Studio import proof EARLY (G2) and again at release (G8). No roster-wide rebuilds or rebakes for one change. Lock proportions/palette at G0/G1; changing them reopens that unit only.
5. **Blender and a ComfyUI job never run at the same time** (16 GB RAM box; ComfyUI leaves about 2 GB). Close/idle Blender before queuing a ComfyUI job and vice versa.
6. **After a bake, no edits.** Edit -> rebuild lo -> rebake -> re-export. Palette changes go through per-unit `_ovr`; shared `PAL` edits are global edits.
7. **Never touch PI_* / CODX_* objects** (other agents' work). Do not clear the scene.
8. **The Synth antenna is always centred on the right ear cup.**
9. **Evidence before claims.** Report measured numbers (tris, bones, mm penetration, slide, bounds) and what was NOT tested. Never claim "1:1", "AAA", "pixel-perfect". Owner quality bar: "2.5 AAA".
10. **Never defer work because of context/memory limits** (global CLAUDE.md). Commit early, keep runbooks in repo docs, resume from git + docs + the bus after compaction.
11. **CSP folder:** "CSP" = Clip Studio Paint. Never scan `Downloads\CSP Drawings + References\`; read only the exact files the owner names.
12. Stop when the owner says stop; report state and commit.

## 2. Who drives Blender, and the bus
- One agent drives the live session at a time. Before touching Blender or Studio, re-read `C:\Users\tnguy\devin-comms\claims.md` and `messages.log` (newest line per resource wins), post a claim, and post a RELEASE line when done (name what changed and what is unsaved).
- Claim resources separately: `blender (live session)`, `Studio <place> Edit DM`, `ComfyUI`.
- Studio: never stop a Play session you did not start; post "saving at HHMMZ" before any `save_place`; nothing is live until the owner does File > Publish. Do not edit VegetationService/ArtService/TroopVisuals/WeaponPose without an alpha/beta ack. Do not rewire EnemyService/walkers unless asked (assets go on rig templates; "remove" means move to `ServerStorage.GF_Backup.OldEnemyRigs`).
- Never write the user's name/email/project details into outside services (uploads, searches).

## 3. MCP call behaviour (the things that cost hours)
- `execute_blender_code` times out around 120-180 s but the code keeps running. Never retry a long call: poll the output file mtime. Long jobs: start a `bpy.app.timers` job, log to a file, poll the log (the log is truncated at start: confirm it is fresh before trusting `ALL DONE`).
- Each call has its own namespace; reload images/helpers every call.
- Shader nodes by **type** (`n.type == "BSDF_PRINCIPLED"`), never by name; read enum identifiers instead of hardcoding; colour goes on the node input.
- **Imported objects use QUATERNION rotation:** `rotation_euler` is silently ignored. Rotate mesh data (`mesh.transform(Matrix.Rotation(angle, 4, 'Z'))`) and judge by vertex bounds, not object rotation. Hidden meshes still show in `look` unless `hide_render=True` too.
- `mcp__blender__look` with a small `max_size`; it can keep showing an old small view: set the camera/view explicitly.
- **NLA tracks stay active after an export**; evaluate at `scene.frame_set(1)` or clear the action AND zero pose bones before measuring or rendering (a Synth once read 1.3 m instead of 1.98 m). Blender 5.3 slotted actions: after assigning, `frame_set(f+1); frame_set(f); view_layer.update()`.
- glTF export prints dozens of "Armature must be the parent of skinned mesh" warnings when a rig exists in the file: harmless noise.

### ComfyUI via MCP (image -> 3D)
- `set_workflow_slot` edits do NOT persist and `run_workflow` converts the UI json with **stale widget values** (it once re-ran the trooper sheet instead of the rifle). Working method: take the converted API graph from `/history/<prompt_id>` (`prompt[2]`), patch values in Python, POST it to `http://127.0.0.1:8188/prompt`, poll `/history/<id>` (`job wait` returns early), then `fetch_outputs`.
- Always verify the result by GLB accessor min/max before trusting a filename (rifle ~1.0 x 0.37 x 0.13; trooper ~1.9 tall).
- Props use the trooper multiview graph with front/back conditioning links removed (left + mirrored right). See `comfy\MULTIVIEW_PIPELINE.md` and `comfy\assault_rifle\`.

## 4. How a unit is made now (IS_Synth, AS_Synth, rifle as worked examples)
1. **Raw generator GLB** (often 30-50 MB, 200k+ verts): import into its own collection/scene (`AS_`, `ASR_` prefixes), keep the raw hidden.
2. **Cleanup/refit** against the owner's reference sheet: measure the reference first (ortho crops only for widths), split the mesh into R15-style parts, fit to the generated shape, remove-only edits.
3. **Lo meshes under the triangle ceilings** (SynthGene ceilings: LOD0 12k / LOD1 6k / LOD2 2.5k / LOD3 800; props such as the rifle about 2.6k), UV, 4096 bakes from the joined hi mesh (`BAKE_HI`), `pack_tex.py` for the atlas set.
4. **Rig + 12 actions + LODs + collision + export** (`blender\assault\as_rig.py` -> `assault\out\export\AS_Synth.glb`; checkpoint `as_02_rigged.blend`, which is NOT necessarily the file open in Blender).
5. **Size for upload:** `shrink_glb.py` JPEG-encodes BC maps to stay under Open Cloud's 20 MB cap (2048 PNG export was 22 MB, shrunk 16 MB).
6. **Upload, import proof, fit** (sections 6-8), then commit and update the unit's runbook.
Scripts live in `blender\imgsynth\imgsynth.py` (IS_Synth) and `blender\assault\` (`as_gen.py`, `as_rig.py`, `pack_tex.py`, `shrink_glb.py`); runbook findings in `blender\imgsynth\IMGSYNTH_RUNBOOK.md`. SynthGene v6 (commit `df476d7`) is done and untouched.
Remaining AS_ polish: fingers, thigh smears, palette via `_ovr`; the exported AS_Synth.glb still carries the old SynthC rifle until re-exported.

### 4.1 Infiltrator (SYNTH-INF-02) | Polishing and rigging a continuous mesh

Use this approach when the generated body and clothing share a surface and the target accepts a skinned MeshPart. INF02 kept **one mesh** with an R15-style bone hierarchy and two cape controls. If a runtime script expects separate body parts and Motor6Ds, verify that contract before choosing this route. The Missions preview proved the skinned import only.

#### Fit the silhouette before reducing geometry

1. Keep the imported GLB hidden and untouched. Work on a copy in a dedicated live Blender scene. Make a separate checkpoint before baking. Follow the live MCP and scene ownership rules in sections 1–3.
2. Measure crown to sole in the front drawing, excluding antennae. INF02 measured about 858 px for 1.90 m. Rotate the imported mesh 180 degrees about Z to face +Y, put the soles at Z = 0 and center the stance. Check the front, back and both profiles at the same orthographic scale.
3. Resolve disagreements between drawings explicitly. The front and rear cape hems differed. Keep the asymmetric drape and flag the hem for review. A side view exposed a duplicate rear antenna. Compress the extra stalk into its mount, align the remaining stalk to the anatomical right ear cup (+X), and correct the slight head yaw with a gradual transition through the neck.
4. Compare the hands, cape edge, visor and crest again after simplification. INF02's first 14,500-triangle attempt exceeded the 12k ceiling. Rebuild from the corrected high mesh to avoid accumulating simplification errors. Weld near-duplicates at 0.000015 m, triangulate, then use Collapse Decimate with a target ratio of `11800 / source_triangles`. Check the actual result. INF02 went from 701,784 to **11,798 triangles**, with zero nonmanifold edges or zero-area faces in the Blender check.

#### Transfer the detail

- On the final low mesh, Smart UV Project used a 63-degree angle and 0.003 island margin. Inspect islands and thin features before committing to a bake.
- Bake selected high to active low in Cycles on HIP. INF02 used 4096 px, 11 mm cage extrusion, 27 mm maximum ray distance, 10 px EXTEND margin and denoising off. These distances depend on scale. Check for rays crossing from fingers to thighs or from cape to armor.
- Transfer base color, packed ORM and visor emission with emission passes. Bake normals in tangent space. Restore the source material after each job. Keep base color and emission in sRGB, normals and ORM in Non-Color. ORM channels are red for occlusion, green for roughness and blue for metallic.
- Keep the 4K masters. Pack 2048 px runtime maps and inspect the result under consistent lighting. INF02 used normal strength 0.65 and emission strength 2.8. If geometry changes, rebuild and rebake before export.

#### Prevent a hand from pulling the thigh

A resting pose hid the worst weighting error. In a stride, a finger stretched toward the leg. The fix was to classify vertices by **connected surface paths** before smoothing weights.

1. Place joints from the fitted mesh. Use a root, lower and upper torso, head, three bones per limb and a `Cape → CapeTip` chain parented to the upper torso. This gives 18 bones including the root. Fit the cloth chain along the actual drape.
2. Seed torso, arms, legs and cloth away from contact zones. Build a vertex graph with edge lengths in metres. Use multi-source Dijkstra distance per region. Where surfaces fuse, temporarily restrict the graph below a measured height and identify the connected component containing each hand, leg or cape tip. This changes labels without cutting the mesh. Re-measure for every asset.
3. INF02 used a 45 mm transition across competing surface distances. Blend across each joint with a smooth ramp, then relax weights over connected edges four times. Drop influences under 0.015, retain the strongest four, and normalize. Check for unweighted vertices and nonfinite values.
4. Test the **evaluated** mesh. In the INF02 stress pose the thighs swung in opposite directions by 23 degrees, the upper arms by 16 degrees and both elbows flexed 26 degrees. Compare each edge's posed length with its rest length. Inspect the worst edges in the viewport. Restore the rest pose after testing.

| Same stride test | Initial weights | Corrected weights |
| --- | ---: | ---: |
| Edges lengthening by more than 20 mm | 72 | 4 |
| Largest length increase | 122 mm | 24 mm |

The remaining outliers were near the hip. These measurements describe one pose. Check foot slide, cloth intersections and deformation across the full action range separately.

#### Delivery and engine proof

- Staged LODs measured 11,798 / 5,900 / 2,450 / 670 triangles. The last was a rigid hull proxy with approximate UVs. LODs and collision proxies stayed local. Inspect silhouette and texture changes at the intended viewing distances.
- The animated GLB had 12 prototype clips. For Walk, Run, Crouch, Land and Death, sample the evaluated minimum vertex Z each integer frame and offset the root vertically to correct floor penetration or hovering. Preserve intentional airtime. This checks ground height only.
- The Roblox upload used the **rig-only GLB**. Missions Edit showed one MeshPart, 18 bones and a 6.1-stud preview. Head and forearm transforms were tested and reset. In-game animation playback and gameplay integration remain unverified.
- A gray import had an invalid emissive mask URI ending in asset ID 6. Inspect Studio's console and every map, including emission, before blaming the color bake. A replacement mask alone did not restore PBR. The visible preview used the base-color TextureID, with SurfaceAppearance retained separately for diagnosis. Verify the actual viewport and Play client before accepting materials.
- Local working files live under `gf-art-build/blender/inf02/` on the art workstation. See `HANDOFF.md`, `lod0.py`, `bake4k.py`, `refine.py`, `reweight.py`, `pose_check.py` and `ground.py`. These are session-specific records. The delivery .blend is a whole-session copy. Use the isolated GLB for handoff.

## 5. Units, axes, export contract
- Author in metres, Z up, character faces +Y, character RIGHT is +X, sole of the foot at z=0, native names (no L/R mirror).
- Single-model glTF imports (IS_Synth, AS_Synth, ASR rifle) arrive in Studio at 1 stud per metre (trooper about 1.9 tall; `ScaleTo(3.2)` about 6.2 studs). Observed: Blender +Y front becomes the part's **+Z** in Studio (the trooper's visor sits at +Z of the head), and Blender Z up stays up.
- Legacy hero/elite pipelines differ (stud scale in script `S = 4.0 * variant_scale * HS`; Roblox import rotates 180 deg about Y; hero rigs face -Z). Never copy scale constants between pipelines.
- Weapons: muzzle +Y, up +Z, bbox centred on the origin (section 8).
- Never rename bones after skinning (auto-renamed vertex groups caused an L/R swap). No `.001` suffixes in exported names. Never runtime-scale a rig in Roblox; scale in Blender and re-export. Rigid skinning: one vertex group per mesh + Armature modifier.
- Roblox: textures to 4096 but 256/512/1024 recommended; one material per MeshPart; single UV set; plain-colour GLB materials import as grey plastic (use SurfaceAppearance maps).

## 6. Upload recipe (works; Open Cloud)
`open_cloud_invoke` (needs a connected `studio_id`; the parameter is `endpoint`):
- POST `/assets/v1/assets`, `body={"request":{"assetType":"Model","displayName":...,"description":...,"creationContext":{"creator":{"userId":"<owner id>"}}}}`, `files=[{"name":"fileContent","path":<GLB inside an approved dir, e.g. blender\out>}]`, `scopes=["asset:read","asset:write"]`.
- Poll GET `/assets/v1/operations/{id}` every 20-30 s until `done:true`; read `assetId` and `moderationState` (must be Approved) from the response.
- Cap 20 MB per file. Approved dirs so far: `out`, `out_kit`, `out_hero`, `out_jungle` (copy GLBs there if a path is refused).
- Dedupe-grey: Roblox dedupes identical image bytes to the same asset id; if a rig renders flat grey while data looks right, nudge ~150 pixels by +1 in the BC (and N) images, re-upload, swap the new SurfaceAppearances on.
- Asset ids: IS_Synth 140436155037057, AS_Synth_v1 122749815643960, ASR_Rifle_v2 86984770800119 (v1 99480843305501 had the wrong axis, ignore). Hero ids live in `tools/art/hero/asset_manifest.csv`.

## 7. Studio import and fitting
- `execute_luau` needs `datamodel_type:"Edit"` and returns nil: `print` and read with `get_console_output`. `script_grep` takes `query`. `insert_asset` takes `assetId`. `screen_capture` needs `capture_id` (the render looks upside-down; the figure is upright).
- Rig template: `ServerStorage.IS_Synth_Import` (both Edit DMs). Each rig MeshPart has a `Motor6D` and a SurfaceAppearance. **The Motor6D is a child of Part1**, so replacing a part deletes its joint: create a new Motor6D (Part0, C0 from the old joint, new C1) and set the new part's CFrame = `Part0.CFrame * C0 * C1:Inverse()` yourself (Edit mode does not apply joints). Parts cloned out of an asset carry a `PackageLink`: destroy it. **Unlink `PackageLink` on rig templates before editing inside them**, otherwise Studio shows the modifying-packages warning.
- Before removing a part, `script_grep` for its name. Runtime code that depends on weapon parts: `VFX` finds `Rifle` and uses `Size.Z` and `CFrame.LookVector` for the muzzle; `EnemyAnimClient` carries arms as a rigid rifle-ready bind ("RifleGrip on HandR").
- Edits made through MCP are unsaved until `save_place` (post "saving at HHMMZ" first) and not live until the owner publishes.
- Known harmless console noise in Missions: TexturePack upload warnings ("Referenced Asset 3/20 is NOT found").

## 8. Weapons (assault rifle, 2026-12-12)
- **Contract:** muzzle +Y, up +Z, bbox centred on the origin, about 0.8 m long. After export, read the GLB accessor min/max: the long axis must be glTF Z so it lands on part-local **Z** in Studio. v1 shipped long-on-X (Size 0.80 x 0.30 x 0.10) and had to be rebuilt as v2 (Size 0.10 x 0.30 x 0.80). Check before uploading.
- Pipeline: reference image -> Pixal3D + TRELLIS 2 (31 MB, 388k faces) -> collapse decimate to 2.6k tris, scale to 0.8 m, single BC/ORM/normal material (red strip baked into the base colour; no Glow_Rifle) -> export selection only, `export_yup`, apply modifiers.
- Studio fit (placed by eye, unverified under animation): rifle centre = right hand + (-0.03, 0.10, 0.18) in the joint frame (trooper faces +Z), C0 copied from the old joint `(-0.0024, 0.0038, 0.0337)`. The left-hand foregrip position is unchecked. Old Rifle/Magazine/Glow_Rifle parts removed from the three live rigs; backups under `GF_Backup` untouched.
- If a separate emissive is wanted later: split a `Glow_Rifle` part (the installer only handles `Glow_Head`, `Glow_UpperTorso`, `Glow_Rifle`).

## 9. Verification habit
- After every bake: tri count and height from script output; render front, 3/4, back/side with a small `look`.
- After every export: read accessor bounds; confirm file size under the cap.
- After every upload: operation `Approved` before installing.
- After every install: measure bounds in Studio, screenshot from the side and 3/4, then check in Play on the client (`PreloadAsync` Success does NOT prove a texture renders).
- Compare like with like: ortho crops for widths, perspective only for shape; do not use a whole-image colour mean as a target; mask references by brightness AND check by eye. Look at the reference before saying it cannot be seen (it was once on the Desktop).
- Measure clips in mm, not "looks fine": penetration by ray-parity + `BVHTree.find_nearest` (report mean push direction), planted-foot slide in m, min z per action. Targets: rifle/shield vs body <= 5 mm in every action, slide 0.0 m, min z >= 0.
- Concurrent agents commit to the same repo: `git pull --rebase` before assuming your commit is the tip.

## 10. Known pitfalls
- A brief reference silhouette threshold picks up glowing backdrops; mask carefully.
- Albedo reads more saturated in Roblox than Blender; the bake multiplies albedo by `1.18*(0.78+0.22*AO)`, so compare rendered crops, not hex values. Normal strength 0.55 looks right, 1.4+ looks like stucco.
- Bake after a QA cleanup fails with "No valid selected objects" if the source collection is hidden/excluded: restore `hide_viewport/hide_render=False` and layer exclude off first.
- Do not leave `.001` suffixes (strip with `re.sub(r"\.\d+$","",name)`); duplicates collide in the bake.
- Misreading orders: "give every troop the X" meant the weapon, not the model; ask only if truly ambiguous, and keep replies short, the owner has no patience for questions when the intent is findable.

## 11. GPU baking on the owner's AMD card (RX 7700 HIP, Blender 5.3)
```python
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'HIP'
prefs.refresh_devices() if hasattr(prefs, 'refresh_devices') else prefs.get_devices()
for d in prefs.devices: d.use = (d.type == 'HIP')
bpy.context.scene.cycles.device = 'GPU'   # try/except -> 'CPU' on HIP error
```
- Measured 3.7x faster than CPU on a plain Cycles render (2.2 s vs 8.1 s). About 50 s per unit at 2048 with 192 AO samples; data maps need 1-4 samples and `use_denoising = False`. `margin_type='EXTEND'`, margin 8-16 px.
- `prefs.use_hiprt` was True. HIP-RT claims (HIP SDK 6.4+, ROCm advice) come from forum/release notes and are unbenchmarked here. An earlier 10+ minute hang occurred inside a bake script run through MCP and was not reproduced: run benches from a `bpy.app.timer`, log to a file, never in a scene with unsaved work.
- UNVERIFIED: Roblox may downscale textures above 1024; compare 1024 vs 2048 in Studio before assuming.

## 12. Live-Blender rigging and audit lessons (ASC4)
Scripts: `blender\asc3\` (`asc4_variants.py`, `asc4_synth.py`, `asc4_machines.py`, `asc4_machinerig.py`, `asc4_audit.py`, `asc4_bake.py`, `asc3_bake.py`, `asc4_shot.py`), outputs `blender\out_asc3\`, report `blender\asc3\ASC4_REPORT.md`.
- Actions are `<Label>4_{Idle,Walk,HitReact,Death}` on rig `<Label>4_Rig`; use the `4_` names (legacy actions still exist). Unbaked collection `ASC4_<Label>`, baked `ASC3B_<Label>4` (hidden).
- Humanoid limb bones run joint-to-joint in the y-z plane (local X = world X), so `rotation_euler.x` is the swing. Walk = foot-locked two-bone IK with the pelvis dropped; widening leg splay does not break it. Quadruped/walker use a `Quad` class with diagonal gait; a Drone is a single VisualRoot bone. Shield-bearers need a shorter stride (`SHIELD_WALK`).
- ASC4 state (honest): 11 units rigged with 4 actions; commit `fe4a13a` rebaked eight humanoids unaudited; open defects (Exo rifle vs pelvis 26 mm in Death, Shield slab vs lower leg 14.6 mm at bind); no Studio proof. Do not resume ASC4 art without owner say-so. Cause of the rework: batch rebuilds with no early engine proof (owner, 2026-12-10).

## 13. Legacy pipelines (historical; read their own handoff docs before touching)
- **Hero/elite (Rifleman/Scout/Marksman/Heavy/Officer, Spectre/Revenant):** `run_variant.py` with `VARIANT` -> `gen_hero_v12.py` -> `hero_uv.py` -> `hero_bake.py` -> `hero_export.py` -> `out_hero\Hero_Ascendancy_<V>_v12.glb` (filename says v12, geometry is v14 R15-fit; heights player 5.68, troops 6.1-7.0, elites 7.2-8.1 studs; 4-6.5k tris). `gen_hero_v12.py` is re-read on every run. Do not run `make_v12.py`. Installer: `tools/art/hero/make_install.sh <assetId> Hero_Asc_<Name> <name>_data.luau "<artSource>"` in the Edit DM with Play stopped; asset ids in `asset_manifest.csv`. Game contract: joints RootJoint, Waist, Neck, ShoulderL/R, ElbowL/R, WristL/R, HipL/R, KneeL/R, AnkleL/R drive `EnemyAnimClient`; weak point is the Head; rigs carry `GF_HeroBaked`; `EnemyService.HERO_TEMPLATE` maps role -> template. Those templates now live in `ServerStorage.GF_Backup.OldEnemyRigs`.
- **ASC2 troopers:** `asc2_gen.py` + `asc2_pipe.py` (K = 3.21 studs/m, R15 names plus TabardF/B, Cape, Glow_*, Rifle; keep hull bevel `segments=1`). Was headless: forbidden now; run in the live session if ever needed.
- **Environment/kit:** `gen_jungle.py` -> `out_jungle\*.glb` -> `InsertService:LoadAsset` into `ServerStorage.GF.Art`; rocks need Hull collision; kit pieces have bottom-centre pivots and are never reskinned; OutpostService measures pieces at runtime. Xbox One budget: about 6M veg tris total, 2.3M within 400 studs. Biome suites: 63 species headless-built under `blender\` (not yet uploaded). Other generators (`build_bastion*.py`, `cb_*.py`, `gen_dropship*.py`, `rx47_*.py`) have their own handoff docs.

## 14. State (2026-12-12; re-check the bus and `git log` before relying on it)
- IS_Synth and AS_Synth_v1 uploaded and import-proven; ASR_Rifle_v2 fitted on `ServerStorage.IS_Synth_Import` in both open Edit DMs and on Missions `Workspace.IS_Synth_View`; **unsaved**, PackageLink unlinked. Not wired into EnemyService.
- Open Blender file may be `synth_reconstruction\troopv5.blend` with scene `AS_RifleScene` (rifle work, unsaved); the AS_ rig checkpoint is `blender\assault\as_02_rigged.blend`.
