---
type: systems
title: Station hub, squads and matchmaking
description: The lobby half of the game — station geometry and spawn contract, pods as the deploy front door, squad caps and join refusals, local-first matchmaking, and cross-server dispatch beacons.
tags: [station, lobby, squad, matchmaking, dispatch, deploy]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-813167f7889a43e28c72dee7
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/DispatchService.luau
  - id: openwiki-source-74d3c5c3e05c9082b7a07a04
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/MatchmakingService.luau
  - id: openwiki-source-cafa8337b28006a44207d930
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/SquadService.luau
  - id: openwiki-source-f9cd4f956b7f71590e3d85ed
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/StationConcourse.luau
  - id: openwiki-source-c0e52c69e7f4476c5f73b284
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/StationPods.luau
  - id: openwiki-source-e1e5c6c58e8f73ccab6a2d39
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/StationService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Station hub, squads and matchmaking

The orbital station is the place players return to, choose an operation, and deploy from. It is built as geometry and state, not as a separate place: the station sits at `Y = 760` above the mission region, and deployment is a controlled teleport (or, in the split architecture, a cross-place teleport).

## Station construction and spawn contract

`StationService.build()` is idempotent: it destroys any previous `Station` and `Concourse` models and rebuilds the pair, because rebuilding one without the other duplicated the deck and every star panel.

The build composes two modules:

- **`StationArt.buildShell`** — the hangar shell, bay door, drop pad, dropship silhouette, and authored lighting panels.
- **`StationConcourse.build`** — the walkable deck (`HangarDeck` at `DECK_Y = 760`), guide/lane stripes, cargo dressing, ceiling, and the `ConcourseSpawn`.

The spawn contract was a real bug fix, recorded in the code: the only `SpawnLocation` once sat at `z = +120` behind the hull, so players arrived facing the station's back wall. The build now removes foreign spawns, places `StationSpawn` on the concourse deck facing the hub, and keeps `ConcourseSpawn` as the other legal spawn. The station also had zero `Light` instances at one point, rendering the interior black; fixtures are now authored in the art/concourse modules, with a fallback grid only if those modules fail to provide at least 8 lights.

## The deploy front door

Owner direction changed this twice, and the current form is explicit:

- The **central war table was removed permanently**. What remains at its historical position is an invisible, non-colliding, non-queryable anchor (`WarTableBase`) with no slab, ribs, bezels, mesh, or hologram — it exists only because `StationPods` positions the pod row off that reference and bounded `WaitForChild` contracts resolve.
- **Four enterable drop pods** are the physical front door. Server owns occupancy; `GF_PodIndex` on the player is the replicated seat token. The client watches that attribute and opens the deploy surface when it appears. Walking into a pod seats you for deployment.
- **Four deployment terminals** (`T1`–`T4`) remain as one-per-theater-arc consoles with `TerminalArc` and `TerminalRegions` attributes. They are proximity contracts for the client; the pods are the current owner-facing path.

`StationPods.start()` maintains occupancy by scanning `GF_PodIndex`, clearing stale claims, assigning a free pod when a player enters, and exposing enter/exit handlers. The pod row is built in the same part language as the station art (gunmetal hull, lighter plate, amber identity stripe).

## Deployment

`StationService.deploy(player, difficulty, template, operationId)` is the gate. Its comment is a direct correction of a prior UX failure: the deploy button used to show a 4-second fake spinner and re-enable itself whatever happened, so a refused launch looked identical to a slow one. It now refuses with a reason and publishes `GF_DeployRejected`.

Refusals include:

- Unknown operation template.
- Unknown difficulty, or difficulty above the player's rank.
- Squad full (4).
- Extraction in progress, emergency state, or a boss in a lethal telegraph phase.

When an `operationId` is supplied it is authoritative: the server resolves the template from `WarOperations.templateFor(operationId)` so the client cannot assert a mismatched template/region pair. Unknown operation ids fall back to template semantics with no war tag.

Deploy also handles **world regeneration** when the chosen operation crosses into a region different from the bound world, and it uses the operation's deployment region rather than the legacy fixed spawn when battlefield generation is active. A second squadmate deploying into an unresolved operation joins the **same** operation — the naive path regenerated on every deploy and wiped the first squad's world.

## Squad rules

`SquadService` owns membership and the join refusals:

| Condition | Result |
|---|---|
| 4 real players already | `"squad full (4)"` — NPC substitutes never fill seats |
| Extraction called | `"extraction in progress"` |
| Emergency state | `"emergency state"` |
| Boss active at phase ≥ 3 | `"boss lethal phase"` |

Joining publishes `GF_SquadCount`, notes join order (formation slots/bounding teams), and keeps the public listing's taken-seat count in sync. Leaving updates the count, unpublishes the listing at zero, and otherwise refreshes it. Shared salvage (`scrap`, `energyCells`, `militaryTechnology`) is tracked here and broadcast to clients.

## Matchmaking: local-first, global fallback

`MatchmakingService` is a hybrid:

- **Global listings** live in one consistent MemoryStore `SortedMap` (`GF_PublicSquads`). Listings carry the leader's `jobId`, so a cross-server join teleports directly to the hosting lobby.
- **Seat reservation is atomic** via `UpdateAsync` on the same store the listings live in, so two servers cannot double-book a seat.
- **Quick deploy** is a cross-server `SortedMap` queue (`GF_QuickDeployQueue`) with a real matching drain. The comment is pointed: the old in-memory per-server queue never drained, and a matching drain that cannot scan the queue is theater; `GetRangeAsync` oldest-first is the correct primitive.
- **Listing TTL** is 90 seconds with a 45-second heartbeat; queue entries expire at 300 seconds and matching polls every 5 seconds.

The **interim constraint** is documented rather than hidden: one hosted squad per server until the reserved-server mission architecture lands. The data model carries `squadIds` throughout, so multi-squad hosting is an additive migration rather than a rewrite.

## Emergency dispatch: cross-server reinforcement

`DispatchService` implements player-initiated global reinforcement:

1. A host mission raises a distress beacon with difficulty, privacy, seats, region, and operation id.
2. Beacons publish to a MemoryStore `SortedMap` (`GF_EmergencyDispatch`), keyed by zero-padded open time so ascending scans are oldest-first — most urgent first. Up to 6 beacons can be live.
3. A responder in **any lobby** sees the listing and responds.
4. Seat claim is the handshake: `UpdateAsync` writes the responder's userId into the beacon's `claims` map atomically.
5. The responder teleports to the host's `jobId` **and `hostPlaceId`** — the record carries the host's place id because beacons originate in mission servers while responders sit in lobbies, so a cross-place response is otherwise impossible.
6. The host recognizes the arrival by scanning its own beacons' claims.

Seats (3), beacon lifetime (150 s), expiry, and catch-up pay (150 credits) stay server-owned on the host. Late joiners receive the catch-up credit but not the full mission payout, which prevents rewarding the same operation twice.

## What the player sees

The station and squad surfaces are all UI over these services: the war table/debrief (`StationUI`), armory (`StationArmoryUI`), squad browser (`SquadBrowser`), fleet browser, and pod prompts. The UI reads `GF_PodIndex`, `GF_SquadCount`, `GF_DeployRejected`, and the war attributes rather than owning lobby state itself.

See [[openwiki/systems/ui-system.md]] for the shared shell, and [[openwiki/systems/mission-lifecycle.md]] for what happens after deploy succeeds.
