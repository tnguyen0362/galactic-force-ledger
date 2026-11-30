# 11. Playtest verification runbook — stage 1+2 tactical placement

2026-11-30 alpha. READY TO EXECUTE — written because session memory ran out before injection.
Next session: execute these steps in order, no design work needed.

## Preconditions

- Playtest1 Studio instance open (placeId 120646942844931) — confirmed running, Edit mode.
- Roblox_Studio MCP connected. Tools: execute_luau, start_stop_play, get_console_output,
  search_game_tree, inspect_instance. Every call needs studio_id (list_roblox_studios).
- NEVER save_place, NEVER publish. Injection lives in the edit session only; owner publishes.

## Step 1 — inject the 4 changed scripts into Playtest1 Edit datamodel

Mirror sources of truth (local files):
- ServerScriptService/GF/Services/TerrainAnalysis.luau   (computeTacticals + heights grid)
- ServerScriptService/GF/Services/GeographyService.luau  (hookup + GF_GeoTact* attrs + fv10-12 registry)
- ServerScriptService/GF/Services/OperationFamilies.luau (tactical frame placement)
- ServerScriptService/GF/Services/OperationService.luau  (one-line: passes meta.family to frame)

Method: execute_luau per script — read Script.Source, then set to mirror content. Embed file
content as Luau long string [==[ ]==] (verify no ]==] in file first; escape if needed).
Target instances: ServerScriptService.GF.Services.TerrainAnalysis etc. — verify paths first
with search_game_tree(path="ServerScriptService.GF.Services").
NOTE: if Studio place scripts differ from the pre-edit mirror baseline (unsaved owner work!),
diff first — do NOT blind-overwrite. The mirror may lag the place. Check e.g. line counts.

## Step 2 — (optional, for new-landscape testing) inject terrain data chunks

fv7 replacement + fv10/11/12 = 144 chunk files in GF/Bake/Data (fv7_d00-d35 overwritten,
fv10/11/12_d00-d35 new ModuleScripts). Heavy — only needed to test NEW geography; tactical
verification works on existing fv1-fv9. Skip unless owner asks.

## Step 3 — automated playtest verification

1. start_stop_play (server playtest) on Playtest1.
2. Wait for boot, then execute_luau in Server datamodel:
   - force terrain generation or wait for it; then read workspace attrs:
     GF_GeoFoundation, GF_GeoValidationPass, GF_GeoAnalyzed, GF_GeoTacticals,
     GF_GeoTacticalsMs, GF_GeoTactExposureMean, GF_GeoTactOverwatchMean,
     GF_GeoTactLanesMean, GF_GeoTactConcealedFrac
   - EXPECT: Tacticals=80, means in the offline-measured ballpark per foundation
     (fv1: exposure~1.0 ow~6 lanes~31 concealed~0; fv9: lanes~13 ow~18).
3. Generate an operation (whatever the test harness/console command is — check
   EncounterTestHarness or MissionServer boot logs) and inspect objective positions vs
   the sites' tactical profiles: stronghold primaries should sit on concealedApproach=true
   sites with overwatch>0 when available.
4. get_console_output — scan for errors/warnings in TerrainAnalysis/GeographyService.
5. Report: attrs snapshot + placement decisions + any errors. Then STOP playtest.

## Step 4 — report to owner

Plain-language verdict: machinery works/doesn't, objectives land in sensible spots or not,
what tuning the weights need (0.6 concealed tolerance, exposure weights).
