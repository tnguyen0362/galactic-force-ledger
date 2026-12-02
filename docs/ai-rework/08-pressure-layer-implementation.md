# Pressure Layer Implementation Runbook (2026-12-01)

Owner directive: implement ALL THREE HD2-pressure items offline in the mirror while Studio is
closed. No progress reprompts. When Studio reopens: inject, verify live, save. This doc is the
continuity insurance — resume mechanically from here after any compaction.

## The three items (from 07-helldivers-mass-combat-case-study.md steal-list)

1. **Post-objective pressure surge** — after the primary completes, pressure multiplies.
   HD2: patrol interval x0.275 (~3.6x faster). GF already has extraction-phase wave escalation
   (phaseScalar extraction=1.25) but nothing reacts to objective completion itself.
2. **Patrol system v1** — the ambient layer. Timer-driven squads that exist in the world and
   walk across it, independent of player noise. THE big structural piece.
3. **Heat zones** — spawn-rate pressure radiating from objectives + extraction point.
   Full strength within 50 studs, linear falloff to zero at 150, up to +50% rate. Extraction
   always radiates. Objective stops radiating when garrison dead or objective complete.
   Implemented as part of PatrolService, not standalone.

NOTE: steal-list item 2 (interruptible reinforcement flare) is ALREADY BUILT — ReinforcementService
implements the whole channel/flare/gunship loop. Do not rebuild.

## Architecture facts learned (verified in code)

- `EnemyService.spawn(enemyId, position)` -> Model — the spawn primitive. Live enemies in
  Workspace.ActiveActors (models with GFEnemy attr).
- `NPCSquads.composeWave({phase, escalation, difficulty, maxCost, maxMembers, playerCount,
  sizeHint, seed})` -> members, cost. Use phase="recon", small maxCost for fodder patrols.
- `NPCSquads.setMission(model, {kind, objective, origin, reason, phase, arriveRadius, state,
  issuedAt})` — squads TRAVEL to objective (relocate pace far, combat pace near), search
  18-28s spiral on arrival, then mission.state="complete" and fall back to territorial patrol.
  Combat perception preempts mission movement (they fight when they see players). THIS IS THE
  PATROL MOVEMENT PRIMITIVE — a patrol is just a squad whose objective keeps getting re-issued.
- EncounterDirector wave pipeline: telegraph -> pendingWave -> spawn at origin found by
  findWaveOrigin (LOS/concealment rules). Waves teleport INTO combat — different beast from
  ambient patrols. PatrolService must NOT use wave telegraphs (patrols are ambient, not announced
  per-spawn; Voss may occasionally call contacts).
- Mission state: State.getMission() -> {difficulty, objectiveComplete, ...};
  workspace attrs: GF_InMission, GF_ObjectiveComplete(? verify exact name — progress is
  GF_ObjectiveProgress 0-100, stage GF_ObjectiveStage), GF_ExtractionCalled,
  GF_EmergencyExtraction.
- GeoGen anchors published in console; TerrainAnalysis anchors lz/objective known — check for
  workspace attrs or MissionSites query API for outpost positions.
- Population caps: ReinforcementService POPULATION_SOFT_CAP=26; EncounterDirector MAX_ACTIVE
  per difficulty + MISSION_SPAWN_BUDGET. Patrols must respect caps.
- HD2 calibration numbers: safety bubble 85m, spawn band 95-140, despawn 175m+, post-objective
  x0.275, heat falloff 50->150, player-count interval multipliers 2p x0.83 3p x0.75 (infer 4p ~x0.66).
  HD2 solo baseline 240s at L4 — GF missions are 15min, tune baseline ~150s Normal solo.

## Implementation checklist

- [x] PatrolService.luau (new) — timer bucket, spawn-band positioning with outpost orientation,
  waypoint re-issue loop, despawn logic, heat model, post-objective surge multiplier, pop-cap
  respect. Publish diagnostics as GF_Patrol* attributes. DONE — committed 77b6913.
- [x] Boot wiring — PatrolService.start() in Mission.luau after AppearanceService.start()
  (self-gates on GF_InMission). DONE.
- [x] Surge wiring — patrol interval x0.3 post-objective (built into currentInterval);
  EncounterDirector one-shot surge (alert+35, phase assault, next wave pulled, +2 tokens,
  Voss line, GF_PressureSurge attr, reset in beginMission); ReinforcementService cooldown
  halves post-objective via cooldownSeconds(). DONE.
- [x] GFDevBridge patrolprobe/patrolforce verbs. DONE.
- [x] Commit + push mirror. DONE (77b6913).
- [x] Static syntax verification — luau-analyze clean on all 5 touched files (only
  platform-global noise, no syntax errors, no new type errors).
- [ ] WHEN STUDIO REOPENS: inject into BOTH places' Edit datamodels:
      ServerScriptService/GF/Services/PatrolService.luau (NEW module — must CREATE the
      ModuleScript, not just set Source), Services/EncounterDirector.luau,
      Services/ReinforcementService.luau, GF/Mission.luau, GF/GFDevBridge.server.luau.
      Playtest-verify per protocol below. Save both places. Report.

## Verification protocol (execute when Studio reopens)

1. Inject the 5 files into the Missions Edit datamodel: run gf-inject/inject_pressure_layer.lua
   via execute_luau in the Edit datamodel (one shot: creates the PatrolService ModuleScript
   correctly — it must be CREATED, not just sourced — and sets all other sources).
2. Start playtest in Missions instance. Console must show no require errors.
3. Wait for arrival release (player on ground). GFDevCmd "patrolforce|" → expect
   "force=spawned_N". Then "patrolprobe|" → GF_PatrolsSpawnedTotal>=1, patrolBodies>=2,
   closestPatrol position 95-140 studs from player.
4. Watch 30-60s: patrol should WALK (positions change between probes) toward fuzzed player
   ground. Verify no console errors.
5. Teleport player far away / let patrol despawn logic run (or skip — slow).
6. Surge test: set GF_ObjectiveComplete=true via devbridge or complete objective naturally →
   expect GF_PressureSurge=true, Voss line, alert spike (GF_ThreatAlert), patrol interval
   shrink (observe spawn cadence in probes over minutes).
7. Heat test: move player within 50 studs of extraction anchor → spawn cadence should rise.
   (Indirect — verify via interval timing; acceptable to verify statistically over several spawns.)
8. Save Missions place. Then inject same files into Playtest1 Edit datamodel (lobby must have
   identical service code or split-booted missions diverge) and save Playtest1.

## Deferred deliberately (documented decisions)

- Wave spawn-bubble calibration (65→85) — SKIPPED: GF waves already use strict LOS validation,
  strictly stronger than HD2's band-only rule. Bubble size matters less.
- ~~Garrison-dead heat gating~~ — IMPLEMENTED (933a290): objectiveContested() census, any live
  hostile within 120 studs of the objective anchor keeps it contested; cleared base = dead aura;
  re-occupied ground re-ignites.
- Fabricator/nest producers — separate large item depending on stronghold layer, NOT in scope
  of the approved three items.
- Patrol long-leg pathfinding over 300+ studs may degrade to straight-line if waypointsFor
  fails — mitigated by 180s stale-leg re-issue. Observe in verification.

## Reconnaissance findings (2026-12-01 offline pass)

- STRATAGEM LAYER EXISTS — my verbal HD2 comparison undersold it. AbilityService implements:
  Tactical Airstrike (full aircraft silhouette + flyover + 3-impact bomb line + per-target
  damage cap), Orbital Precision Strike, Orbital Lance, Automated Sentry, Dome Shield,
  Reflective Barrier — rank/cost gated in Configs/Abilities.luau. The HD2 gap is feel/ritual
  (combo input, throw physicality, shared loadout texture), NOT existence. Deprioritize.
- MASS: reinforcement cap is base 16+4/player scaled by difficulty, garrisons sit OUTSIDE it —
  real concurrent counts are higher than the "~16" the comparison claimed. Tuning dials added:
  GF_ReinforcementCapOverride (absolute), GF_ReinforcementCapMultiplier (scaling). Playtest
  measurement decides the real cap, not a guess.
- StationPods mystery: mirror HAS Services/StationPods.luau but BOTH live places error
  "StationPods is not a valid member" at Main.luau:37 every boot. Mirror/live divergence —
  the mirror export is stale for this module or it was deleted live without re-export.
  HARMLESS (pods work — built elsewhere, "station pods online" prints) but needs
  live investigation when Studio reopens: does the module exist in either live place?
  If yes: re-export mirror. If no: decide whether Main.luau's chain matters at all
  (evidence: everything starts anyway via Mission.luau — Main may be vestigial).
- MinigameOverlay infinite yield + Died-parent-NULL warnings: pre-existing console noise,
  uninvestigated, low priority.

## Verification protocol additions

- Tuning dials live-testable mid-mission: GF_PatrolIntervalOverride (seconds),
  GF_PatrolTargetOverride (concurrent cap), GF_ReinforcementCapOverride/Multiplier.
  Try cap multiplier 1.5-2x solo and watch client frame feel — THE mass measurement.

## LIVE VERIFICATION RESULTS (2026-12-01 — Missions v307, Playtest1 v995)

VERIFIED LIVE:
- Patrols spawn on force + natural cadence; patrolforce verb => spawned_5
- Patrols WALK: positions tracked over 55s, members moved 19-48 studs per 20s window,
  converging on fuzzed player ground exactly as designed (T0/T1/T2 position series)
- COMBAT VERIFIED VISUALLY: patrol engaged and DOWNED the test player — capture shows
  Ascendancy rifleman point-blank + DOWNED/AWAITING-REVIVE screen + live HUD
- Post-objective surge: GF_ObjectiveComplete=true => GF_PressureSurge=true in 1.0s
- Boot chain completes clean in BOTH places: services online, zero degraded, pods online

CRITICAL FINDING fixed during verification (bigger than the pressure layer itself):
Main.luau died at line 37 requiring StationPods EVERY boot in the Missions place —
Vitals/Combat/Movement/EnemyService.start() NEVER ran there. Enemy brain Heartbeat loops
connect inside start(); every enemy in every mission boot was an inert shell. First patrol
verification exposed it (zero reaction to a player 25 studs away in the open). Fixed by
boot-require isolation in Main.luau + StationPods restoration. See commit bad13e8.

Place divergences discovered + repaired: Playtest1 lacked NPCOperations entirely (required
by EncounterDirector AND EnemyService — injecting current code without it broke the station
build until NPCOperations was added); ReinforcementService absent in Playtest1;
StationPods present in Playtest1 but absent in Missions. Both places now carry the mirror
closure. LESSON: before injecting into a drifted tree, diff the module list.

OPEN OBSERVATIONS for production playtest:
- RESPAWNS showed 0 in one direct-run boot HUD capture (was 4 in a prior boot) — watch it
- Heat-zone statistical cadence effect: not directly measured (indirect design, acceptable)
- Patrol despawn beyond 175 studs: not observed in-session (needs longer observation)
- Band-distance at spawn: closest observed 106 studs post-movement, plausible but not exact

## Verification environment cheatsheet

- Studio instances (re-list before trusting): Missions be06ca0a-9bc9-4ad1-ae2f-ab97c0540522
  (placeId 13785118418), Playtest1 922a5b61-55bb-4bef-b3b5-efa7f8fd0e39 (placeId 120646942844931).
- Injection: serve file from C:\Users\tnguy\gf-inject on localhost:8921, execute_luau in Edit
  datamodel: HttpService:GetAsync then target.Source = body. Playtest must be STOPPED to inject.
- execute_luau runs in separate VM — server actions need GFDevBridge (workspace attr GF_DevCmd
  = "verb|args", read GF_DevResult; verbs: ping, teleport, spawn, wave, extraction, exprobe...).
- Cross-place teleports DO work in Studio playtests — full loop testable end-to-end.
- save_place MCP tool saves to cloud. ALWAYS verify session freshness before saving
  (stale-window clobbering incident 2026-12-01).
