---
type: "Reference"
title: "Enemy AI: perception, squads, navigation"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-242549a36b1ec4651d0c8a83
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/EncounterDirector.luau
  - id: openwiki-source-9d414d46eb80ab0c6a061b84
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/EnemyService.luau
  - id: openwiki-source-b8b64608ec890ec94b971a8d
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCLocomotion.luau
  - id: openwiki-source-a6727e206fb6c9295319a9f4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCNavigation.luau
  - id: openwiki-source-6b2647e9c1c4e864de1ea454
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCOperations.luau
  - id: openwiki-source-fe52ec21dd11ec7a1f35b9e9
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCPerception.luau
  - id: openwiki-source-a5bbdb6cddf2d47022c80a7e
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCSquads.luau
  - id: openwiki-source-2fbe0e2e40f95f8a08076cd9
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/PathThrottle.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Enemy AI: perception, squads, navigation

Enemy soldiers are **server-owned kinematic models**, not Humanoid characters. That single choice drives the whole architecture: no Roblox pathfinding-to-Humanoid pipeline, no per-frame physics, explicit movement math, and a tactical layer that thinks at 5 Hz while locomotion integrates every frame.

The layering is strict:

| Layer | Module | Responsibility |
|---|---|---|
| Encounter economics | `EncounterDirector` | How many actors exist, when waves spawn, what they cost |
| Tactics | `EnemyService` | Per-actor state machine, targeting, firing, cover choice |
| Perception | `NPCPerception` | What an actor is allowed to believe about players |
| Squad coordination | `NPCSquads` | Shared reports, roles, cover reservations |
| Path | `NPCNavigation`, `PathThrottle` | Asynchronous route computation under a budget |
| Locomotion | `NPCLocomotion` | The only writer of root CFrame during movement |
| Regional memory | `NPCOperations` | Coarse contact/casualty history per 180-stud cell |

## Perception is evidence, not omniscience

`NPCPerception` exists because the server knows every player position but soldiers must not. Everything the tactical layer believes flows through `TargetMemory` records: position, velocity, observation time, confidence, spatial uncertainty, and observation type (`visual`, `audio`, `report`, `damage`).

The visual model is **evidence accumulation**, not a binary cone check:

- Full detection requires `DETECT_THRESHOLD = 1.0` evidence.
- An ideal exposure accumulates `BASE_DETECT_RATE = 1.4` evidence per second, scaled by exposure, distance, angle, target motion, and alertness.
- Evidence decays at `0.25`/s when the target is not visible.
- The peripheral field is very wide (`PERIPHERAL_ALIGNMENT = -0.2`, about a 101-degree half-angle).

Memory is deliberately imperfect:

- Confidence decays with a 9-second time constant, so a squad hunts a lost contact for roughly 15 seconds rather than shrugging it off.
- Position uncertainty grows `1.1` studs per second of staleness, with a `0.45`-stud floor even for a fresh sighting.
- Velocity extrapolation is bounded to `2.5` seconds — soldiers anticipate continued movement, not indefinite travel.
- Allied reports preserve the original observation timestamp and uncertainty, and never exceed `0.65` confidence. A radio relay does not launder stale guesswork into fresh truth.

Hearing is separate and equally lossy. `EnemyService.hearGunfire` alerts actors within the weapon's noise range (default `HEARING_RANGE = 90`), sets an 8-second alert window, and feeds an audio event with distance-scaled spatial error and loudness attenuation. Shooter identity is attached only when the shot is close (within 58% of noise range) or loud enough (≥0.55); otherwise the noise is positional, not identity knowledge. Rounds cracking within 18 studs also add suppression, which is what actually pins soldiers.

## Cognition is throttled, locomotion is not

A single `Heartbeat` loop drives everything, but each actor has its own next-think time (`TICK = 0.2`, i.e. 5 Hz baseline). Cognition intervals widen with distance and narrow with engagement:

| Condition | Interval |
|---|---|
| Targeting, retreating, telegraphing, reloading, beaconing, or squad mission active | `0.2` s |
| Confidence > 0.08 | `0.3` s |
| No distance sample yet (first think) | `0.2` s |
| Nearest player ≤ 140 studs | `0.35` s |
| Nearest player ≤ 280 studs | `0.65` s |
| Further | `1.0` s |

Locomotion is decoupled: `NPCLocomotion` runs every frame and owns the only root `CFrame` writes for ordinary movement. The tactical layer submits intents (`moveTo`, `followPath`, `stop`, `aimYaw`), never transforms. Each archetype has its own movement profile — walk/combat/relocate speeds, acceleration and deceleration time constants, max turn rate, max slope, and body radius for separation.

Neighbor separation is refreshed every third frame (not every frame) and reuses scratch tables, because the naive version allocated a positions table plus one table per actor every third frame and produced steady GC churn.

## Squads are local, limited, and lossy

`NPCSquads` owns a blackboard per squad, and the constraints are explicit:

- **Local, not global.** Squads form by spawn proximity within 55 studs and cap at 14 members (the "fodder" concurrency choice), rather than being a single army-wide brain.
- **Explicit reports with timestamps.** Members share target reports; they do not receive perfect instantaneous broadcasts.
- **Bounded role assignment.** Roles are `leader`, `anchor`, `engager`, `flanker`, assigned by greedy suitability at most once every 4 seconds and re-evaluated only on meaningful events.
- **Coordination limits.** At most **one flanker per squad**, and only a squad of four or more will spare one; not everyone advances and not everyone flanks.
- **Cover reservations expire.** A reservation is valid for 12 seconds, so a dead or distracted claimant does not hold cover forever.
- **Commander influence is local.** The Officer's effect falls off over a 60-stud radius and dies with the commander; losses are tracked for morale-relevant behaviour.

## Pathfinding is a budgeted background service

`NPCNavigation` is the tactical-path layer. It never calls `PathfindingService:ComputeAsync` inside a decision tick, because that call yields. Instead:

- At most **2** concurrent computes globally.
- Per-agent recompute cooldown of 1.2 s.
- Cached paths are reused until stale (4 s) or the destination moves more than 10 studs.
- The local tier refuses destinations beyond 400 studs.
- The pending queue caps at 24 and drops the lowest-priority request.

When budget denies a request, the caller steers directly — a soldier is never blocked on pathing latency. `PathThrottle` implements a second, stricter token bucket for callers that need it (cap 4, refill 2/s, stale after 3 s, 8-stud redestination threshold).

## The spawn economy

`EncounterDirector` is the only spawn authority, and its budgets are tuned against measured failures:

- `MAX_ACTIVE = 20` absolute concurrency ceiling.
- `MISSION_SPAWN_BUDGET = MAX_ACTIVE * 5` (100) total per mission, because capping concurrency alone let the count climb 5 → 13 → 17 → 21 as kills freed slots.
- `GARRISON_CAP = 64` separate from waves, because garrisons are placements that stand in the world from the start; sharing the wave cap was why the map looked empty.
- `PATROL_COUNT = 4` opening patrols.

The reinforcement economy is token-based, not a trickle:

- Refill `0.4` tokens/s base, scaled by player count^0.7 × difficulty pressure × phase × alert, with a burst cap of 16 (a mass wave costs about 10).
- Alert decays at 2.0/s (0.8/s in lockdown), driven by gunfire and contact.
- Spawn positions must be 65–140 studs from players, with a relaxed 210-stud fallback band so pop-in stays imperceptible.
- Waves are telegraphed 7 seconds ahead and spaced 18–34 seconds apart.
- Active cap is `round(16 + 4 * (P - 1)) * difficultyPressure`, floored at 1 and hard-capped at `MAX_ACTIVE * 2`. A boss reserves 2 seats for its escort so the arena never starves, without granting a full infantry wave on top.

Battlefield plans contribute zones rather than spawns: `registerBattlefieldZones` consumes `plan.encounterZones` and skips garrisons within 280 studs of the LZ so the squad is never camped before it can orient.

## Regional memory without a second brain

`NPCOperations` is deliberately not an AI brain. It records contacts and casualties into 180-stud cells with a 420-second memory, derives a coarse local security posture, and exposes that to encounter and squad logic. This gives persistence — a region that has been fought over stays "hot" — without simulating hundreds of NPCs.

## Verification hooks

The AI surface is the hardest to prove statically, which is why `GFDevBridge` exposes verbs such as `noise`, `spawn`, `spawnring`, `clearenemies`, `holdat`, `movepattern`, `actorprobe`, and `networkown`. `actorprobe` reports actor counts, parentless actors, targeting actors, and the `GF_AITicked` attribute; `squadprobe` summarises orders and states. These exist because MCP-executed code cannot stimulate the real AI VM. See [[openwiki/engineering/studio-deploy.md]] and [[openwiki/engineering/verification.md]].
