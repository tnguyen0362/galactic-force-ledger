---
type: architecture
title: Remote contract and network input defense
description: The single shared remote registry, its contract version, idempotent server-side creation, and the NetGuard throttle/validation layer that guards expensive client requests.
tags: [remotes, networking, security, netguard, contract]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-03a12dcfe60f69d28c998d42
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Remotes.luau
  - id: openwiki-source-866c5124ca8b54af577575ab
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/CombatService.luau
  - id: openwiki-source-628ec5625b5e63dd570231ec
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/NetGuard.luau
  - id: openwiki-source-ae8f5ca8614b639cf656f412
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/RemoteService.luau
  - id: openwiki-source-589f10db043aa8add4728c6c
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Test/CheckRunner.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---

# Remote contract and network input defense

Galactic Force treats the client as an untrusted intent source. Two layers enforce that: a **single registry** that decides which remote channels exist at all, and **NetGuard**, a server-side gate that rejects malformed or over-rate requests before any gameplay work runs. Every remote is created by the server; the client only ever looks names up.

## One registry, created by the server

`ReplicatedStorage.GF.Shared.Remotes` is the canonical list of channels. It holds a flat `Names` array of `RemoteEvent` names and a small `Functions` array of `RemoteFunction` names, plus lookup helpers that assert membership:

- `Remotes.get(name)` fails closed — an unknown name raises `"Unknown remote: <name>"`, a missing instance raises `"Remote not created: <name>"`.
- `Remotes.server(name)` and `Remotes.func(name)` add a class assertion so a handler cannot accidentally bind an event name to a function.
- `Remotes.serverContainer()` resolves the one `ReplicatedStorage.GF.Remotes` folder and asserts both the `GF` folder and the container exist.

`RemoteService.ensureRemotes()` walks both lists and creates any missing instance with the right class, returning how many it created. It is idempotent by construction, which is why the boot path and the `GF.Check` runner can both call it without ordering hazards.

Two operational consequences follow. First, adding a channel is a registry edit, not an `Instance.new` scattered through a service. Second, the check runner can assert the negative case — that no *unregistered* remote sits in the folder — because the registry is exhaustive. A small number of services (movement and settings) still `FindFirstChild`-or-create their own channels at `start()`, which is why the boot order matters: the folder audit runs before those lazy creations.

| Concern | Location | Behaviour |
|---|---|---|
| Channel inventory | `Remotes.Names`, `Remotes.Functions` | Flat lists; duplicates exist (`RequestSettings`, `SettingsChanged`) but creation is idempotent |
| Lookup | `Remotes.get/server/func` | Asserts known name, existing instance, expected class |
| Creation | `RemoteService.ensureRemotes` | Creates missing `RemoteEvent`/`RemoteFunction`, returns count |
| Payload version | `Remotes.ContractVersion` | `1`; must be bumped when a payload shape changes incompatibly |

## Contract versioning

`Remotes.ContractVersion` is a single integer with an explicit convention: every payload in either direction carries an action/id field or a documented shape pinned by the version, and the number is bumped when a shape changes incompatibly. Probes are expected to assert that a booted build still speaks the version a ledger verified — so a client/server payload drift becomes a visible mismatch rather than a silent misinterpretation.

## NetGuard: throttling and validation

`NetGuard` is server-only and does three jobs: per-action token buckets, payload validators, and aggregate rejection logging.

### Token buckets

Rates are tokens per second with capacity equal to the rate (one second of burst). The table is deliberately action-shaped rather than per-remote:

| Action | Rate (req/s) | Notes |
|---|---|---|
| `fire` | 20 | Outer bound only; `CombatService` still enforces the per-weapon RPM interval |
| `interact` | 5 | |
| `purchase` | 2 | |
| `equip` | 4 | |
| `queue` | 1 | |
| `stance` | 20 | |
| `ability` | 5 | |
| `reload` | 6 | |
| `throw` | 6 | |
| `read` | 10 | |
| `default` | 10 | Unknown actions inherit this rate |

`NetGuard.allow(player, action, cost)` lazily creates the player/action bucket, refills it by elapsed time, and consumes a token only if the bucket can pay. Throttled requests are counted per action, published as attributes, and warned about at most once every 5 seconds so the console itself cannot be flooded.

`NetGuard.allowPayload(player, action, payload)` adds a size dimension: it estimates serialized bytes to depth 4, hard-rejects payloads over 8192 bytes, and then charges one token per 1024 bytes (minimum one). An oversized payload therefore fails even when the rate budget is full.

### Validators

The validators exist because Roblox's own type checks are not enough:

- `finiteNumber` rejects non-numbers, NaN (`v ~= v`), and both infinities, with optional range bounds.
- `finiteVector3` inspects `X`, `Y`, `Z` individually — `typeof()` accepts a `Vector3` containing NaN, and NaN comparisons are false, so a magnitude check alone would pass.
- `stringId` caps length (default 64) and rejects control characters, which have no legitimate use in ids and corrupt logs and attributes.
- `shallowTable` bounds top-level key count (default 32) to stop cheap amplification before deep inspection.

### Diagnostics as state

Rejections are aggregated as `"action:reason"` and published onto `workspace.GFDebug` and `workspace.GF_NetGuard_*` attributes, in addition to a `LastReject` value. Attribute names cannot contain colons, so the published key is sanitized while the readable form survives in the value and in the module table. Tests read real state instead of parsing console output.

## Where the gate is actually enforced

NetGuard is not a blanket middleware — handlers call it explicitly, and the two heaviest paths do the most work:

- **Grenade throws** validate the aim vector and then call `allowPayload(player, "throw", payload)`.
- **Weapon fire** runs a much larger server-side reconstruction in `CombatService`: the claimed origin must be within `MAX_ORIGIN_OFFSET` (10.5 studs) of the character root, the direction must sit inside a 100-degree cone of the character's facing, a 2.5-stud muzzle raycast re-checks obstruction from the true head position, and the per-weapon interval `(60 / rpm) * 0.9 / max(0.5, 1 + fireRateBonus)` is enforced with latency slack.

That layering is intentional: the bucket is a cheap outer bound, while weapon-specific logic owns the semantics of a legitimate shot.

## What verifies this contract

`GF.Check` (§13 in the boot runner) calls `ensureRemotes()`, asserts every registered event and function exists with the right class, and asserts that every child of the remotes folder is registered. The **wire matrix** eval (`wire_matrix.luau`) goes further at runtime: it scans all `LuaSourceContainer` instances for `FireServer`/`OnServerEvent` usage and reports which declared remotes are actually fired and actually listened to, which is the only reliable way to catch a channel that exists but is dead. Plain text search is explicitly not trusted for cross-datamodel wiring.
