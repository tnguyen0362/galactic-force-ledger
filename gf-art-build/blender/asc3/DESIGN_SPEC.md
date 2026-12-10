# ASCENDANCY v3 — Faction Design & Production Specification

Persistent spec for the Ascendancy enemy faction (Galactic Force: Counteroffensive), derived from
`Ascendancy Automaton Enemy Forces.png` (1536×1024, sampled pixel-by-pixel 2026-12-09) adapted onto the
proven asc2 production pipeline (`gf-art-build/blender/asc2/asc2_gen.py` + `hero_lib` + RigBuilder contract).
This document is the authority when the reference sheet is ambiguous; deviations are recorded in MANIFEST.md.

## 1. Relationship to asc2 (v2, obsidian/bronze)

asc2's six archetypes are **live in-game** (44 troopers verified in Play, ASC2_REPORT.md). v3 does not
delete them; it is a new art direction + four new platforms built on the same part contract so
`EnemyAnimClient` / RigBuilder keep working unchanged.

| asc2 (v2) | asc3 (v3, this program) | Disposition |
|---|---|---|
| Rifleman | **01 Synth Trooper** | rebuilt: ivory/red recipe, same dims class |
| Vanguard | **02 Assault Synth** | rebuilt: heavier, red thigh panels, chest core |
| Marksman | — (no marksman in v3 roster) | retired in v3; closest = Infiltrator |
| Heavy | **06 Exo Sentinel** | rebuilt bigger/bulkier (not a scale-up) |
| Commander | **10 Synth Officer** | rebuilt: hood, T-visor, red mantle cape |
| Archon | **11 Prime Automaton** | rebuilt: mast antennas, I-visor, power pack |
| — | **03 Infiltrator** | new: slim, red cape, scout legs |
| — | **04 Support Synth** | new: tower backpack with vertical glow slit |
| — | **05 Shield Synth** | new: rigid shield part + glow strip |
| — | **07 Drone Hound** | new quadruped builder |
| — | **08 Surveillance Drone** | new aerial builder |
| — | **09 War Walker** | new heavy quadruped builder |

Identity note: the sheet's A-in-gear insignia is treated as the faction mark (owner-supplied reference).
Per goal §3, no third-party marks are reproduced; the emblem geometry is the asc2 lyre-prong emblem
recoloured, which predates this sheet in the repo.

## 2. Measured palette (from reference pixels)

| Material slot (asc3) | Albedo | Source pixel | Rough | Metal | Role |
|---|---|---|---|---|---|
| `plate` (ceramic) | `#CFC6BA` | ceramic swatch ≈ `#AFA29A` rendered | .48 | .05 | desaturated ivory ceramic-composite armour |
| `skin` (pale gray) | `#9A968E` | secondary armour | .52 | .35 | pale gray secondary plates |
| `strap` (gunmetal) | `#4A4A4E` | industrial swatch ≈ `#4C4B4B` | .42 | .75 | brushed/machined structure |
| `dark` (graphite) | `#232426` | undersuit ≈ `#212121` | .50 | .60 | graphite cladding, weapons |
| `suit` (undersuit) | `#17181A` | undersuit | .85 | .00 | matte flex joints |
| `trim` (Ascendancy red) | `#7C3333` | red swatch ≈ `#6E2F2F`, logo `#832B2D` | .55 | .15 | muted crimson identification paint |
| `ASC3_glow` | emissive `#FF1408`-class | cores blow to `#FDFFFC`, halo `#871C20` | — | — | optics only, never paint |

Rule carried from the sheet: **bright red is light, dull red is paint.** Emissive is restricted to
visors/eyes, weapon energy strips, status slits, and cores.

## 3. Scale system (metres, Z-up, face +Y, unit-right = +X; H = Synth Trooper height ≈1.89 m at build)

| Unit | Target | Height class |
|---|---|---|
| Synth Trooper | 1.00 H | ~1.89 m |
| Infiltrator | 0.9–1.05 H | slim build (tw .94) |
| Support Synth | 1.0–1.1 H (body) | pack rises above shoulder, below helmet top aura |
| Assault Synth | 1.05–1.2 H | tw 1.18, PR 1.32 |
| Shield Synth | 1.05–1.2 H | shield ≈55% of height |
| Synth Officer | 1.0–1.15 H | authority by hood/cape/visor, not size |
| Exo Sentinel | 1.5–2.0 H | hs 1.24/leg 1.26 → ~1.3 H in v0, proportion pass owed |
| Prime Automaton | 2.0–3.0 H | hs 1.38 → ~1.4 H in v0, proportion pass owed |
| Drone Hound | chassis top ≈1.05 m | quadruped Hound class |
| Surveillance Drone | body ≈0.65 m long, span ≈1.15 m | hover ~1.6 m |
| War Walker | hull centre ≈3.55 m, length ≈4.6 m | hero-background scale class |

Roblox conversion (proven asc2 route): metres × K=3.2106 studs/m on GLB export; R15 reference 1.70 m = 5.458 studs.

## 4. Triangle budgets (goal §13, provisional caps; asc2 measured LOD0 ≈9.2–10.8k for infantry)

Synth 12k · Assault 15k · Infiltrator 11k · Support 15k · Shield 15k · Exo 24k · Hound 10k ·
Drone 4.5k · Walker 38k · Officer 18k · Prime 40k (LOD0). LOD1 ≈50%, LOD2 ≈20%, LOD3 ≈7% via
decimate copies (asc2 pattern: collections `ASC3_LOD1/2`, not yet wired to a runtime switch).

## 5. Rig & animation architecture (goal §10–11, adapted to GF reality)

- **Authoring:** separate part meshes (armour is rigid assemblies built into per-part bmeshes).
  Blender armature per humanoid, bones at the asc2 `JF` joints, **rigid vertex groups** (whole part
  per bone) — mechanical parts must not rubber-skin.
- **Runtime (existing, proven):** Roblox Motor6D part rig assembled by RigBuilder from the same part
  names/joints; `EnemyAnimClient` procedural FK. Blender actions are the authoring reference and the
  export source if a skeletal route is chosen later. Constraints/drivers never ship.
- Actions to author per humanoid: Idle, Walk (in-place), HitReact, Death/Shutdown. Quadrupeds:
  Idle, Walk gait. Drone: Hover (object-level). Boss: + Awake/PowerUp later.
- Attachments: named empties/objects — `Rifle` grip (existing contract), `Muzzle` (rifle tip),
  `Shield`, `OpticHead` (hound), `CannonMuzzle` (walker), status/power points. Collision: separate
  simple boxes (`COL_*`), never detailed meshes.

## 6. Textures (deferred phase, honest state)

v0 ships Principled-material values only (export-safe colours/rough/metal). The asc2 bake pipeline
(`hero_uv`/`hero_bake`/`hero_export`, 2048² BC/N/RM, SurfaceAppearance) is reused for asc3 as
`asc3_pipe` in a later batch; until then no texture claim is made. Shared 6-slot material set keeps
texture memory at one atlas per unit family when baked.

## 7. Known reference ambiguities (resolved by fiat, recorded)

- Assault Synth cape mass between legs: unresolved in sheet → **no cape** in v0 (red thigh panels carry identity).
- Infiltrator asymmetric leg colour: treated as lighting → symmetric pale armour.
- Exo Sentinel "high firepower" but no weapon visible → heavy Suppressor-class rifle mounted in aim pose.
- Officer lower body / Prime limbs cropped in sheet → standard humanoid legs/arms (Officer) and
  Exo-derived heavy limbs (Prime); Prime bust-only crop is NOT canonised.
- War Walker feet: pointed claws in roster, flat digitigrade feet in hero bg → claw-toe feet adopted.
