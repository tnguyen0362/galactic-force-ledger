# Blender best practices for Galactic Force (Phase 15 art)

Written by claude after the hero/jungle/kit passes; reworked 2026-12-01 after the v14 hero refit, the elite pass and the ASC2 trooper work.
Read this before driving Blender. Previous version: `BLENDER_BEST_PRACTICES.pre_2026-12-01.md`.
Scripts: `C:\Users\tnguy\gf-art-build\blender\` (untracked; repo copies under `galactic-force\tools\art\hero\blender\` and `galactic-force\gf-art-build\blender\`).
Section map: 1 drivers/claims, 2 MCP behaviour, 3 units/orientation, 4 hero + elite pipeline, 5 ASC2 troopers, 6 environment/kit, 7 verification, 8 pitfalls, 9 state.

## 1. Who drives Blender, and how to claim it
- The live Blender session is the owner's own window, shared over MCP. Two kinds of work exist; claim each on the bus
  (`C:\Users\tnguy\devin-comms\claims.md`) under its own resource name, and post a released line when done:
  - `blender (live session)`: anything through `mcp__blender__*`. Keep it view-only unless told otherwise: import a GLB into a NEW collection,
    hide others at the layer-collection level (never delete the owner's objects), frame the view, log it on `messages.log`.
  - `blender (headless ...)` (e.g. `headless asc2 rebuild`, `headless, new files only`): separate `blender.exe -b` processes that only write files.
    They do not touch the live session or Studio, so they can run while someone else holds the live session.
- Only ONE agent drives the live session at a time. Re-read `claims.md` and `messages.log` first; the newest line per resource wins.
- Never `save` over the working .blend. Snapshot with `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)` into `hero_wip\`.
- Do not clear the scene. Generators rebuild their own collections; other collections (e.g. `HERO8_SRC`) must stay visible because bakes read them.
- NEVER `taskkill /IM blender.exe`: it kills the owner's live Blender along with your job. Wait for a stray headless job to finish, or kill it by PID.
- Headless parallelism: at most 3 Blender chains at once (5 crashed the bash tool with Win32 error 1450).

## 2. MCP call behaviour (the things that cost hours)
- `execute_blender_code` times out around 120-180 s but **the code keeps running in Blender**. A bake is 1-3 min, so bake calls get "moved to background".
  Do NOT retry: poll the output file's mtime (`ls -la --time-style=+%H:%M out_hero/*.glb`). A retry runs the bake twice and corrupts the chain.
- Each `exec` has its own namespace. Re-load images from `bpy.data.images` and re-import helpers in every call.
- Look shader nodes up by **type** (`n.type == "BSDF_PRINCIPLED"`), never by name. Read enum identifiers instead of hardcoding them.
- Material colour goes on the node input, not `material.diffuse_color`.
- Use `mcp__blender__look` with a small `max_size`; images stay in context.
- A long chain is fragile: if the Blender call dies the chain stops silently. Check mtimes every few minutes and resume with the next variant.
- OWNER RULE (2026-12-01): do NOT run headless Blender (`blender.exe -b`). Work in the owner's live Blender through the MCP so the owner can see it. For long jobs, run them in the live session in chunks and poll output mtimes. Section 5 is historical only.

## 3. Units, orientation, export contract
- Author in metres, Z up, character faces +Y, character RIGHT is +X (native names, no L/R mirror).
- Export scale converts metres to studs. It differs per pipeline, so never copy a constant between them:
  - hero/elite (`run_variant.py`): `S = 4.0 * variant_scale * HS`; `HS` is the global height scale in `gen_hero_v12.py` (0.807 since v14). v8 used 3.57.
  - ASC2 troopers: `K = 3.21` studs/m inside `asc2_gen.py` / `asc2_pipe.py`; the GLBs are already in studs.
  - Manifest/bone coords are `(x, z, -y)`.
- Roblox import rotates the model 180 deg about Y; the hero installer fixes it with `CFrame.new(center) * Angles(0, pi, 0)`. Hero rigs face -Z and are NOT pivoted again in EnemyService.
- Kit pieces: bottom-centre pivot, never reskinned in Studio (reskin strips the baked palette). Jungle tint is a Color multiplier only.
- Renaming a bone auto-renames vertex groups: this caused an L/R swap once. Never rename bones after skinning.
- Do not leave `.001` suffixes: the installer strips `%.%d+$` but duplicates still collide in the bake.
- Never runtime-scale a hero rig in Roblox (joints and hold data drift). Scale in Blender, re-export, re-install.
- R15 is 15 parts. Extra joints (ball joints, pauldrons) are visual only unless a runtime driver moves them.

## 4. Hero and elite pipeline (Rifleman/Scout/Marksman/Heavy/Officer, Spectre/Revenant)
- Driver: set `VARIANT`, then `exec(open(run_variant.py).read())`, one variant per call.
  Chain: `gen_hero_v12.py` -> `hero_uv.py` -> `hero_bake.py` (albedo/ao/rough/height/mask/metal, `composite(0.55)`) -> `hero_export.py`.
  Writes `out_hero\Hero_Ascendancy_<V>_v12.glb` (the filename still says "v12" although the geometry is v14) and `galactic-force\tools\art\hero\<v>_data.luau`.
  Elites add `elite_parts.py` (head/torso per role plus per-division palette `ELITE_SPEC`, merged into the bake spec by `run_variant.py`).
- Current bodies are the v14 R15-fit pass: limb widths match R15 stud widths (`WT/WUA/WFA/WH/WL/RF`, the `FIT` dict, global `HS`).
  Heights (studs): player 5.68, regular troops 6.1-7.0, elites about 7.2-8.1. Pre-fit backups: `gen_hero_v12.pre_r15fit.py`, `.pre_r15width.py`, `.pre_headscale.py`.
- Normal strength 0.55 looks right; 1.4+ looks like stucco.
- `gen_hero_v12.py` is re-read on EVERY run. Editing it mid-chain gives mixed versions across variants: finish the chain, then re-bake any variant that ran before the edit.
- Do NOT run `make_v12.py` (it overwrites heads). Heads are scaled per head function through `k` passed to `_finish`.
- Budget: about 4-6.5k tris per regular hero, elites about 6.7k; the head is the largest piece (1.2-1.5k). Detail comes from the atlas, not triangles.
- Upload: `open_cloud_invoke` POST `/assets/v1/assets` (Model, creator userId in the request), file under an approved dir, then poll `/assets/v1/operations/{id}` until Approved.
  Approved dirs so far: `out`, `out_kit`, `out_hero`, `out_jungle`. `out_asc2` has never been uploaded from; if the tool refuses it, copy the GLBs into `out_hero`.
- Install: `tools/art/hero/make_install.sh <assetId> Hero_Asc_<Name> <name>_data.luau "<artSource>"`, run in the Edit DM with Play stopped and a Studio claim, then
  measure bounds of `ServerStorage.GF.Art.Hero_Asc_*`. Asset ids live in `tools/art/hero/asset_manifest.csv`; the newest row per name wins, older ids are superseded.
- Game contract (do not break): joint names RootJoint, Waist, Neck, ShoulderL/R, ElbowL/R, WristL/R, HipL/R, KneeL/R, AnkleL/R drive `EnemyAnimClient`;
  the weak point is the Head only; rigs carry attribute `GF_HeroBaked`; `EnemyService.HERO_TEMPLATE` maps role -> template.
- Bake pitfall: after any lineup/QA cleanup, `HERO8_SRC` must have collection `hide_viewport=False`, `hide_render=False` and layer exclude off, or `run_variant` fails
  ("No valid selected objects", "not enabled for rendering", "does not contain LowerTorso").

## 5. Headless ASC2 trooper pipeline (Rifleman/Vanguard/Marksman/Heavy/Commander/Archon)
Scripts `blender\asc2_gen.py` (geometry, palette slots suit/plate/trim/strap/skin/dark) + `asc2_pipe.py` (UV, bake, export). Repo copies: `galactic-force\gf-art-build\blender\asc2\`.
- Run: `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python script.py -- <args>`. Launch from bash as `( ... &)` and wait with an until-loop on the log; PowerShell Start-Job children die.
- Contract: metres, Z up, faces +Y, K=3.21. R15 15-part names (HumanoidRootPart, LowerTorso, UpperTorso, Head, L/R UpperArm/LowerArm/Hand, UpperLeg/LowerLeg/Foot) plus TabardF/B, Cape, Glow_*, Rifle.
  The installer only handles glow parts `Glow_Head`, `Glow_UpperTorso`, `Glow_Rifle` (`PARENT_OF_GLOW` in `install_asc2.tmpl.luau`), so emissive seams must live on those parts.
- Budget: body about 8-9k tris without the weapon. The `hull()` bevel is the usual culprit: 2 bevel segments took the Rifleman from 8.5k to 14.3k. Keep `segments=1`.
- Style (owner): no spikes or horns; not rounded "mannequin" domes. Angular layered chamfered plates, obsidian base, thin gold edge piping, deep (not pastel) purple,
  violet only in thin glow seams. Reference: `Downloads\The Ascendancy Forces Reference Board.png`.
- After every bake: read `BODY TOTAL` in `blender\out_asc2\bake_<Arch>.log`, render front/back/side/34 and compare to the board. Always `cd` to `blender\out_asc2` before polling:
  a stale copy of the logs in `gf-art-build\out_asc2` once triggered a false "done".
- Keep dated backups before large generator edits (`asc2_gen_v10b.py` etc.); a rounded rebuild (v11) was a wrong turn and was rolled back from the backup.
- Reinstall into Studio is its own job: `docs/ASC2_V9_REINSTALL.md` (needs Studio time, a claim, new uploads and a redone hold pass).

## 6. Environment and kit assets
- Jungle species come from `gen_jungle.py` (palette atlas, one builder per species) -> `out_jungle\*.glb` -> `InsertService:LoadAsset` into `ServerStorage.GF.Art`. Set `GF_PREVIEW=1` to preview.
- Rocks need Hull collision in Studio (set after import); canopy/mid use no collision.
- Base kit (`BASEKIT`) uses fixed module sizes; check the `gf-base-kit` notes before changing a module, because OutpostService measures pieces at runtime and rescales rings to close.
- Keep Xbox One class budgets in mind: about 6M veg tris total, 2.3M within 400 studs. Prefer instancing the same mesh over unique meshes.
- Other generators in the folder (`build_bastion*.py`, `cb_*.py`, `gen_dropship*.py`, `rx47_*.py`, `gen_human_ar01_codex.py`, ...) have their own handoff/report docs; read those, not this file, before touching them.

## 7. Verification habit
- After every bake: check tri count and height (studs) in the script output, then `look` or render a front and 3/4 view (and back/side for characters).
- After every upload: confirm the operation is `Approved` before installing.
- After every install: measure bounds in Studio, then look at it in Play (client-side clone is fine).
- Persistence: `save_place` only saves a Studio version, and only after posting a "saving at HHMMZ" notice on the bus (no wait needed). Nothing is live until the owner does File > Publish to Roblox.
- Verify textures in Play on the client: `ContentProvider:PreloadAsync` reporting Success does NOT prove a texture renders.

## 8. Known pitfalls
- Dedupe-grey: Roblox dedupes identical image bytes to the same asset id. If a rig renders flat grey (MeshPart base colour, SurfaceAppearance not applied) while data looks identical to a working rig,
  a bad image asset id is the cause. Nudge ~150 pixels by +1 in the BC (and N) images inside the GLB (see `*_v12p.glb` / `*_v12q.glb` in `out_hero`) so a fresh asset is minted, re-upload,
  then swap the new SurfaceAppearances onto the installed template parts. Perturb all of R, G and B of the RM image if metalness/roughness ids stay old.
- Elite albedo is near-black on purpose but reads too dark in daylight; a brighter re-bake with accent trim is likely.
- Albedo can read more saturated in Roblox than in Blender; the Roblox normal-map Y convention looked plausible but was never tested with raking light.
- Revenant lesson: a paint-only faceplate reads as a human face with sunglasses; use real stepped mask plates and slanted slit eyes.
- Concurrent agents commit to the same repo continuously: `git pull --rebase` before assuming your commit is the tip.

## 9. State (as of 2026-12-01; re-check the bus and `git log` before relying on it)
- Regular heroes (5) and elites (10) are baked at v14 R15-fit proportions and installed in the Missions Edit DM (unsaved until the owner publishes); the Lobby may still hold old elite templates.
- ASC2: all six exist as GLBs; only the Rifleman is at v12 (angular rework, 8,538 tris). The other five are v10. None are installed in Studio.
  Open Rifleman issues: small shards on the pauldron tops, flat lilac purple, glow seams not visible in renders, plain helmet, blocky lower body.
- The owner's live Blender currently shows collection `ASC2_V12` (v12 Rifleman); other collections are hidden at layer level, nothing saved.

## 10. GPU baking and rendering on the owner's AMD card (added 2026-12-09)
Hardware seen by live Blender 5.3: AMD Radeon RX 7700 (RDNA3) via HIP, plus Ryzen 7 8700F. No NVIDIA, so OPTIX/CUDA are not options.
Everything in 10.1 was verified in the live Blender session. Everything in 10.2 comes from public release notes and forum posts and is marked as such; test before relying on it.

### 10.1 Use the GPU (verified)
- `droidbody_bake.py` and earlier bake scripts forced CPU, so 2048 px bakes took ~60 s and the 180 s MCP timeout fired on multi-archetype runs. Switch to GPU:
  ```python
  prefs = bpy.context.preferences.addons['cycles'].preferences
  prefs.compute_device_type = 'HIP'
  prefs.refresh_devices() if hasattr(prefs, 'refresh_devices') else prefs.get_devices()
  for d in prefs.devices: d.use = (d.type == 'HIP')   # GPU only; leave the CPU out
  bpy.context.scene.cycles.device = 'GPU'
  ```
  Keep a try/except that falls back to `device = 'CPU'` if the bake raises a HIP error.
- `prefs.use_hiprt` exists in 5.3 and read `True` on this machine (hardware ray tracing on).
- Run bakes one archetype per MCP call and poll the output file mtimes; a timeout does not stop Blender (see section 2).

### 10.2 HIP-RT and ROCm optimizations (researched; not benchmarked here)
- HIP-RT status per Phoronix and the Blender release notes: stable in 5.0 but off by default, and on by default for AMD from 5.1. We run 5.3, so it should already be on.
- The updated HIP-RT code reportedly needs the AMD HIP SDK 6.4+ on Windows (ROCm 7.0+ on Linux). Older HIP runtimes fall back to the old code path, which Phoronix put at about 15 to 20% slower. Check the installed AMD driver and HIP SDK version if baking is slower than expected.
- Official ROCm GPU support lists have focused on RX 7900 cards on Linux. On Windows the HIP driver ships with the Adrenalin driver, and RDNA1+ is supported by Blender 5.0, so the RX 7700 works; just do not expect Linux ROCm advice to apply.
- 5.0.1 corrective notes list a crash with HIP-RT when the rocm-hip-devel dependency is missing (Linux), and a bug where Selected-to-Active baking with a cage fails in 5.0. If we move to high-to-low baking, test cage and extrusion on 5.3 first.
- Bake-specific tips that apply on any backend: use few samples for flat maps (normal, roughness, metalness need 1 to 4), higher only for AO/diffuse lighting; set `scene.cycles.use_denoising = False` for data maps; keep texture size at 1024 or 2048 and split large characters across 2 to 3 atlases rather than one oversized map; use `margin_type='EXTEND'` and 8 to 16 px margin.
- Caveat: no source I found documents HIP-specific baking speedups. The only dated baking item was a Blender 4.4 speedup for Selected-to-Active. Measure our own bake times before and after switching (CPU baseline: 14 s at 1024/4 samples, ~60 s at 2048/6 samples for the Rifleman body).

### 10.3 Roblox texture limits that affect bakes
- UNVERIFIED: Roblox may downscale uploaded textures above 1024 px; our 2048 Rifleman atlas looked soft in Studio. Test with a 1024 vs 2048 comparison before assuming.
- Plain-colour GLB materials import as grey plastic; recolour in Studio or use SurfaceAppearance maps (see section 3 and 8).


### 10.4 Measured GPU vs CPU (2026-12-09, RX 7700 HIP vs Ryzen 7 8700F)
Cycles, ico-sphere (subdiv 6) + plane + area light, 960x540, 128 samples, separate throwaway scene:
GPU 2.2 s (first and second run identical, kernels already cached), CPU 8.1 s -> **3.7x faster on GPU**.
Earlier 10+ minute hang was NOT reproduced on a plain render; it happened inside the droid bake script run through MCP
(cause unconfirmed - likely bake-specific, or kernel build on first use). Run benches/bakes from a bpy.app.timer so the
MCP call returns, log to a file, and never run them in a scene holding unsaved work.

### 10.5 Keeping the GPU busy (the "sawtooth" utilisation problem) - measured on ASC3 bakes, 2026-12
Symptom: GPU usage graph spikes and drops to ~0 between passes (sawtooth); compute only 11-40% during a bake. Cause: the bake is CPU-side-bound - fixed per-pass and per-object overhead (scene sync, BVH build, per-object bake setup, image save), not ray work.
What actually helped (numbers from `blender/asc3/PHASE6_AUDIT.md` Updates 3-4):
1. **Isolate the bake**: render-hide every other object/collection during the bake. 318-585 s (rising as bake copies accumulated) -> 161-172 s flat. Also fixes AO being occluded by unrelated meshes.
2. **Join meshes for the bake**: bake ONE joined throwaway copy per pass instead of N objects (~1.4 s/mesh overhead). Synth full unit 180 s -> ~54 s. Output differs <1/255 from per-mesh bakes. Real meshes untouched (`JOIN=True` in `asc3_bake.py`).
3. **Spend samples only where they pay**: ~22 s/pass is fixed overhead; slope is ~0.2 s/sample. Only AO benefits from more samples (AO_SAMPLES=64); albedo/roughness/normal are flat at 12 spp.
4. **Do not bother with** (measured no effect at 12 spp): Persistent Data (166 s vs 161), adaptive sampling off (163 s). HIP-RT is already on in 5.3.
5. **Remaining cost is CPU/IO**: composite + PNG save ~18 s and AO ~15 s per unit. Do not chase GPU settings further; batch units and keep the scene small (delete bake copies between units, keep triangle counts low).
Rules of thumb: fewer, bigger bake jobs beat many small ones; keep the scene lean; set `cycles.device='GPU'` + HIP only (CPU unticked) before each bake; run long jobs from a `bpy.app.timers` timer and log to a file (MCP calls time out ~120 s).
