---
type: "Reference"
title: "Galactic war: strategic layer"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-380528db19e35a29818277e6
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/Campaign.luau
  - id: openwiki-source-77f41074cf37a3dec4949c10
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/Configs/WarOperations.luau
  - id: openwiki-source-939ee4b9437045829fcd40b3
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/WarModel.luau
  - id: openwiki-source-5bece20bf86b8fbe40de83ea
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/GalacticWarService.luau
  - id: openwiki-source-53662faf6232d5f0c4f8f704
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/GeographyService.luau
  - id: openwiki-source-1eec27d01577bbe0fa777fd1
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/WarStateService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Galactic war: strategic layer

Two layers currently coexist above the mission:

1. **Legacy scalar campaign** (`GalacticWarService`) — win/loss counters and per-territory liberation points, persisted as one `GF_War_v1` record.
2. **Authoritative multidimensional state** (`WarStateService` + `WarModel`) — a five-component region state per territory, integrated forward in time and persisted per region.

The second is the target architecture; the first still feeds the war table's simple counters during cutover. Both are documented here because the UI reads both and the mission template binding is shared.

## Geography: eight territories, two per biome

`Campaign.Territories` defines the map: `VerdantReach`, `ThornBasin` (forest), `AshenDivide`, `RedMesa` (ash), `Frostline`, `WhiteRidge` (frost), `IronMarch`, `FoundryBelt` (iron). Each territory carries:

- `biome` (ecology/palette),
- optional `biomeOverride` (WhiteRidge is Teton valley re-dressed as alpine Tundra),
- `foundations` — the **geographical foundation pool** its missions generate from (`fv1`…`fv12`),
- `neighbors` — the connected graph.

The foundation binding is the important part. Every territory pins the real-world landform pool it can generate; the geo seed still varies rotation, mirror, height scale, and layout, but "a planet is a place you learn." `GeographyService` reads the same attribute chain (`GF_FoundationPool`) for both **biome derivation** and **terrain generation**, so ecology and landform cannot diverge. `geoBindingForRegion` returns a territory's foundation pool and override; `regionForOperation` maps operation ids back to regions.

Legacy campaign points use `Campaign.pointsFor`:

```
round(10 * difficultyWeight * familyWeight * (1 + 0.20 * (P_qualified - 1)))
```

with a cold-start target of 200 points and a 72-hour defense phase cadence.

## The region state model

`WarModel` holds the dynamics as a pure module. A region is `x = {E, L, H, I, S}`, each in [0,1]:

| Component | Meaning |
|---|---|
| `E` | enemy (Ascendancy) strength |
| `L` | friendly logistics |
| `H` | human presence / hold |
| `I` | industrial capability |
| `S` | security |

The file is explicit that it is the production port of a validated Python reference, with a **validation gate**: it must diff-match the Python reference on seeded trajectories before production use, and parameters live in the validated registry (`params_v1.json`) mirrored into `PARAMS`.

## Dynamics

`stepRegion(reg, p, dt, indBoost, netLog)` is the single source of truth for endogenous change, and both the theater-wide step and the persistence integration call it so semantics cannot drift:

- **Reinforcement** `rE` relaxes toward `E_cap * L_eff`, where `L_eff` blends own logistics with network logistics (`net_kappa`).
- **Logistics** `rL` grows toward `L_cap`, scaled by industrial boost.
- **Industry** `I` decays at `rI`.
- **Human presence** `H` decays at `rH` plus a contest term `contest_rate * E * max(0, 1 - S)` — enemy strength erodes presence unless security shelters it.
- **Security** `S` relaxes toward `sec_ceiling * H`.

Coupling inputs are computed from a region's neighbors: `indBoost = 0.6 * own industrial + mean(0.5 * neighbor industrial * neighbor L)`, and `netLog = mean(neighbor industrial * neighbor L)`.

Counteroffensives are a state-dependent hazard:

```
lambda = lambda0 * (0.5 + 1.5H) * (0.1 + 0.9E) * (0.2 + 0.8L) * (1.3 - 0.8S)
```

with an event surge in `E`/`L` and damage to `H`/`S` mitigated by security. The RNG draws are passed in by the caller so the persistence layer owns deterministic seeding.

Contributions apply a per-operation effect vector `b` scaled by difficulty weight, `contribution_scale`, and a caller-computed squad multiplier, plus small universal attrition/presence terms.

Classification is memoryless on raw state — `established_superiority`, `gf_offensive`, `contested_theater`, `human_infiltration`, `ascendancy_dominance` — wrapped in a **48-hour hysteresis** so a status must persist before adoption. Operation availability then depends on status and family (`Elimination` needs enemy strength, `Sabotage` needs logistics or enemy presence, `Recovery` checks industry/hold, `Defense` checks hold/security, `Conquest` checks hold/security).

## Persistence and exactly-once contributions

`WarStateService` implements an authority-free lazy-integration design:

- **Per-region DataStore keys** (`GF_War2_c1_<region>`), plus a separate meta record for campaign seed and adaptation levers.
- **Integration inside `UpdateAsync`** — each read integrates the region forward to `nowSec` inside the atomic transform, capped at `MAX_CATCHUP_HOURS = 24 * 45` so a long-dormant campaign cannot produce an unbounded loop.
- **Deterministic counteroffensive seeding** — each hour window's RNG derives from an FNV-1a-style hash of campaign seed, region id, and window index, so replaying the same window against the same state produces the same events.
- **Neighbor coupling is piecewise constant** — neighbors are read with direct `GetAsync` *before* the transform (transforms cannot yield), then frozen for the integration.
- **Exactly-once contributions** — `recordOperation` checks a per-region `recentOps` ring of the last 200 `uniqueOpId`s *inside* the atomic transform; a duplicate aborts the write by returning `nil`. The operation must also be bound to that region and use a valid difficulty, or it is rejected.
- **MemoryStore snapshot cache** for fan-out reads, plus `GF_WarState_<region>_E/L/H/I/S/Status/T` workspace attributes for the UI and probes.

An adaptation pass aggregates decayed per-region activity into a theater activity rate and moves two bounded levers: `g` (scales enemy recovery, reinforcement, and counteroffensive frequency) and `sc` (scales contribution effect). The comment is careful that these are inputs, never changes to contest or security semantics.

## The template → operation seam

`WarOperations` binds game mission templates to Theater of War operation instances. `ByTemplate` maps each template to its **primary** operation (for example `SABOTAGE_RELAY → SEVER_SIGNAL`, `CONQUEST_THRONEFALL → THRONEFALL`), and `TemplateFor` maps operation instances back to templates. `FIRST_SPEAR` is deliberately unmapped: training operations do not move the war.

The header calls this a **transition seam**: region resolution currently uses each template's primary binding, until the deploy flow becomes region-aware. At that point resolution becomes exact per deploy and this table shrinks to family metadata. Operation ids are persistence keys and must not change.

## Legacy campaign contributions

`GalacticWarService` still owns the simple counters and the liberation points the war table displays:

- `recordMission(template, success)` increments wins/losses and per-template counters, then persists.
- `awardCampaignPoints(missionId, difficulty, family, pqualified)` is **exactly-once per mission id** via `processedMissions`. Points commit at primary success, not at extraction, because a squad that completes the objective and then loses the dropship still won that operation.
- Points land on the rotating active front (the first contested battlefront), and reaching 100% flips the territory to `Human`, clears its battlefront flag, and opens a neighbor as the next front.

That is a prototype simplification — missions are not yet territory-keyed — and it is labelled as such in the source.

## What the player sees

The station war table and galaxy map read a compact snapshot: `GF_WarStatus`, `GF_WarSector`, `GF_WarScore`, `GF_WarWins/Losses`, `GF_WarTerritories` (a `region:progress:state[:FRONT]` string), `GF_WarFronts`, and `GF_WarSnapshotAt` from the legacy layer; `GF_WarState_<region>_*` from the authoritative layer; and `GF_WarContribution` / `GF_WarPoints` in the debrief.

See [[openwiki/systems/extraction-and-settlement.md]] for how the debrief contribution is computed, and [[openwiki/systems/station-and-squads.md]] for the surfaces that present it.
