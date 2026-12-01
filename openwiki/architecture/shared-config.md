---
type: architecture
title: Shared configuration and the data contract
description: How ReplicatedStorage.GF.Shared turns balance, rosters and mission structure into typed data modules with stable ids, plus the validation layers that catch drift at boot.
tags: [config, data, balance, validation, contracts]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-9a3e23ea7262eb0c509fb1eb
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Augments.luau
  - id: openwiki-source-4a365da9c735befaceb8d19c
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/AugmentTraits.luau
  - id: openwiki-source-758d472cd47e324a078f5df6
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Classes.luau
  - id: openwiki-source-d90efe4cbffcab988f1a73b9
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Economy.luau
  - id: openwiki-source-16e2c26456a853a77692e56f
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Enemies.luau
  - id: openwiki-source-1edfbc63594a826c2d5797ec
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Missions.luau
  - id: openwiki-source-7304bbd31038ba21dcd1687d
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Weapons.luau
  - id: openwiki-source-610669944b8efa5a796a87de
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Constants.luau
  - id: openwiki-source-b6d3740b66b21ee9bfe64541
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Types.luau
  - id: openwiki-source-589f10db043aa8add4728c6c
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Test/CheckRunner.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Shared configuration and the data contract

Gameplay parameters do not live in service logic. They live in `ReplicatedStorage.GF.Shared`, which replicates to both server and client, and every system reads from it. The layer has three parts: typed **configs** (one module per domain), global **tunables** (`Constants`), and **type/validation** modules (`Types`, `Validate`).

## Configs: one domain, one module, stable ids

Every config follows the same shape: a `List` array, an `ById` map built by a loop, and a `get(id)` accessor. That uniformity is what lets generic code (check runner, armory, profile defaults) iterate domains without special cases.

| Module | Entries | What it defines |
|---|---|---|
| `Weapons` | 8 | damage, penetration, shield multiplier, fire mode, RPM, magazine/reserve, reload, spread/recoil, falloff, ADS zoom, augment slots, noise range |
| `Enemies` | 20 | tier, health/shield, damage, attack range/cooldown, speed, sight, loot, behavior key, weak-point multiplier, burst pattern |
| `Abilities` | 6 | cooldown, duration, radius, damage, max active, range, dome health, targeting |
| `Classes` | 4 | one personal and one squad passive modifier, suggested primary/ability |
| `Difficulties` | 4 | reward multiplier, enemy budget, elite frequency, ticket base and per-player |
| `Missions` | 16 | family, variant, duration class, primary objective text, optional objective-depth keys |
| `Augments` | category pools | archetypes with rarity, cost, effect table, and a rolled trait band |
| `Requisitions`, `Caches`, `Armor`, `Monetization` | — | ownership, loot tiers, suits, platform products |
| `Economy` | — | payouts, rank curve, grenades |
| `Campaign`, `WarOperations`, `EncounterHierarchy`, `RewardSources`, `EconomyRegistry`, `AugmentTraits` | — | strategic map, operation effects, pressure costs, economy provenance, trait registry |

Ids are **persistence keys** and never change: `Missions.luau` states this explicitly, and display names plus `variant` carry the canonical operation names while `id` stays stable. Profiles, loot records and war contributions are keyed by these strings, so renaming an id is a data migration, not a text edit.

## Missions: additive optional depth

The mission schema is deliberately tolerant. Every objective-depth key is optional, and `ObjectiveService` falls back to family defaults when a template declares nothing, so a minimal template is still playable. The documented groups map to the five playable families:

- **Sabotage** — `plantSeconds` per charge.
- **Recovery** — `carrySpeed`, `carryPrompt`, `responseRoster`, `responseDelay`.
- **Elimination** — `scanRange`, `scanTime`, `cleanWindow`, `matrix`, `spread`, `targets`, `escorts`.
- **Defense/Conquest** — `waves` (trigger fraction, count, `close` spawn behavior), `holdSeconds`, `ventAt`, `stage1`, `roster`, `boss`, `defend`, `capturePoints`.

The sixteenth entry, `FIRST_SPEAR`, is a `Tutorial` family template with a controlled seed (`soloSeed = 42`, `controlledSeed = true`) and a target duration band, which is how the tutorial gets a deterministic world.

One honest gap: `Types.MissionDef` is a *partial* compile-time contract — it declares only `id`, `displayName`, `durationClass`, and `primary`, while the actual config carries `family`, `variant`, and the whole optional `objective` table. Type coverage here trails the runtime schema; the schema comment and the check runner are the real enforcement.

## Constants: global tunables by subsystem

`Constants` groups values by the system that consumes them: `Movement`, `Camera`, `Vitals`, `Combat`, `Squad`, `Mission`, `Progression`, `World`, `Pity`, `Net`. It includes both gameplay numbers (walk/sprint/ADS speeds, roll charges and recharge, shield vs health regen delays) and behavioural policy (squad `MaxPlayers = 4`). Services require it rather than embedding literals, which is why a single edit can retune movement or vitals consistently across client and server.

## Classes are soft modifiers, not weapon locks

A class supplies exactly two modifiers — one personal, one shared with the squad — plus a suggested loadout, and the file states plainly that weapons are not class-locked. Stacked modifiers are clamped by `Classes.ModifierCaps` (for example `MoveSpeed = 0.25`, `ReviveSpeed = 0.35`, `DodgeRecharge = 0.30`), which exists to stop squads from compounding speed or reload bonuses into an exploit. The check runner additionally asserts each class's suggested primary and ability resolve to real config entries.

## Economy as a calibrated curve

`Economy` is the only place per-mission payouts and rank thresholds live. `PayoutByDifficulty` gives credits/xp per difficulty, `payout()` returns zeros when the objective did not complete, and `RankXp` is generated from a power-law marginal cost `545 * r^0.58`, calibrated (per the comment) so a median player reaches rank 6 around 2.3 hours and rank 14 around 8.4 hours. Rank gates access; it does not inflate power. `MaxRank` is 30.

## Augments: generated traits, derived slots

`Augments` uses an `entry()` factory so slot and applicability are derived from category rather than repeated per row (`Support` → `Ability` slot, `Universal` → `Universal` applies, everything else → `Core`/`Category`). Effect keys must stay inside `AugmentService.KEYS`, or they are silently dropped — a coupling the service comments call out.

`AugmentTraits` is a different kind of config: it is **generated** from `gf-research/augment/trait_registry_v1.json` and says `do not hand-edit`. It records, per stat, the transform (`multAdditive`), cap, domain, display format, and whether consumption is verified, plus registry and balance version strings. That makes the trait pipeline auditable: JSON registry → Luau config → augment resolution.

## Validation happens in two places

`Validate` is a small generic toolkit — range checks that reject NaN, required-field checks, unique-id checks, and a collector. It is useful, but it is not where domain rules live.

The real enforcement is `GF.Test.CheckRunner`, which runs at boot and asserts:

- All shared modules require successfully.
- Ten required config modules exist (`Weapons`, `Enemies`, `Abilities`, `Classes`, `Difficulties`, `Missions`, `Economy`, `Augments`, `Requisitions`, `Monetization`).
- Ids are unique per domain.
- Per-domain ranges hold (positive damage/RPM/magazine, valid fire mode and tiers, ability cooldowns, difficulty reward/budget bounds).
- **Cross-references resolve**: class suggested weapon and ability exist, every difficulty has a payout row, every monetization product grants a real requisition.
- Economy invariants hold: rank XP strictly increasing, `rankForXp(0) == 1`, incomplete objective pays zero.
- Monetization stays a disabled, non-random, placeholder-product prototype.

This is why config errors are cheap to find: a bad id or a missing cross-reference fails at boot with a named assertion instead of surfacing as a nil index three systems later. See [[openwiki/engineering/verification.md]] for the rest of the runner and the spec-conformance section.
