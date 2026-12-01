---
type: systems
title: Profiles, economy and progression
description: Persistent player state and every path that mutates it — profile schema and memory fallback, the transaction gateway, armory ownership, augments, caches, requisitions, and the monetization receipt boundary.
tags: [profile, economy, progression, persistence, monetization, augments]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-cce113100f88e9e96a8ed829
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/ArmoryService.luau
  - id: openwiki-source-c0e65c1010e1bab7e33e8f1e
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/AugmentService.luau
  - id: openwiki-source-b63b5a88bd039b6d22dea743
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/CacheService.luau
  - id: openwiki-source-3c739fafb89e93d3190faf02
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/EconomyTransactionService.luau
  - id: openwiki-source-c6543297fa0633295b1fe372
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/MonetizationService.luau
  - id: openwiki-source-7067f5abab2df685ac3d8d3b
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/ProfileService.luau
  - id: openwiki-source-7d29dbd9de5fec8e6f5f54b4
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/RequisitionService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Profiles, economy and progression

Player state is one versioned profile document per user, mutated only on the server, and every persistent economic change is supposed to pass through one gateway. The design is defensive because the failure modes are expensive: duplicated grants, lost saves, and purchased content that is not owed.

## The profile document

`ProfileService` owns the schema (`GF_Profiles_v1`, `SCHEMA_VERSION = 1`) and its defaults. A profile carries:

- Identity/progression: `rank`, `xp`, `credits`, `warCredits`, `careerStats`.
- Ownership: `ownedWeapons`, `ownedAbilities`, `ownedArmor`, `ownedGrenades`, `ownedBlueprints`, `unlockedRequisitions`, `entitlements`.
- Equipment: `selectedClass`, `selectedLoadout` (primary, secondary, grenade, ability, armor, augment sockets), `savedLoadouts`.
- Augments: `augmentInventory` keyed by UID, `augmentCapacity` (200 baseline), `pendingReroll`.
- Economy history: `caches`, `requisitionSpend`, `purchasedEntries`, `processedReceipts`, `settledMissions`, `recentTransactionIds`, `transactionJournalVersion`.
- Lifecycle: `settings`, `tutorialCompleted`, `tutorialProgress`, `introWatched`, `firstMissionBonusClaimed`, `dispatchStats`, `commendations`.
- Concurrency: `revision` and `sessionLease`.

Two repair layers run on load. Defaults are applied for missing fields, and `sanitizeLoadout` refuses to equip anything the profile does not own — a corrupt or pre-fix document degrades to the free starter build (`AR01`, `P01`, `Frag`, `Airstrike`, `STANDARD`) rather than equipping unpurchased gear or failing the entire load. Numeric coercion collapses NaN/infinity to fallbacks, because `math.max`/`clamp` cannot guarantee that.

## Persistence and conflict handling

If DataStore acquisition fails, profiles run **session-only** and boot warns that they are not persisted (`persistenceMode = "memory"`). If a profile failed to load this session, `save` refuses to write defaults over the durable document — that is data loss masquerading as a fresh save.

Save uses optimistic concurrency with a session lease:

- `revision` increments every write.
- Each session gets a lease token (`HttpService:GenerateGUID`).
- Inside `UpdateAsync`, `leaseConflict` aborts the write (returns `nil`) when the durable document has a newer revision under a different session token. That is exactly the teleport-handoff / double-session race, and the correct response is to refuse rather than clobber.
- A conflict publishes `GF_LeaseConflict` for diagnosis.

`saveWithRetry` retries three times with exponential backoff plus ±25% jitter (1 s, 2 s, 4 s), publishes `GF_SaveRecovered` on success and `GF_SaveFailed` when exhausted. The comment is explicit: absorb a transient outage, surface a hard one, never loop forever.

## One economic gateway

`EconomyTransactionService` is the authoritative mutation gateway. Its contract:

- **Schema validation** — every transaction carries id, type, source, inputs, outputs, revision expectations, timestamp, settlement status, and the economic version that priced it.
- **Idempotency** — `Apply(T, Apply(T, S)) = Apply(T, S)`. A retry, double fire, or rejoin redelivery of the same transaction id is a no-op.
- **Journaling** — a bounded per-profile ring (`JOURNAL_CAP = 100`) of full transaction records, with an idempotency set capped at 128, so economic investigation has evidence without a second database.
- **No client-trusted amounts** — callers pass server-computed inputs and outputs.

The idempotency-key discipline is family-specific and documented in the header:

| Family | Key |
|---|---|
| `mission_settlement` | `settle:<missionId>` |
| `purchase` | stable ownership key (naturally idempotent) |
| `cache_open` | `cache:<inventoryUid>` |
| `reroll` / `fusion` / `dismantle` | caller nonce |
| `requisition_purchase` | `req:<reqId>:<key>` or nonce |
| `premium_grant` | receipt id |

## Single-writer rules

Several services are declared as the only writer of specific fields, which is what keeps the economy auditable:

- **`ArmoryService`** is the only writer of `ownedWeapons`, `selectedLoadout`, and `selectedClass`. Its header records why that matters: the loadout remotes previously had zero server listeners, so every armory row was unprovable. Purchases are idempotent through ownership (`already owned`), and equip publishes `GF_Ability` as a player attribute so the client reads per-player state rather than a shared workspace value.
- **`AugmentService`** is the server-authoritative augment inventory. Instances are keyed by UID; archetype ids only identify the catalog template, which allows duplicate copies, reroll offers, dismantle/fusion protection, and exact persisted trait rolls. Effect keys must stay inside `KEYS` or they are silently dropped — the comment notes that a missing key meant newly wired stats were ignored at resolution.
- **`CacheService`** opens a cache exactly once. Each result is a distinct augment instance, and cache randomness uses a dedicated `Random` seeded from server-clock entropy rather than the shared `math.random` stream, whose seed is influenced by unrelated callers.
- **`RequisitionService`** owns catalog access. Unlock grants *access*, not items; entries are bought with standard credits; tiers open by credits spent inside that requisition (tier 2 at 600, tier 3 at 1600). Ownership is shared with the armory (`owned*` tables), so buying from either path never charges twice.

## Monetization is a disabled boundary

`MonetizationService` is deliberately not a shop yet. Its header is precise:

> No client remote can invoke this module; the only live entry point is `MarketplaceService.ProcessReceipt`, and the configured product is a disabled placeholder. `processTestReceipt` is server-only so probes can prove validation, granting, and idempotency without a real platform charge.

`processReceipt` validates every field before granting:

- Receipt must be a table with a valid `PlayerId`, non-negative `ProductId`, and non-empty `PurchaseId`.
- The receipt's player must match the invoking player.
- The product must exist, be `nonRandom`, be `approvedConvenience`, and — outside test mode — live payments must be enabled, the product enabled, and not a placeholder.
- `processedReceipts[purchaseId]` dedups: a repeat of the same product returns `PurchaseGranted` with `duplicate = true`; a conflicting product id returns `NotProcessedYet`.
- On success it records the receipt, writes the umbrella transaction journal (`receipt:<purchaseId>`), and journals through the economy gateway with the receipt id as the idempotency key.

The result is a monetization boundary that can be exercised end to end in a test without a platform charge, and cannot accidentally ship as a live purchase path while the product is a placeholder.

## How the pieces connect

```
mission settlement (ExtractionService)
  → RewardsService.grant (credits/xp/salvage)
  → ProfileService (rank, credits, mastery, stats)
  → EconomyTransactionService.apply("settle:<missionId>")
  → RewardLedgerService (append-only evidence)

armory / cache / reroll / requisition / receipt
  → their owning service
  → EconomyTransactionService.apply(family key)
  → ProfileService.save (revision + lease)
```

The ordering is always **compute on the server → settle through the gateway → persist**. Nothing in this chain accepts a client-supplied amount, and nothing pays twice for the same key.

See [[openwiki/systems/extraction-and-settlement.md]] for the mission payout calculation, and [[openwiki/architecture/shared-config.md]] for the config tables (`Economy`, `Augments`, `Caches`, `Requisitions`, `Monetization`) these services read.
