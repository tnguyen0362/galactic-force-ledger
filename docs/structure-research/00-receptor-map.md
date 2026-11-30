# 00b — Receptor map: where case-study translations plug into the existing codebase

Date: 2026-11-30. Author: epsilon. Purpose: the synthesis is only useful if every translation
names its insertion point. This is the verified map of what exists TODAY in the receptor
systems — checked in the mirror, not assumed.

## Reinforcement / alert economy (EncounterDirector + OperationService)

EXISTS and is live:
- Theater-level alert system: `alert` 0–100 with tiers Investigating (15+) / Mobilizing (40+) /
  Lockdown (70+), published to `GF_ThreatAlert` / `GF_AlertSource` attributes
  (EncounterDirector.luau ~line 30-150). Gunfire raises alert (`lastGunfireAlarmAt`);
  alert decays at 2/s (0.8/s in lockdown). Reinforcement token refill scales with alert.
- Reinforcement throttle channel: `GF_ReinforcementCut` attribute — consumed at
  EncounterDirector.luau:212. Written by OperationService fireConsequence (0.45 when a
  comms-relay destroy objective completes) and by OptionalService (0.75, cleared after).

MISSING (the Far Cry / HD2 gap):
- No INSTALLATION-level alarm. Alert is global/theater — a shot fired anywhere raises the
  whole map's temperature. Nothing spatial: no per-base reinforcement trigger, no local
  alarm object, no "the stronghold calls its own reinforcements unless you cut its relay."
- No reinforcement VECTORING tied to installations: reinforcements don't spawn from or
  respond to specific sites; the economy is zone-based.

## Physical coupling between sites (the Planetside 2 gap)

- CONQUEST_THRONEFALL-style dependency exists ONLY in the objective DAG: capture refuses
  with hint "The stronghold shield is still active" until the shield-generator node completes
  (OperationService.interact requiresMet check).
- `GF_StrongholdShieldDown` is written on completion but has ZERO consumers — and there is
  no physical shield anywhere. No shield mesh, no barrier, no effect. The coupling is purely
  conceptual: a quest gate, not a physical system.
- No inter-site physical relationship exists at all: sites don't know about each other.

## Garrison / manning (the Ghost Recon gap)

- Garrison spawn: naive ring at r = 14 + (idx%3)*6 around node.position, even angular spread
  (OperationService.luau ~971-981). Composition scales with siteType/difficulty/circumstance.
  Elimination targets spawn on an even smaller ring (r=12) with a terrain raycast for Y.
- Enemy squad AI exists with real tactics: squads hold contact 50-60s, bounding overwatch
  alternates Overwatch/Advance, patrol wedge, flanker roles (claude's tactics pass, bus).
- NOTHING ties spawns to built fortifications. The builders know where their nests/towers/
  gates are; the spawner never asks.

## Noise propagation (the Far Cry stealth-cascade receptor)

- Theater alert covers "shots heard" globally. No per-enemy or per-squad alertness states
  tied to installation zones documented in the receptor services. claude's AI pass added
  contact memory (50-60s sticky) — that's combat-state, not alertness-state.

## Destruction / aftermath (the HD2 receptor)

- GFStructure + GFIntegrity attributes on destructible cores (emitter core 400, gun breech 500)
  wire into the shared combat pipeline; GFDestroyed completes objectives. EXISTS and works.
- NO aftermath: no rubble swap, no fire, no plume, no persistent wreck. Kit_Ascendancy_Rubble
  exists in the library unused.

## Orientation (the cheapest receptor)

- MissionSites.build accepts opts.yaw; OperationService.activate never passes it (line 869).
  The entire construction library is already correct under rotation — single insertion point.

## Validation (the DRG receptor)

- TerrainAnalysis computeTacticals exists and is live-verified: per-site exposure/overwatch/
  lanes/concealed-approach. Placement consumes it (stage 2). Nothing validates POST-BUILD:
  no entrance reachability, no interaction clearance, no spawn validity, no debug viz.

## Insertion points summary (for the synthesis)

| translation target | insertion point | friction |
|---|---|---|
| orientation | OperationService.activate — pass yaw per node | trivial |
| spawn markers | MissionSites builders emit markers; OperationService garrison loop reads them | moderate |
| per-installation alarm | new site-level alert object; EncounterDirector zones keyed to sites | moderate-large |
| physical coupling | shield projection part on stronghold + capture gate checks physical state | moderate |
| destruction aftermath | GFDestroyed listener already wired — attach visual swap | small |
| validation harness | post-build pass in activate + debug viz attr flag | moderate |
| loot scan fix | LootService.scanSites recurse into OperationSites | trivial |
