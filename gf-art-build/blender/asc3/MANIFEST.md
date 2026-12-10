# ASCENDANCY v3 — Production Manifest (persistent)

Spec: `DESIGN_SPEC.md` (same folder). Owner goal: complete AAA enemy faction program (11 units)
for Galactic Force, Blender-authored, Roblox-delivered. This file is the durable state;
re-runs must re-verify, not trust, the claims below.

## Current checkpoint — v0.5 (2026-12-09, goal-loop continuations 14–22)

- Blender: `C:\Users\tnguy\gf-art-build\blender\out_asc3\asc3_v05.blend`.
  v04 preserved untouched (2,762,411 B); v01–v03 + machinerigs checkpoints alongside.
- **D8 fix deployed (v0.5)**: Prime flagship rear power block rebuilt as ceramic `plate` with
  pale `skin` top-cap/bottom-skirt plates + 2 proud `strap` cooling fins (generator `patch_v09.py`
  → `make_asc3.py` → regenerated `asc3_gen.py`; v04 generator backed up as `asc3_gen_v04.py.bak`).
  Prime-only rebuild (`asc3_rebuild_prime.py` on a v04 copy: strip → rebuild → +18.4 offset →
  scoped attachments/collision, counts restored 82/20), full audit (Prime LOD0 10,882 tris,
  still ≪ caps; other units unchanged), full 11-unit rebake (`ALLBAKEDONE`, 0 tracebacks;
  cumulative `asc3_bake_Walker.blend` 4,768,247 B). Textured Prime front+rear proofs
  re-verified visually; lineup/battlefield renders regenerated from new cumulative.
  Prime data luau regenerated; mobile 1024 rerun (33 files).
- v0.4 geometry batch (in generator `asc3_gen.py`, reproducible via `make_asc3.py`):
  `legw` thickening (Assault 1.12, Exo 1.30, Prime 1.50 — resolves v0.3 slender-leg residual);
  machine shin-guard alignment (`_ry/_rx = atan2` knee/hip direction, Walker+Hound);
  Prime front tabard shortened (`.55 if A=="Prime" else .22`); full roster rebuilt + GLBs re-exported.
- Machine rigs (`asc3_machinerig.py`): Hound 14 bones (`Hound_Idle/Walk`), War Walker 15 bones
  (`Walker_Idle/Walk`), Surveillance Drone 2 bones (`Drone_Hover/Drone_Scan`); rigid whole-part
  groups; Hound/Walker gaits visually verified. Generator dispatch fixed so humanoid `build_rig`
  never runs on machines.
- Texture batch (`asc3_bake_run.py` task `b8723c982`): **COMPLETE 11/11** — `ALLBAKEDONE`,
  0 tracebacks (finished 21:36 PST). Per unit: 2048 BC/N/RM in `out_asc3/tex/`
  (`GF_Asc3_<Arch>_*.png`) + `ASC3_<Arch>_textured.glb` + `asc3_bake_<Arch>.blend`;
  cumulative `asc3_bake_Walker.blend` holds all ASC3B_ bake copies (205 meshes) + 33 atlas images.
  AO-lift composite `bc = alb*1.18*(0.78+0.22*ao)` (AO median ~0.416 crushed ivory pre-fix).
  Textured proofs **all 11 visually verified** (`out_asc3/texproof_<Arch>.png`: Synth, Assault,
  Infiltrator, Support, Shield, Exo, Officer, Prime, Hound, Drone, Walker). Mobile 1024 variants:
  33 files in `out_asc3/tex1024/` (`asc3_mobile.py`).
- Faction lineup (textured): `out_asc3/lineup_textured.png` (2560×1100, all 11 front, consistent
  scale) rendered by `asc3_present.py` v2 from ASC3B bake copies in `asc3_bake_Walker.blend`
  (Eevee + studio lights). Lesson: v1 rendered v04 source meshes — they carry **no UV layer**
  (UV staging lives on bake copies), so RT textures sampled one texel (near-black/pale flats);
  v2 renders the bake copies directly. Walker overlaps Exo/Shield in the lineup arrangement
  (pre-existing offsets) — readable, minor.
- Rear QA (`asc3_renderproof_rear.py`, az 215°/el 12° on per-arch bake blends): rear proofs
  generated for all 11 (`texproof_<Arch>_rear.png`) + Walker low-front underside
  (`texproof_Walker_under.png`). **All 11 rears visually inspected**: Support/Officer/Prime +
  Walker-under individually; Synth/Assault/Infiltrator/Shield/Exo/Hound/Drone/Walker-rear via
  `rear_contact.png` contact sheet. Findings: Synth/Assault/Shield ceramic back plates + red tabs
  read; Infiltrator red mantle-fin reads; Exo back slab with 3 red glow slots reads intentional;
  Hound dorsal housing + Drone tail/rotors + Walker rear chassis/exhausts textured correctly;
  Officer red mantle reads well; Support rear pack reads (side plain dark slab — acceptable);
  Walker underside dark belly textured (feet small/black = known residual). One defect: **D8**.
- Side QA (`asc3_renderproof_rear.py` az 90°, solo mode hiding all source `ASC3_*` + other
  `ASC3B_*`): side profiles generated AND viewed for all 11 (`texproof_<Arch>_side.png`,
  `side_contact.png`). Profiles read clean (visor recess, aim pose, Support pack slots, Officer
  mantle, Hound predatory profile). Shield is thin edge-on (expected). Lesson: bake blends are
  cumulative full-scene files — side views down the X lineup axis need solo hiding or neighbours
  (source meshes, plain materials) occlude the frame.
- LOD comparison (`asc3_renderlod.py` on v04, Synth + War Walker L0–L3, `lod_contact.png`):
  LOD0–LOD2 retain silhouette/identity convincingly. **LOD3 decimation spikes** (0.06 ratio on
  hard-surface shells produces shard artifacts; silhouette still readable at distance) — see D9.
  Lesson: audit hid LOD objects per-object (`hide_render`+`hide_viewport`); collection toggling
  alone renders empty LOD frames — unhide objects too.
- Battlefield group scene (`asc3_battlefield.py` on bake_Walker blend): formation of textured
  ASC3B copies (Walker rear-center, Prime/Exo flanks, infantry wedge, Shield forward, Hound left
  flank, Drone overhead) on ground plane + sun; saved `out_asc3/asc3_battlefield.blend`, rendered
  `battlefield.png` (2560×1440, viewed ✓). From the chosen front-right camera the Hound is largely
  occluded behind Exo and the Officer partly behind Walker legs; ground is a plain studio field
  (no terrain dressing) — presentation-grade, not an environment mockup.
- Close-up + top QA (`asc3_renderclose.py`, solo mode): generated AND viewed for all 11
  (`texproof_<Arch>_close.png` / `_top.png`, `close_contact.png`, `top_contact.png`; 56 proof
  PNGs total in out_asc3). Close-ups confirm recessed visors, chest segmentation, rifle detail,
  Shield emblem/glow bar, Officer/Prime T-visors; armor surface variation is subtle at close
  range (mild tile-like normal pattern on legs — acceptable). Prime close framing is looser
  (distance scales with full height). Top views legible for all (Drone 4-rotor planform clear;
  Walker dorsal deck plain — minor). Total proof coverage per unit now: front 3/4, rear 3/4,
  side, close, top (+Walker underside/front-low).
- v0.3 geometry batch: proportional **lift system** (hip/torso/head raise, legs stretch hip→knee,
  feet grounded) — heights measured: Synth 1.90 m = H; Assault 2.02 (1.06H); Infiltrator 1.83 (.96H);
  Support 1.97 (1.04H); Shield 1.97 (1.04H) + left-arm shield-grip solve; Exo 2.81 (1.48H);
  Officer 2.08 (1.09H); Prime 3.87 (2.04H). Visor glow recessed; back comms module ceramic;
  Synth emblem scaled up. First v0.3 render caught arms double-lifted (built from lifted joints +
  translate) — fixed (translate list now torso/head/shield only) and rebuilt.
  Prime legs read slender/slab-like at 2H (radii unchanged) — thickening pass owed (minor).
- Texture pipeline (`asc3_bake.py`, headless via `asc3_bake_run.py` + bg_run):
  Synth proof baked 2048² BC/N/RM in `out_asc3/tex/` (GF_Asc3_Synth_*). Findings: 5.3 multi-object
  UV ops are per-object only → per-object unwrap + skyline packer (rotation allowed) in uv_stage;
  ceramic SPEC corrected (plate metal .05/rough .48 — hero defaults had metal .35 darkening renders);
  bake copies carry own ASC3B_* materials (source ASC3_* untouched); runtime material ASC3_RT_<arch>
  (BC + RM(G=rough,B=metal) + N) + textured GLB proof. Synth skyline rebake in progress at turn-2 end.
- Generator (reproducible): `asc3_gen.py` ← `make_asc3.py` transforms asc2_gen (patches v02–v06
  applied in maker). Finish: `asc3_finish.py`. LOD/export/audit: `asc3_audit_export.py`.
  All mirrored to `galactic-force/gf-art-build/blender/asc3/`; canonical copies live in
  `C:\Users\tnguy\gf-art-build\blender\asc3\` (the pipeline's B= path).
- **Blender docs check (owner instruction, 2026-12-09)**: before future bake/API changes, consult
  the Blender manual Markdown on GitHub (`render/cycles/baking.md` — official source
  `projects.blender.org/blender/blender-manual`, GitHub mirror `wlk-r-dev/blender-manual-4.5`)
  and the 5.3 API (`BakeSettings`). Verified: our bake path (UV + active Image Texture target,
  Cycles render samples, margin) matches current docs; 5.3 notes — `margin_type` default now
  `ADJACENT_FACES`, bake settings consolidated into BakeData (2025-08, PR #144984). Our bakes ran
  clean on the installed 5.3 build (0 tracebacks, 11/11 ×2 runs), so current property paths are valid.
- Outputs: `out_asc3\ASC3_<Unit>.glb` ×11 + `stats.json` + `lineup_v02.png`.
- Rebuild recipe (in Blender Python): clear objects/collections/actions, purge orphans →
  exec asc3_gen per ARCH (ARMS=aim; Shield ARMS=down; RIG=1) and per UNIT (Hound/Drone/Walker) →
  `setup_studio()` → exec `asc3_finish.py` → exec `asc3_audit_export.py` → render/save.

## Measured stats (v0.5, from out_asc3/stats.json; v0.4 → v0.5 only Prime changed)

| Unit | LOD0 | LOD1 (.45) | LOD2 (.18) | LOD3 (.06) | Bones | Actions | GLB |
|---|---:|---:|---:|---:|---:|---|---:|
| Synth Trooper | 9,192 | 4,118 | 1,640 | 549 | 20 | Idle/Walk/HitReact/Death | 762 KB |
| Assault Synth | 9,284 | 4,160 | 1,658 | 555 | 20 | 4 | 765 KB |
| Infiltrator | 9,276 | 4,154 | 1,656 | 557 | 20 | 4 | 775 KB |
| Support Synth | 10,128 | 4,535 | 1,804 | 610 | 20 | 4 | 827 KB |
| Shield Synth | 9,628 | 4,310 | 1,716 | 579 | 21 | 4 | 778 KB |
| Exo Sentinel | 10,276 | 4,602 | 1,832 | 620 | 20 | 4 | 829 KB |
| Synth Officer | 10,476 | 4,694 | 1,864 | 629 | 20 | 4 | 860 KB |
| Prime Automaton | 10,882 | 4,874 | 1,942 | 656 | 20 | 4 | 882 KB |
| Drone Hound | 2,444 | 1,088 | 426 | 142 | 14 | Hound_Idle/Walk | 240 KB |
| Surveillance Drone | 1,004 | 450 | 180 | 70 | 2 | Drone_Hover/Scan | 97 KB |
| War Walker | 3,088 | 1,378 | 540 | 174 | 15 | Walker_Idle/Walk | 305 KB |

All LOD0–LOD3 counts under goal §13 provisional budgets. Shared: 7 materials
(`ASC3_suit/plate/trim/strap/skin/dark/glow`), 82 attachment empties, 20 collision boxes
(wire, non-render). Humanoid heights (v0.3 lift, raw AABB): Synth 1.90 m = H; Infiltrator .96H,
Assault 1.06H, Support 1.04H, Shield 1.04H, Officer 1.09H, Exo 1.48H, Prime 2.04H.
Machines: Hound 1.19×1.73×1.11 m; Drone 1.21×1.08×0.55 m at zmin 1.26; Walker 3.42×5.33×4.71 m.
GLB re-import verified (Synth): 21 parts, 20-bone skin, exact tris. Roblox Studio import: **NOT verified**.

## Final audit numbers (v0.4, measured 2026-12-09)

- Faction triangle totals (all 11 units): LOD0 85,678 / LOD1 38,363 / LOD2 15,258 / LOD3 5,141.
  **All 44 per-unit LOD counts under goal §13 caps** (zero over-budget).
- Total LOD0 GLB bytes: 7,102,420 (~6.8 MiB). Textured GLBs ~9.8–10.4 MB each (2048 atlases embedded).
- Runtime bones total 192 across roster; Blender actions total 38 (8×4 humanoid, Hound/Walker 2 ea, Drone 2).
- Attachments 82, collision boxes 20 (`stats.json _meta`). Shared materials: 7 (`ASC3_*`).
- Texture memory (11 units × BC/N/RM): 2048² sets = 528 MiB raw RGBA8, ~704 MiB with mips,
  ~176 MiB if BC7-compressed (~¼); 1024² mobile sets = 132 MiB raw (+mips 176, BC7 ~44 MiB).
  PNG on-disk (11 units, 33 maps): 94.1 MiB @2048 / 26.4 MiB @1024. Textured GLBs total 99.0 MiB. Per-unit unique atlases (no sharing yet) —
  shared-atlas route is a B6 option, not yet implemented; do not claim texture sharing savings.
- NOT measured/verified: Roblox import, in-Studio scale/orientation, FPS/memory on Xbox One/mobile,
  SurfaceAppearance look, hold poses. No performance claim is made.

## Verified behaviour

- Humanoid rigs: rigid whole-part vertex groups on 20–21 bone armatures (JF joints, asc2 contract).
  Walk cycle visually inspected (frames 1/6/12/18/24): sagittal swing, knee flexion, no inversion.
- Close-up QA renders done: Synth (4-angle), Shield, Prime, Officer, Hound, Walker, lineup ×2.
- Chest-seam glow defect (asc2 vertical seam+gem+pec glow hulls) removed — v0.2 torsos clean.

## Defects / deviations (honest)

- D1 Proportions: **resolved in v0.3 lift + v0.4 `legw` thickening** (Assault 1.12 / Exo 1.30 /
  Prime 1.50). Residual: visual re-check of Prime/Exo legs after thickening still owed in final QA.
- D2 Textures: **resolved** — 11/11 atlases baked, proofs verified, mobile 1024 complete (33 files),
  textured lineup rendered. Residual: per-unit atlases unshared (see audit); LOD-level texture variants not made.
- D3 Machines: **rigged+animated in v0.4** (Hound/Walker gaits verified). Residual low detail:
  Hound brow/eye/neck, Walker small feet, Drone rotor discs — polish only if renders warrant.
- D4 Shield grip: left-arm solve landed v0.3; GRIPFIX holds not yet captured in Studio (B6).
- D5 Visor recessed v0.3; back module recoloured ceramic; emblem enlarged; Prime tabard shortened
  v0.4. Residual: Prime rifle same size class as trooper rifle (noted earlier, unaddressed).
- D6 Drone rotors thin discs + blade hints; 3 merged parts (rigid, acceptable for drone).
- D7 Object.bound_box stale across exec-rebuilds — raw-vertex AABB used (finish patched).
  GLB exporter "Armature must be parent" warning yet re-imports skinned correctly.
- D8 Prime rear back slab: **resolved in v0.5** (ceramic plate block + skin cap/skirt + strap
  cooling fins + kept glow strip; textured rear proof verified). See checkpoint for rebuild path.
- D9 **LOD3 decimation artifacts — dispositioned (keep decimated, constrain use)**. Experimented
  2026-12-09 (Synth): per-part convex hull = 2,660 tris (cap 800) ✗; voxel remesh 0.11 m = 1,376 tris
  (cap 800) + material-slot loss + melted thin parts (rifle/fingers) ✗; decimated 0.06 = 549 tris,
  spiky only under close inspection — at 7× framing distance (`lod3_distance_contact.png`) silhouette
  + red visor read cleanly. **Guidance: LOD2 is the practical far floor; LOD3 only at extreme
  distance.** A hand-retopologized LOD3 remains possible future work but is disproportionate for an
  extreme-distance tier (and the Roblox runtime route is part-assembly, LOD switching downstream/B6).

## Final acceptance audit (§21 criteria vs evidence, 2026-12-09)

Verdict up front: **Blender-side production program complete; acceptance NOT claimed.**
Item 12's Roblox half and in-engine QA (item 15) remain blocked on owner B6 decisions.

1. *All 11 finished production assets* — **Met (Blender-side)**: editable source `asc3_v05.blend`
   (+v01–v04 checkpoints), LOD0 GLB ×11, textured GLB ×11, 2048+1024 atlases ×11, rigs/actions,
   LOD1–3, collision/attachments, data luau ×11. Roblox runtime assets: **not yet created (B6)**.
2. *Distinctive silhouettes* — **Met**: textured lineup + side profiles viewed for all 11; roles
   distinguishable by silhouette alone (shield, Walker, Drone planform, Hound, mantles, packs).
3. *Coherent manufacturing identity* — **Met**: single generator (`asc2_gen → make_asc3 → asc3_gen`),
   shared 7 `ASC3_*` materials, shared component helpers, one palette/lighting/extraction pipeline.
4. *Plausible engineered mechanics* — **Met (visual)**: rigid whole-part construction, exposed
   joints/actuators, load paths on heavies/machines; judged from renders, not engineering sim.
5. *Hard-surface + convincing materials* — **Met**: baked BC/N/RM atlases, proofs viewed front/
   rear/side/close/top/under for all 11 (56 proof PNGs). Residual: surface variation subtle at
   close range; machines lower-detail (D3 residuals).
6. *Articulation without unacceptable clipping* — **Partially verified**: rigid whole-part
   weighting; humanoid walk + Hound/Walker gaits visually inspected (no inversion/interpenetration
   seen). Not exhaustively frame-checked for every action/unit.
7. *Animation actions exist + inspected* — **Partially verified**: 38 actions authored
   (8×4 humanoid, Hound/Walker 2, Drone 2); locomotion inspected visually; Idle/HitReact/Death/
   Hover/Scan authored but not all frame-by-frame inspected.
8. *Shared resources reduce duplication* — **Partially met**: shared materials/generator/rig
   contract; texture atlases are per-unit (99 MiB textured GLBs total) — shared-atlas route is a
   documented B6 option, **not** implemented; no sharing savings claimed.
9. *Aggressively optimized runtime costs* — **Measured, runtime unproven**: all 44 LOD counts
   under §13 caps; faction LOD0 85,678 tris/7.1 MB GLBs; texture memory accounted (2048² sets
   528 MiB raw / ~176 MiB BC7-est; 1024² mobile 132 MiB raw). No FPS/memory measured on any device.
10. *LODs preserve identity* — **Met for LOD0–2** (rendered comparisons); **LOD3 constrained**
    (decimation spikes at close range, clean at extreme distance — D9 disposition + LOD2-floor guidance).
11. *Collision + attachments prepared* — **Met**: 82 attachment empties, 20 simplified collision
    boxes (separate wire geometry), machine-readable `tools/art/hero/asc3_*_data.luau` ×11.
12. *Exports organized + validated where possible* — **Partially met**: GLB re-import verified
    (Synth, exact tris/skin); all textured GLBs header-validated (glTF v2). **Roblox Studio import
    NOT verified** — B6 blocked on owner decisions (scope/folder/consent). No import/FPS claim made.
13. *Editable source ecosystem preserved* — **Met**: v01–v05 blends, generator chain + patches
    v02–v09, all pipeline scripts mirrored to repo `gf-art-build/blender/asc3/`, stats_v04/v05.json.
14. *Statistics + limitations documented* — **Met**: this manifest (measured tables, audit numbers,
    defects D1–D9 dispositions, unverified list). Estimates labeled as estimates.
15. *Quality under ordinary gameplay conditions* — **Partially verified**: studio Eevee/Cycles
    renders only. Not tested under Roblox lighting/fog/distance/occlusion or on Xbox One/mobile.
    Silhouette redundancy (form+color+glow) is designed in but **not engine-verified**.

**Unverified (explicit)**: Roblox import + in-Studio scale/orientation/SurfaceAppearance/holds
(GRIPFIX), EnemyAnimClient compatibility from aim bind, LOD switching, FPS/memory on PC/Xbox One/
mobile, gameplay-distance readability in-engine. **Blocked on owner**: B6 upload decisions
(asset:write scope, approved folder, Model+Image creation consent, upload account) and the
bind-pose route (down-bind rebuild vs aim-bind hold capture) — decide at B6 start with Studio checks.

## Next batches (dependency-aware)

1. **B1 Textures**: DONE 11/11 (batch `b8723c982` `ALLBAKEDONE`, 0 tracebacks; proofs all verified; mobile 33/33).
2. **B2 Proportions**: DONE v0.3 lift + v0.4 legw. Heavy rifle for Prime/Exo still unaddressed.
3. **B3 Machine rigs/animation**: DONE v0.4 (`asc3_machinerig.py`), gaits verified. Residual polish: Walker feet, Hound brow/eye/neck, Drone rotors.
4. **B4 Shield grip**: arm solve DONE v0.3; Studio hold capture (GRIPFIX) pending B6.
5. **B5 Trooper polish**: DONE v0.3 (visor recess, ceramic back module, emblem up).
6. **B6 Runtime proof**: Roblox Studio import via MCP (part contract), LOD3, per-unit presentation renders.
   - Status 2026-12-09 (read-only probes): two Studio instances open (Missions 13785118418 +
     Playtest1, universe 10778576038, CreatorType.User creatorId=userId=1889759131).
     OpenCloud GET universe with asset:read/write scopes → 200 OK. Missions `GF.Art` holds live
     `Hero_Asc2_*` rigs (install target folder exists). `rbx-import-asset` skill loaded.
   - **Owner decisions required before any upload** (skill §0): confirm `asset:write` scope grant,
     approved upload folder in MCP Permissions, consent to create permanent Model assets +
     Image uploads for atlas maps (BC/N/RM per unit or one shared-atlas route), upload account.
   - Prepared: `tools/art/hero/asc3_<arch>_data.luau` ×11 (8 humanoid via `asc3_export_data.py`
     + Hound/Walker/Drone via `asc3_export_machine_data.py`, generated+verified on disk) +
     `install_asc3.tmpl.luau` (humanoid) and `install_asc3_machine.tmpl.luau` (generic pivot-tree
     machine assembler). GRIPFIX cleared pending Studio hold capture; ScaleTo 1.7.
   - Note: our GLBs are exported from AIM pose; asc2/EnemyAnimClient expects arms-down bind + Hold
     deltas. B6 must either export down-bind GLBs (ARMS=down rebuild) or capture holds from aim bind
     and adapt client expectations — decide at B6 start with Studio verification.
7. **B7 Faction presentation**: textured lineup DONE; front+rear+side+close+top proofs generated
   AND viewed for all 11 (+Walker underside); LOD0–3 comparison rendered+viewed (Synth/Walker);
   battlefield group scene rendered+viewed (`battlefield.png` + `asc3_battlefield.blend`) and a
   second front-left angle rendered+viewed (`battlefield2.png`: Hound visible right-flank, Prime
   foreground, Exo there occluded behind Walker — symmetric tradeoff). Still
   owed (polish): none outstanding Blender-side except optional polish; final acceptance audit
   written above (§21 — acceptance NOT claimed, B6 unverified). D8 resolved v0.5; D9 dispositioned (keep decimated LOD3, LOD2 floor).
