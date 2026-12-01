---
type: systems
title: Extraction, rewards and settlement
description: The end-of-mission contract — strict-majority extraction votes, validated landing zones, committed boarding, shared salvage, reward computation, and durable settlement before any return teleport.
tags: [extraction, rewards, settlement, ledger, economy, mission]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-3c739fafb89e93d3190faf02
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/EconomyTransactionService.luau
  - id: openwiki-source-7e0e21cc0e8bd1b841b7f990
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/ExtractionService.luau
  - id: openwiki-source-1fc203297fa38f5be49bc860
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/ReturnTeleportService.luau
  - id: openwiki-source-80635774781bf25cc7d80718
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/RewardLedgerService.luau
  - id: openwiki-source-5a01c761f39a1c2432a63b6f
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/RewardsService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Extraction, rewards and settlement

Extraction is where the mission's social contract, the geometry of the landing zone, and the economy all meet. `ExtractionService` states five authority rules at the top of the file, and the implementation follows them in order:

1. A **strict-majority vote** of active eligible participants (1/1, 2/2, 2/3, 3/4) within a 20-second window.
2. **AFK (~90 s), disconnected, and empty slots never block** a vote or departure.
3. **Boarding is a server volume commitment** — once committed there is no exit/re-enter exploit.
4. **One eligible living boarder** secures the full shared salvage pool for every qualifying participant.
5. **Settlement is completed and durably captured before any return teleport is attempted.**

## Calling extraction

`requestVote` refuses unless the primary objective is complete (`ObjectiveService.isComplete()`), the caller is in a mission (or mission place), the vote cooldown (30 s) has elapsed, and the caller is in the eligible pool. The eligible pool is the active participants — players who have touched activity recently, are not AFK past 90 seconds, and are not permanently eliminated.

Votes are counted only within the current pool, so a disconnected player's stale vote cannot decide anything. The threshold is always `max(1, floor(#pool / 2) + 1)`. A "no" side can also end the request early when it makes the required yes-majority mathematically impossible — the comment calls out the 1–1 duo deadlock as the important case. A starter may cancel their own request only before anyone else commits.

## Landing zone validation

The transport needs a real pad. `resolveLZ` prefers the published `GF_ExtractionLZ` (set by battlefield generation or a prior extraction) and validates it; otherwise it scans authored extraction zones.

`validateLZ` is strict:

- Raycast against **voxel terrain first**, so a tree canopy, outpost roof, or wreck cannot masquerade as ground.
- Fall back to ordinary parts only when the map has no terrain (baseplate/test maps).
- Reject slopes where `Normal.Y < 0.55`.
- Probe a 42-stud clearance cylinder above the touchdown point; any non-terrain obstruction invalidates the candidate.

Failure is visible: `GF_ExtractionRejected = "no valid LZ"` and a mission event re-tasking the transport. Emergency extraction has a 150-second grace window and its own fallback path.

## Boarding and departure

Boarding requires the dropship to have landed, the player to be eligible (participating, not downed), and the player to be inside the cabin volume. On success the server sets `aboard`, `extracted`, and the replicated `GF_Aboard` attribute, freezes the player in the ship, and records ledger participation + an `extracted` lock.

Departure is then committed by `commitDeparture`, and `finish()` runs. Two properties matter:

- **`extractionSuccess` is derived from committed boarders** (`committedCount > 0`), not from a caller-supplied boolean. The only exception is an explicitly legacy validation-harness path with no extraction flow at all, and even then it cannot convert a real no-boarding departure into salvage success.
- **One boarder secures the whole pool.** The full-squad bonus requires every eligible survivor to commit together; individual early extraction passes `false`, and solo always qualifies.

## Settlement order

`finish()` is the settlement spine, and its ordering is the guarantee:

1. Resolve the participant roster. Primarily from live participation attributes; when empty, from the reward ledger's recorded participant ids, so a roster cannot be lost after extraction.
2. Compute `extractionSuccess`, `fullSquad`, `endReason`, and publish `GF_MissionEndReason` / `GF_ExtractionState`.
3. Capture "before" snapshots per player for the debrief.
4. Grant rewards per participant through `RewardsService.grant`, capturing returned rows.
5. Grant the guaranteed mission cache (only when extraction succeeded and the primary completed), plus first-mission bonus credits.
6. Settle weapon mastery only when the primary completed — even if extraction later failed — and clear `pendingMastery`.
7. Append extraction success/failure to the reward ledger, mark participants, and lock each player's status (`extracted`, `mission_complete_not_aboard`, `mission_failed`).
8. Build debrief rows and publish/cache the rich after-action payload.
9. Only then attempt the return teleport.

The return transport is explicitly non-fatal: settlement is already durable, so a teleport failure must never be treated as a lost reward.

## Reward computation

`RewardsService.compute` is server-only and clients only display results:

- No objective completion → zero credits, zero XP, zero salvage.
- Objective complete but extraction failed → base credits/XP, no salvage.
- Objective complete and extraction succeeded → base payout plus bonuses.
- **Full-squad bonus**: +25% credits, XP, and integer salvage (floored per resource) when every eligible survivor commits together.
- **Silence bonus**: +25% when an operation completed with zero officer alarm transmissions, gated on `GF_OperationActive` so non-operation missions cannot harvest it by default.
- Kill XP is reported separately, settled into mastery and rank XP, so a fight-heavy mission out-earns a quiet one.

Late joiners are deliberately excluded from the full operation payout (they already received a dispatch catch-up credit) but can still earn a dispatch assist commendation, deduped by mission id.

## The ledger and the transaction gateway

Two separate mechanisms protect the payout:

**`RewardLedgerService`** is the append-only event record. Each event carries `missionId`, monotonic `seq` (so a missing or reordered event is detectable), `eventType`, `serverTime`, eligible users, `resourceDelta`, and `sourceId`. A `sourceId` can be claimed exactly once, so a retry or double fire cannot pay twice. The module is explicit that it **records** and does not yet drive the payout: `RewardsService` still computes and grants exactly as before, and the ledger's event shape is being inspected against real missions before it is trusted with money.

**`EconomyTransactionService`** is the authoritative mutation gateway. Every persistent economic change — purchase, cache open, reroll, fusion, dismantle, requisition entry, premium grant, mission settlement — routes through `apply()`, which enforces schema validation, idempotency, and journalling. The idempotency-key discipline is documented per family, and mission settlement uses `"settle:<missionId>"` (mirrored in `settledMissions`). The journal is a bounded per-profile ring, so economic investigation has evidence without a second database.

## Failure modes and their meaning

| Situation | Result |
|---|---|
| Objective incomplete | Extraction vote refused (`"objective open"`); finish pays zero |
| No valid LZ | Extraction rejected, transport re-tasked |
| Boarder leaves before departure | Cannot re-enter exploitively; boarding is a commitment |
| Extraction fails after objective complete | Base payout only, carried salvage lost, cache still granted only if extraction succeeded |
| Teleport home fails | Rewards remain settled; transport failure is non-fatal |
| Duplicate settlement delivery | No-op by transaction key `settle:<missionId>` |

See [[openwiki/systems/progression-economy.md]] for how the profile, armory, and monetization boundaries consume these results, and [[openwiki/systems/galactic-war.md]] for how the war contribution in the debrief is credited.
