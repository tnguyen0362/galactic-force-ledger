---
type: systems
title: Operation generation and the objective DAG
description: OperationService as the orchestration layer — versioned operation manifests, dependency-gated objectives with explicit states, idempotent completion events, and the family generators that shape distinct mission structures.
tags: [operations, objectives, dag, missions, generation]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-d3934c48e92e8695a8feefa5
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/MissionSites.luau
  - id: openwiki-source-9cb1388b76b7bff5e1f59b70
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/OperationFamilies.luau
  - id: openwiki-source-6a1fb85c2d68193ab961fbf1
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/OperationService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Operation generation and the objective DAG

`OperationService` is the third layer of the hybrid architecture: geography produces terrain, composition dresses it, and operations turn it into a mission. Its header states the design judgement plainly — this is an **integration** assignment, not a rewrite:

> `OperationService` ORCHESTRATES existing systems through their interfaces: `GeographyService` (terrain foundation + analysis), `MissionSites` (physical sites), `EncounterDirector` (garrisons/patrols/reinforcements), `ExtractionService` (voting/transport), `ObjectiveService` mechanics (reused, not extended — the singleton stays legacy).

That boundary is why the operation layer can be large without duplicating combat, AI, extraction, or rewards.

## The manifest

An operation is a versioned, seed-reproducible data structure:

| Field | Meaning |
|---|---|
| `operationId` | `OP-<seed>` |
| `operationSeed` | Master seed for the operation |
| `generatorVersion` | `op-1.0` |
| `geographyId` | Foundation id the terrain used |
| `missionFamily` / `missionVariant` / `template` | Sabotage, Recovery, Defense, Elimination, Conquest and their specific template |
| `difficulty` | Easy/Normal/Hard/Extreme |
| `deploymentRegion` / `extractionRegion` | Vector3 anchors |
| `primaryObjective` | Terminus node id (or the parallel-completion rule) |
| `objectives` | Array of `ObjectiveNode` |
| `missionTimeLimit` | 1500 seconds |
| `circumstance` | Seeded operational condition |

## The objective node and its states

Each node declares:

- `mechanic` — `capture | destroy | disable | recover | defend | eliminate | locate | restore`
- `siteType` — the `MissionSites` constructor key
- `position`, `label`
- `requires` (AND prerequisites) and/or `requiresAny` (OR of AND sets)
- `optional`
- `state` — `Locked | Available | Active | Completed | Failed`
- `consequences` — event names fired on completion

`validateGraph` enforces the DAG before activation:

1. Duplicate objective ids are rejected.
2. Every prerequisite must exist.
3. Cycles are detected with an iterative DFS using white/gray/black colouring. The black state matters: diamond dependencies (shared prerequisites) are legal and must not false-positive, which a naive recursion would report as a cycle. A depth guard (4096) bounds pathological graphs.

State transitions are server-authoritative. `available` is computed from `requiresMet`, which handles both AND lists and OR-of-AND sets.

## Idempotent completion and consequence events

`completeObjective(id, source)` is the only completion path:

- The event key is `id .. ":" .. operationId`, and `processedEvents` short-circuits duplicates. A double-fired interaction, a retried event, or two systems observing the same destruction cannot complete an objective twice.
- A `Locked` node refuses completion; an already-completed node is a no-op.
- On completion it publishes `GF_OpEvent_<id> = "Completed"`, fires the node's consequences, then unlocks every `Locked` node whose prerequisites are now met and publishes `GF_OpEvent_<id> = "Available"`.
- Defend nodes **self-start** on unlock, so the assault begins when the asset becomes live.
- Completion of the primary — or of *every* non-optional node in a parallel family — calls `ObjectiveService.complete()` (or sets `GF_ObjectiveComplete` when the legacy service is absent).

Consequences are deliberately narrow, and they publish state rather than reaching into enemy internals:

| Event | Effect |
|---|---|
| `ReinforcementPermissionChanged` | `GF_ReinforcementCut = 0.45` |
| `DefensiveSystemDisabled` | `GF_StrongholdShieldDown = true` |
| `InstallationCaptured` | `GF_StrongholdCaptured = true` |

## Activation is physical

`activate(def)` validates the graph, then debounces reactivation within 5 seconds (deploy fan-out can fire twice for one click), clears `processedEvents`, and creates a fresh `OperationSites` folder. It also resets `GF_OfficerAlarmsRaised` and sets `GF_OperationActive`, scoping the silence bonus to one operation.

Site construction is deterministic and causal:

- **Site yaw faces the fight.** Assault objectives face the deployment region; Defense-family sites face away, because the squad holds them and pressure comes from the field.
- **Per-node sub-seeds** are `operationSeed + index * 7919`, so each installation varies independently while the whole operation reproduces from `operationSeed` alone.
- Every node's `siteType` is built through `MissionSites.build`, plus an extraction pad at `extractionRegion`.
- **Shield coupling is physical.** If a node requires a `shield_generator`, its destructible structure parts get `GFShielded` and visible forcefield shells; destroying the generator drops every shell with a flash. The damage pipeline honours `GFShielded`, so the causality is real rather than narrative.

## Generation: one skeleton, five families

`generate(seed, variant, difficulty)` requires `GeographyService.analysis` with at least 8 candidate sites. `CONQUEST_DOMINION` (and the nil default) uses the validated reference generator `generateConquestStronghold`; every other template dispatches through `TEMPLATE_META` to a family generator.

The 15 templates map to five families:

| Family | Templates |
|---|---|
| Sabotage | `SABOTAGE_RELAY`, `SABOTAGE_ARSENAL`, `SABOTAGE_AEGIS` |
| Recovery | `RECOVER_TECH`, `RECOVERY_ARCHIVE`, `RECOVERY_CONVOY` |
| Defense | `DEFEND_BEACON`, `DEFENSE_POWER`, `DEFENSE_UPLINK` |
| Elimination | `ELIM_COMMANDER`, `ELIM_WALKER`, `ELIM_TALON` |
| Conquest | `CONQUEST_DOMINION`, `CONQUEST_FOUNDRY`, `CONQUEST_THRONEFALL` |

`OperationFamilies.frame` owns the shared spatial skeleton so the families cannot invent incompatible geometry:

- Deployment on a random map edge (`±1900` with ±400 jitter), snapped to the nearest valley-floor site, preferring concealment among nearby candidates.
- Primary in a **2400–4200 stud** band from deployment (kilometre-scale operations), scored by site quality, region, and tactical fit.
- Tactical fit is family-aware: stronghold-like primaries prefer dead ground with some overwatch and a concealed approach; defense-like primaries prefer open sightlines and lanes.
- If a concealed-approach candidate exists in band, it is preferred even at modest score cost, because evasion is only fair when terrain permits it.
- Extraction sits in a band off the primary, not on the backtrack line.
- Prerequisites sit mid-route; optional sites sit off-axis.

`enforceOperationSpacing` then applies footprint-aware separation, because terrain analysis samples every 40 studs and several logical objectives can otherwise snap onto neighbouring flat spots and read as one crowded base.

## Operational circumstances

The same template plays differently under a seeded circumstance. Six conditions are weighted and difficulty-gated:

| Circumstance | Weight | Minimum rank |
|---|---|---|
| `standard` | 38 (halved at Hard+) | 0 |
| `night_assault` | 15 | 0 |
| `storm` | 14 | 0 |
| `entrenched` | 12 | 0 |
| `alerted` | 12 | 0 |
| `fortified` | 9 | 3 |

Selection uses `Random.new(seed * 7919 + 31)`, so the condition is deterministic per operation seed. Effects apply at activation: lighting, garrison composition, patrol distribution.

## MissionSites: physical blockout library

`MissionSites` builds the sites from simple parts and materials — no terrain mutation, no imported assets — grounding each structure from live terrain probes so perimeter pieces step with slopes instead of floating. The builder registry covers `stronghold`, `shield_generator`, `comms_relay`, `supply_cache`, `extraction_pad`, and `artillery`, plus helper constructors such as capture pylons, salvage sleds, and intel posts. Unknown site types error rather than silently producing an empty model.

The blockout language is deliberate: final art is deferred, but the sites must be readable and physically valid so the DAG's causality is legible to players.

## Relationship to ObjectiveService

`ObjectiveService` remains the legacy singleton mechanics owner for non-operation missions (template-driven interaction, hacking, relay/generator effects). In operation mode it is reduced to the completion sink: `OperationService` calls `ObjectiveService.complete()`, and the existing HUD/objective payload shape is preserved so clients render operations without changes.

That is the orchestration contract in one line: **new structure, reused mechanics**.
