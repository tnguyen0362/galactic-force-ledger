# 10. Tactical placement design — making geography feed gameplay

2026-11-30, alpha. Owner-approved priority: objective placement that reads terrain geometry.
This is the design proposal for the in-engine work, grounded in the offline measurement below.

## The measured tactical inventory (offline, tactical_scan.py)

Per-foundation tactical profiles of the top-12 flat-pad candidate objective sites.
Metrics: exposure (fraction of 200-stud ring positions with clear LOS), overwatch
(elevated positions within 400 studs with LOS to the pad), lanes (of 32 radial directions,
how many penetrate 600+ studs without hitting sustained impassable slope).

| foundation | exposure | overwatch | lanes | tactical character |
|---|---|---|---|---|
| fv1 Teton | 0.80 (min 0.25) | 83 (max 191) | 31 | open basin, but concealed pockets exist |
| fv2 ridges | 0.74 | **130 (max 326)** | 28 | ridge-dominated — overwatch everywhere |
| fv3 alpine | 0.86 | 144 | 26 | exposed, channeled |
| fv4 massif | 0.80 | 78 | 29 | split personality, moderate everything |
| fv5 butte | 0.79 | 88 | 28 | moderate |
| fv6 bowl | 0.85 (min 0.12) | 99 | 29 | mostly open, rare deep-concealment pads |
| **fv7 caldera** | 0.66 | 87 (max 193) | 32 | floor totally open; rim overwatch commands it — siege geometry as designed |
| fv8 canyon | 0.79 | 144 | 25 | fewer lanes — channeled approaches |
| fv9 glaciated | 0.74 | **153** | 24 | fewest lanes, most overwatch — ambush geometry |
| **fv10 sandhills** | 0.65 | 28 | 32 | low overwatch — concealment terrain |
| **fv11 coast** | **0.95** | 15 | 32 | extremely exposed beachhead — nowhere to hide |
| **fv12 dunes** | 0.80 (min 0.06) | **0** | 32 | zero overwatch anywhere; some pads deeply swale-hidden |

## The two findings that drive the design

1. **Within-foundation variance is as large as between-foundation variance.** fv1 exposure
   ranges 0.25-0.80+ across its own pads. Site selection WITHIN a mission matters as much as
   which foundation hosts it — placement logic is the leverage, not just geography choice.
2. **The new foundations measurably deliver their intended personalities.** fv7's rim really
   does command the floor (overwatch max 193, all lanes open). fv12 really has zero overwatch.
   fv11 really is an exposed beachhead. Geography-as-texture is now a real, quantified knob.

## Proposal: three implementation stages

### Stage 1 — per-site tactical profiles in TerrainAnalysis (the core)

After `analyze()` builds the sites list, compute per site (bounded one-time generation cost,
analysis-resolution LOS sampling, ~100 sites):
- `exposure`: LOS ring fraction at 150-250 studs
- `overwatch`: count of elevated LOS positions within 400 studs
- `lanes`: open-direction count of 32
- `concealedApproach`: does at least one LOS-broken route exist from lowland to this site
  (the strategic-choice guarantee — players can always choose stealth if it exists)

Pure additive data — no behavior change yet. Emit to workspace attrs for probe verification.

### Stage 2 — profile-aware placement in OperationFamilies.frame

Mission families declare tactical requirements; site selection scores against them:
- stronghold-type primaries (SABOTAGE etc): moderate lanes (defensible but assaultable),
  overwatch present, low-mid exposure — the enemy holds real positions
- extraction: HIGH exposure + open lanes — the all-directions last stand
- deploy: low-exposure insertion, guaranteed concealedApproach toward the primary axis
- intercept-type: primary adjacent to a lane corridor (chokepoint-adjacent)

The deploy/primary pairing must verify a concealed route exists between them — if none does,
re-pick. This is the load-bearing constraint for the hunt/evasion design: evasion is only
fair if the terrain physically permits it, every mission.

### Stage 3 — foundation weighting per mission type

Guardian-objective missions weight toward fv4/5/6; hunt missions toward fv2/8/9; open assault
toward fv11/12; siege set-pieces toward fv7. One table — geography becomes the texture knob
the inventory recommended.

### Explicitly deferred

- Per-family spatial skeleton variety beyond the shared frame (bigger lift, separate design)
- Installation stamp dressing (Layer 4 contract — after placement is geometry-aware)
- Debug visualization (stamp footprints, route graphs) — build when stamps land

## Verification path

Stage 1 is measurable offline-first: the Python analyzer (this repo, tactical_scan.py)
already replicates the metrics, so in-engine numbers can be validated against known
foundations without playtesting. Stage 2 is probe-verifiable via workspace attrs per mission.

## Stage 1 implementation notes (2026-11-30, shipped)

`TerrainAnalysis.computeTacticals(analysis, sampler, maxSites=80, yieldEvery=6)` runs in the
async post-analysis task in GeographyService; results on each site + `analysis.tacticals`
summary + `GF_GeoTact*` workspace attrs. Offline-verified design decisions:

- **LOS reads the full-resolution sampler, not the analysis grid.** At 40-stud cells real
  terrain folds vanish — grid-based exposure discriminated nothing. 15-stud stride world-space.
- **Exposure ring is 400 studs, not 200.** At 200 open terrain reads uniformly 1.0.
- **Lanes use Luau-inclusive ranges** — penetration target is 15 cells of 40 (600 studs).
- Measured discrimination (80 top-score sites per foundation): lanes fv1 31.4 vs fv9 12.8;
  overwatch mean fv9 18.2 vs fv12 0.0 (dunes really have none); concealedApproach fv7 0.34
  (crater walls) vs fv1 0.00. Within-foundation discrimination exists on reliefful terrain.
- **Known limitation: metrics are terrain-only.** fv1's basin is genuinely uniformly exposed
  in terrain terms — its real concealment comes from jungle vegetation, invisible to these
  metrics. Vegetation-aware concealment is a biome-layer question, deferred to stage 2+.
- Cost: ~0.5-0.7s per 80 sites in the Python transliteration; in-engine it runs incremental
  (yield every 6 sites) inside the post-boot async task, invisible to players.
