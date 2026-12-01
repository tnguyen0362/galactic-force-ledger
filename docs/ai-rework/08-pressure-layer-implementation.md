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

- [ ] PatrolService.luau (new) — timer bucket, spawn-band positioning with outpost orientation,
  waypoint re-issue loop, despawn logic, heat model, post-objective surge multiplier, pop-cap
  respect. Publish diagnostics as GF_Patrol* attributes.
- [ ] Boot wiring — start PatrolService in the mission-place boot chain (find where
  ReinforcementService/EncounterDirector start — Mission.luau or Main chain).
- [ ] Surge wiring — patrol interval x0.3 post-objective; ALSO small EncounterDirector touch if
  evidence shows objective completion doesn't raise pressure before extraction is called.
- [ ] Commit + push mirror.
- [ ] WHEN STUDIO REOPENS: inject PatrolService.luau into BOTH places' Edit datamodels
  (ServerScriptService/GF/Services/), plus any modified files (Mission.luau boot wiring,
  EncounterDirector). Playtest-verify: patrols spawn in band, walk waypoints, engage on contact,
  despawn when far, surge post-objective. Save both places. Report.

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
