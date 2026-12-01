---
type: "Reference"
title: "Presentation: animation, VFX and audio"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-2580e71ab8bfa448535865be
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/Environment.luau
  - id: openwiki-source-0233ba89cf7905c9c897e504
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/EnvironmentDressing.luau
  - id: openwiki-source-a5f7c3717411222ef756322f
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/TroopVisuals.luau
  - id: openwiki-source-463227b05afae1988e0555e6
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterCharacterScripts/GF_CharacterAnimator.luau
  - id: openwiki-source-c8d4a3dad37209eba70f39e0
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/EnemyAnimClient.luau
  - id: openwiki-source-61094889d4a13728cd549c7a
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/GFAudio.luau
  - id: openwiki-source-bdc45493f5c1b172d8b468cb
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/GraphicsPresets.luau
  - id: openwiki-source-4f447e9c91a458c93577d196
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/SkyWar.luau
  - id: openwiki-source-9a2fdddbe18c807fae08c50b
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/VFX.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Presentation: animation, VFX and audio

Presentation is deliberately separated from authority: it reads replicated state and produces motion, particles, and sound, with hard caps chosen for an original Xbox One target (30 FPS). No presentation system decides gameplay, and most of it runs entirely on the client.

## Player animation: server-side procedural locomotion

`GF_CharacterAnimator` runs **per character on the server**, so limb motion replicates to every client without animation assets. It is a `Script` parented to the character model:

- It waits for the `Humanoid` and corrects `HipHeight` if the authored R15 rig arrives with the wrong offset (computed from foot part bottoms and the root's bottom, clamped to at least 1.5).
- It collects every `Motor6D` into a joint table keyed by name, storing the **base `C0`** for each, and listens for descendants added later.
- Each frame it builds a new `C0` from the base plus optional offset and rotation, then writes it.

Because this runs on the server, other players see the same animation. The tradeoff is C0 churn on the server — acceptable for player characters (small population), which is exactly why the enemy path is inverted.

## Enemy animation: client-side from replicated displacement

`EnemyAnimClient` is the authoritative animation writer for Ascendancy infantry, and it runs on **each client**. The header states the architecture:

> enemy rigs are kinematic server actors. All joint animation is computed HERE on each client from observed replicated displacement — zero additional network traffic, no server C0 churn, animation presentation fully separate from authoritative AI.

The locomotion math is explicit:

```
GaitFrequency = |v| / L        (L = stride length, 2.4 studs)
Phase += 2π · GaitFrequency · dt
blend: x += (x_target - x) · (1 - exp(-dt/τ))
```

Phase accumulates from observed speed, so the gait matches actual movement without any animation events. Blending is frame-rate independent (`τ = 0.18` for gait amplitude, `0.12` for aim). The pose is layered: lower body handles locomotion (hips, knees, ankles) while the upper body handles weapon hold and aim (waist, neck, shoulders) independently, so enemies can move while tracking a target.

This is a deliberate inversion of the player path: enemies are numerous and server-ticked, so animation must be free server-side and cheap client-side.

## Armor is welded on, not baked into the rig

`TroopVisuals` observes enemy spawns and welds archetype-specific armor packages onto rig limbs **once per spawn**, server-side. Because the pieces weld to animated limbs, they replicate and articulate with the animation.

Two constraints shaped the implementation:

- **Primitives, not generated meshes.** The module records that generated-mesh content provably did not replicate to clients, so refined primitives (wedges for bevels, layered plates, recessed joints) are the production visual path.
- **Hitbox doctrine is unchanged.** Semantic parts stay invisible but queryable; armor is `CanQuery = false`, so cosmetics never intercept hit detection.

EnemyService spawns the naked articulated rig and never knows armor exists, which keeps the AI lane independent of the visual lane.

## VFX are client-only and pooled

`VFX` is visual only — it never touches gameplay state — and everything is pooled because of the frame target. Fixed pool sizes are declared up front:

| Pool | Count |
|---|---|
| Effect hosts | 10 |
| Beams | 14 |
| Shells | 20 |
| Projectiles | 6 |

Muzzle flashes, impacts, tracers, and shells reuse slots and reset state rather than creating instances per shot. The module also earns its reuse: `VFX.luau` exposes a named API, and the wire-matrix eval reports VFX functions that are defined but never called from outside, which is how dead presentation code is detected.

`SkyWar` adds the planetary war overhead — smoke columns, missile salvos, orbital strikes, flak, capital ships — with its own hard caps: 2 parts per flak, ≤2 per missile, 4 per strike, ≤9 per capital ship, persistent columns re-anchored only when the camera moves, nothing allocated per frame, and Low graphics turning it fully off. Typical live count is about 15 column parts plus under 30 effect parts.

## Audio: zero uploads, engine sounds re-pitched

`GFAudio` is a client-side, pooled, zero-upload layer. Every sound is an engine-bundled `rbxasset` re-pitched per event — no uploaded assets, no server cost, no replication.

- A pool of `MAX_VOICES = 14` sounds is reused round-robin.
- A single `GFAudioVoices` folder is reused even if the module is instantiated twice (Studio tooling and the game share the place), so a second instance cannot split the pool and hide voices from measurement.
- Each event maps to a base asset, pitch range, volume, and rolloff; for example rifle fire uses a metal sound at pitch 1.55–1.95, volume 0.38, range 130.
- Ambient beds intentionally use engine-bundled placeholder sounds. The comment is explicit: no authored ambient loops exist in the repository, and inventing numeric asset ids would fail silently in production.

This is a deliberate prototype constraint: it keeps audio free of upload/approval dependencies and makes every sound measurable in-place.

## World dressing is rule-based

`EnvironmentDressing` scatters authored art by rules, not random spray:

- Cliffs on steep ground, flora on gentle ground.
- Military props only inside authored footprints.
- Mountains outside the play space.

Every placement is grounded with a raycast (`origin Y = 400`, `-800` direction), and kit pieces go through `ArtService.placeKit`, which preserves authored palette textures. The module explicitly refuses to tint kit pieces because reskinning strips baked textures; terrain pieces ship neutral and read correctly across biomes.

## Environment and weather

`Environment` owns auditable lighting presets (station interior vs planetary daylight) as data, and `WeatherService` interpolates between clear/overcast/fog/rain/snow/dust profiles over a transition window. Both publish state (`GF_EnvironmentPreset`, biome) that other systems gate on — the HUD gate, the station's interior lighting, and the sky layer all read those attributes rather than duplicating the decision.

`BiomeLook` supplies biome palette/haze/terrain grading, and `GraphicsPresets` is a real cost tier system: it never changes gameplay visibility (hitboxes, occlusion, colliders, enemy readability are identical across presets), but it does scale bloom, global shadows, atmosphere haze, and foliage tier. Foliage tier is enforced server-side via `GF_VegTier`, and lower tiers are parented out on the client only.

## Budget rules that recur

- No per-frame instance allocation in effects; use pools.
- Cap live effect objects; scale down or off at Low.
- Server writes only what must replicate (player animation, armor welds); client computes the rest.
- Prefer one `Highlight` over lighting changes for silhouette readability (`CharRim`).
- Lighting is expensive; neon/emissive is cheap — the station art comments treat every fixture as a shadow-pass cost.

See [[openwiki/content/art-pipeline.md]] for how the meshes and kits are produced, and [[openwiki/systems/client-runtime.md]] for the input/camera/HUD layer these effects sit on top of.
