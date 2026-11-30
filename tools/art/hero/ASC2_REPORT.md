# Ascendancy infantry v2 — tech report

Rigs: `ServerStorage.GF.Art.Hero_Asc2_<Arch>` (Playtest1 and Missions Edit DMs, **unsaved**). Owner approved the swap: Missions `EnemyService.HERO_TEMPLATE` now points every def at `Hero_Asc2_*` (Spectre/Revenant/legacy ids mapped to the nearest archetype). Verified in Play: 44 live troopers, 0 old `Hero_Asc_*` rigs, no EnemyAnimClient errors. Owner must publish Missions.

| Arch | Asset ID | LOD0 tris | LOD1 (.5) | LOD2 (.2) | Cape |
|---|---|---|---|---|---|
| Rifleman | 71821585238951 | 9162 | 4648 | 1938 | no |
| Vanguard | 80814794318897 | 9136 | 4637 | 1933 | yes |
| Marksman | 71087069847168 | 10046 | 5098 | 2124 | yes |
| Heavy | 106221943602843 | 10342 | 5257 | 2204 | no |
| Commander | 105045976268301 | 10416 | 5277 | 2190 | yes |
| Archon | 117544559709725 | 10764 | 5449 | 2259 | yes |

All six: 18-19 PBR body parts (SurfaceAppearance), Neon glow parts, posDevSum 0.001, no missing parts/joints.

## Weapon hold
- Two-bone IK in Blender (`asc2_hold.py`) puts both hands on Grip1/Grip2. Result stored as `Hold` CFrame attributes on the shoulder/elbow Motor6Ds; `EnemyAnimClient.setJoint` composes `base * delta * hold`. `RifleGrip.C0` is overridden from `RifleDelta`.
- Verified in Studio on Rifleman: shouldered rifle, both hands on it (hands ~1.07 studs apart, matching Grip2 offset). The other five were installed from the same pipeline but not visually checked.
- Unverified: forearm roll, ~0.1 stud palm error.

## Cape / tabard (cheap)
3 rigid hinge Motor6Ds (TabardF, TabardB, Cape), one FK block in `heroPose` driven by hip angles, 3 CFrame writes/frame, no physics/cloth. `setJoint` is nil-safe for rigs without them (Rifleman, Heavy have no Cape part). **Hinge sign unverified in Studio.**

## Pipeline
`make_install_asc2.sh <Arch> <assetId>` -> `install_Hero_Asc2_<Arch>.luau`; or call `ServerStorage.GF_Asc2Installer(ASSET_ID, ARCH, DATA, HOLDALL)`. Clone the ModuleScript before `require` to avoid a stale cache.

## Not done
- LODs exist only as Blender collections `ASC2_LOD1/2` (rest-pose, decimated); not exported/uploaded or wired to a runtime LOD switch.
- Lineup render not made.
- Playtest (owner).

## Rifle-orientation fix (2026-11-29)
Bug: most troopers rested at the raw arms-down bind (C0 = base, `Hold` only applied once `heroPose` ran), so the rifle on HandR stuck out sideways (muzzle ~85-90 deg off, hands ~3.3 studs apart). Fix: every `Hero_Asc2_*` template now rests at `C0 = BaseC0 * Hold` (raw bind kept in attribute `BaseC0` on the 4 arm motors), and `EnemyAnimClient.indexJoints` uses `BaseC0` as `base`. Verified in Play: 24/24 rigs muzzle forward (yaw -15..-25 = designed bladed hold, pitch ~0), hands 0.8-1.5 studs apart. `GF_Asc2Installer` still needs the same bake for future installs. Unsaved in Missions Edit DM; owner must publish.

## Sliding troopers fix (2026-11-29)
Bug: ~40% of troopers had frozen legs (RootJoint never written) so they slid. Cause: `EnemyAnimClient` indexed joints once, when `HasRig` first appeared; the rig's Motor6Ds hadn't replicated yet, so `joints.RootJoint` was nil forever and every `setJoint` no-oped. Fix: state carries `nextIdx`; if `joints.RootJoint` is missing (or its motor is detached / rig swapped) the state is dropped and re-indexed (throttled 0.5s). Verified in Play: 42/42 rigs animating, 38/38 walkers with knee flexion (before: 13-17 of 30). Unsaved in Missions Edit DM; owner must publish.
