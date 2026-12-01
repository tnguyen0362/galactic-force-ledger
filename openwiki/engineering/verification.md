---
type: "Reference"
title: "Verification: boot checks, evals and Studio runners"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-b77b04869872cb915dd4f572
    resource: repo://.goal/evals/mission_geometry.luau
  - id: openwiki-source-95671c4027f4fff68fe84e41
    resource: repo://.goal/evals/seed_determinism.luau
  - id: openwiki-source-36c749c90439277d2837831e
    resource: repo://.goal/evals/wire_matrix.luau
  - id: openwiki-source-374c157c313d8852bb2b655e
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Test/AugmentChecks.luau
  - id: openwiki-source-589f10db043aa8add4728c6c
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Test/CheckRunner.luau
  - id: openwiki-source-be2ddf3658401cf1e6e5d8a6
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Test/DamageChecks.luau
  - id: openwiki-source-21655225a1e20bfd97f5fc1d
    resource: repo://tools/luau_qa.py
  - id: openwiki-source-083eee1aeced2b5147a6221c
    resource: repo://tools/verification/run_deathflow_verify.py
  - id: openwiki-source-9179a3b464f0606832b205f5
    resource: repo://tools/verification/studio_mcp.py
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Verification: boot checks, evals and Studio runners

This project treats "it works" as a claim that needs a measurement. Verification is layered by what each layer can actually prove:

| Layer | Runs where | Proves |
|---|---|---|
| `GF.Check` (`CheckRunner`) | Automatically at boot, and on demand | Config integrity, cross-references, spec conformance, remote registration, damage math |
| `DamageChecks` / `AugmentChecks` | Scratch models / synthetic profiles | Specific numeric behavior without a mission or player |
| `.goal/evals/*.luau` | Pasted into Studio via `execute_luau` | Determinism, geometry, wiring — things static inspection cannot settle |
| `tools/luau_qa.py` | Local Python | Static regression classes (use-before-declare, token drift, banned UI, dead attribute reads, syntax) |
| `tools/verification/run_*.py` | Local Python + live Studio | End-to-end runtime behavior with recorded evidence |

## The boot gate: GF.Check

`CheckRunner.run()` is called by `Main` immediately after remotes are created. It returns `{ ok, passed, failed, errors }`, and boot prints the pass count or warns with every error. Its sections:

1. **Every shared module requires successfully** — recursive over the `Shared` tree.
2. **Ten required config modules exist** (`Weapons`, `Enemies`, `Abilities`, `Classes`, `Difficulties`, `Missions`, `Economy`, `Augments`, `Requisitions`, `Monetization`).
3. **Ids are unique** per domain.
4. **Per-domain ranges** — positive damage/RPM/magazine/reload, valid fire modes, valid enemy tiers, ability cooldowns, difficulty reward and budget bounds.
5. **Cross-references** — class suggested weapon and ability exist; every difficulty has a payout row.
6. **Economy invariants** — rank XP strictly increasing, `rankForXp(0) == 1`, incomplete objective pays zero.
7. **Augments** — valid slot and applies values, non-negative cost.
8. **Monetization boundary** — live payments disabled, placeholder product id, disabled, non-random, granting a real requisition.
9. **Constants** — squad cap is 4, shield regen delay precedes health, sprint exceeds walk.
10. **Remotes** — every registered event/function exists with the right class, and no unregistered remote sits in the folder.
11. **Authored-spec conformance** — numeric values transcribed from the directive.
12. **Combat damage model** — `DamageChecks` runs against the real `CombatService.damageEnemy` path.

### Spec drift is published, not just logged

The conformance section compares config against transcribed spec numbers: eight weapons (damage, RPM, magazine, reserve, reload, falloff start/end/minimum), six ability cooldowns/radii/damage, and two boss HP values, plus a `Constants` block (walk/sprint speeds, roll charges and duration, health/shield maxima and regen, downed timeout, revive duration, extraction countdown, pity target/chance).

Every mismatch becomes a `spec drift` error and is also published:

- `workspace.GF_SpecDriftCount` — number of drifts.
- `workspace.GF_SpecDrift` — `label=got(want X) ; ...`, empty when clean.

The comments are unusually specific about *why*: `DownedTimeout` (45 vs required 60) and `ReviveDuration` (3.5 vs 3) drifted through every build because `Constants` was not covered, and rank/cost are deliberately **not** asserted because the authored table and prose list contradict each other. This is a checks file that documents its own exclusions.

## Focused batteries

`DamageChecks` is a behavior test, not a config assertion. It builds a scratch `Model` carrying only the attributes `damageEnemy` reads, then asserts the actual rules through the real code path:

- Unshielded body takes the full amount.
- A shield absorbs raw damage and leaves health untouched.
- The hit multiplier does **not** apply to shields (no ordinary head bonus on shield).
- The multiplier does apply to unshielded health.
- Armor applies to health only.
- Overflow consumes what the shield could not, then applies multiplier and armor.
- An area hit damages a multi-part target exactly once and not at all outside the radius (exercised through `CombatService.detonate`).

`AugmentChecks` is a separate battery for the augment v2 program: legacy socket migration is lossless, per-weapon resolution, clamps, generator statistics, resolver algebra, and lifecycle integrity. Unlike `DamageChecks`, it is **not** wired into `CheckRunner`; it is invoked manually with `require(game.ServerScriptService.GF.Test.AugmentChecks).run()`, which prints `passed`/`errors` counts.

## Paste-in evals

The `.goal/evals` scripts are designed for `execute_luau`, where no test runner exists:

- **`seed_determinism.luau`** — takes a 64-point surface profile of the built region, rebuilds terrain with the boot seed and compares exactly, then rebuilds with `SEED + 1` and asserts the profile differs, then restores and asserts it matches the original again. The different-seed case is what makes the check falsifiable: if both profiles matched, the generator would be ignoring its seed.
- **`mission_geometry.luau`** — two halves: edit-mode checks that mission geometry is seated on terrain (for example `TerrainService.groundSurface` agrees with a raw terrain raycast within 0.1 studs), and a play-mode half for the deploy → objective → extract loop.
- **`wire_matrix.luau`** — enumerates every `LuaSourceContainer`, scans sources for `FireClient`/`FireServer`/`FireAllClients`/`InvokeServer` and for `OnClientEvent`/`OnServerEvent`, then classifies each declared remote as `ORPHAN`, `LISTEN-ONLY`, or `FIRE-ONLY`. It also reports VFX functions that are defined but never called from outside.

The wire matrix exists because grep lies across DataModel boundaries: the file records that `script_grep` silently skips `ServerScriptService`, so a remote reported as "never fired" was in fact fired every shot. The correct instrument is a scan of live sources inside the DataModel.

## Static QA: luau_qa.py

`tools/luau_qa.py` is deliberately token/regex based rather than a full parser. It targets regression classes that repeatedly reached playtests:

- Locals/functions referenced textually before declaration.
- Missing design-token keys, UI component APIs, and menu-shell APIs.
- Client remote references with no server creation or canonical registration.
- Banned `UICorner` usage.
- `GF_*` workspace attribute reads with no write anywhere in the mirror.
- Real `luau.exe` syntax errors, while filtering the expected runtime noise from running without the `game` datamodel.

Exit status is 1 when any ERROR finding exists; WARN-only runs exit 0. It is a lint, not a proof: it catches shape-of-code mistakes, not behavior.

## Runtime verification runners

`tools/verification/studio_mcp.py` is a small JSON-RPC client for the Studio MCP server: `initialize`, `list_robots`/`wait_for_studio`, `execute` (with a datamodel selector such as `Edit` or `Server`), `start_play`/`stop_play`, console reads, and screen capture. Around it sit nine `run_*_verify.py` runners (aiming, audio, combat, death flow, enemy animation, redeploy, sensitivity, supply, ticket deathflow) that drive a live session, sample server attributes and client state, take captures, and append a structured check log. They write into `evidence/<build>/raw/`, which is why the evidence archive contains both numbers and frames.

The important limitation: code executed through `execute_luau` runs in a **different module registry** from the game VM, so it cannot stimulate real AI or read live module state directly. That is why the in-game dev bridge exists (see [[openwiki/engineering/studio-deploy.md]]) and why probes read workspace attributes instead of module tables.

## What this system does not prove

- It does not prove playability or visual quality; those require playtests and the visual review ledger.
- The static QA checker cannot understand Luau semantics.
- Spec conformance only covers the numbers someone transcribed; unlisted values can still drift.
- `AugmentChecks` is manual, so it can be skipped.
- The wire matrix reports declared remotes only — it cannot see channels created outside the registry.
