# Geogen foundation inventory (2026-11-30, alpha)

Offline decode + measurement of the baked heightfields in `ServerScriptService/GF/Bake/Data`.
Decode mirrors `GeographyService.luau` byte-exactly; passability mirrors `TerrainAnalysis.luau`
(slope < 0.75 at 40-stud resolution = infantry limit; flat pads = slope < 0.22 + locally level).
Hillshade renders: `gf-research/terrain/renders/` (contact_sheet.png shows all ten).
Grids + stats cache: `gf-research/terrain/grids/`, `foundation_stats.json`. Decoder/analyzer:
`gf-research/terrain/decode_foundations.py`, `analyze_foundations.py` — rerunnable.

## Critical data finding

**bfh and fv1 are byte-identical heightfields.** The fallback heightfield IS the Teton crop.
Implication: the deterministic fallback (fv3→fv4, fv7→fv8) is the only true fallback behavior;
"bfh fallback" and "fv1" are the same battlefield. If a distinct procedural fallback was ever
intended, it does not exist.

## Measured character table

| id | passable% | largest conn. | flat% native | steep% | flat pads | pad clusters | openness (studs) | relief | validation |
|---|---|---|---|---|---|---|---|---|---|
| fv1 | 0.93 | 1.00 | 0.49 | 0.01 | 4927 | 60 | 222 | 1132 | pass |
| fv2 | 0.84 | 0.96 | 0.29 | 0.04 | 2271 | 119 | 110 | 1444 | pass |
| fv3 | 0.77 | 0.94 | 0.22 | 0.07 | 1799 | 60 | 110 | 1440 | FAILS: distant objective |
| fv4 | 0.80 | 0.93 | 0.40 | 0.06 | 4246 | 49 | 244 | 1266 | pass |
| fv5 | 0.79 | 0.92 | 0.38 | 0.05 | 4042 | 47 | 226 | 1266 | pass |
| fv6 | 0.79 | 0.89 | 0.37 | 0.05 | 4708 | 30 | 255 | 1140 | pass |
| fv7 | 0.86 | 0.99 | 0.21 | 0.01 | 1013 | 100 | 85 | 987 | FAILS: indirect extraction |
| fv8 | 0.87 | 0.98 | 0.21 | 0.02 | 1503 | 54 | 99 | 954 | pass |
| fv9 | 0.83 | 0.95 | 0.21 | 0.02 | 1686 | 63 | 99 | 936 | pass |

openness = mean distance to first 20-stud-taller sightline blocker along compass rays, sampled.

## Per-foundation personality (visual + numeric)

- **fv1 (Teton front + Jackson-Hole-like basin)** — mountain front west, big flat lakebed basin
  center-south, open plains east. The balanced prototype: gentle, forgiving, long sightlines.
  Its 0.93 passability and 0.49 flatness make everything easy; beware over-tuning expectations on it.
- **fv2 (corrugated ridge-and-valley)** — long parallel N-S ridges. Natural linear combat lanes;
  crossing the grain is repeated commitment. Ambush/cover-rich, short sightlines (110).
  Flank-and-hunt country.
- **fv3 (high alpine glaciated)** — the most rugged. Cirques, steep everywhere, one small flat
  pocket. Fails validation in practice. Reserve for deliberate high-difficulty vertical content
  or exclude from rotation; do not rely on fallback aliasing forever.
- **fv4 (massif + open eastern plains)** — big mountain block west, broad flat plains east.
  Longest sightlines (244) with real cover contrast. Open-assault and overwatch country:
  guardian-objective terrain par excellence.
- **fv5 (basin-and-playa with island butte)** — ridge complex west, huge flat playa with an
  isolated butte east. The butte is a natural objective/observation site. Strong open/closed contrast.
- **fv6 (parallel ridges + giant basin)** — the largest contiguous flat of the pool (a third of
  the map), fewest pad clusters (30 = big contiguous flats). Pronounced two-face personality:
  tight ridge country west, open bowl east. Assault-across-open-ground missions.
- **fv7 (volcanic caldera complex)** — visible concentric crater structure center, radiating
  drainages, hummocky microrelief everywhere, almost no flats (1013 pads, worst). Unique set-piece
  terrain: caldera assault/defense. Fails validation on extraction routing; worth targeted repair
  rather than permanent aliasing — nothing else in the pool looks like it.
- **fv8 (incised canyon plateau)** — meandering canyon system cuts the plateau. Chokepoints,
  commitment crossings, rim-overwatch. Extraction-drama country: routes force hard choices.
- **fv9 (glaciated valley corridors)** — U-shaped valleys, braided river flats between high walls.
  Natural movement lanes with channelized interception — hunters can cut valleys off.
  Flank-or-die terrain.

## Gameplay-role mapping (hunt/garrison design)

| role | foundations |
|---|---|
| guardian objectives (defensible flats, long sightlines) | fv4, fv5, fv6, fv1 |
| hunter terrain (corridors, interception, concealment) | fv2, fv9, fv8 |
| extraction drama / chokepoint commitment | fv8, fv2 |
| unique set pieces | fv7 (caldera), fv5 (butte) |
| vertical/extreme content | fv3 |

## Gap analysis — what the pool does NOT have

1. **No low-relief terrain.** Every foundation is mountain-adjacent; even the flats are basin
   floors ringed by big relief. Rolling-hills or plains geography is absent — relevant both for
   Easy-difficulty gentleness and for visual variety.
2. **No coastal/island terrain.** Lakes are internal; there is no water margin geography.
3. **No crater-field or badlands microterrain.** Everything is large-scale montane structure.
4. Alpine/volcanic overrepresented: 4 of 9 foundations are high-ruggedness (fv3, fv7, fv8, fv9
   region family). The pipeline validation-rejects exactly these characters most often.

## Recommendations

1. **Do not acquire more foundations yet.** The pool has more distinct personality than expected;
   exploit it first (biome skins, objective-site logic, difficulty mapping).
2. If acquiring later, target the gaps: one low-relief rolling plains, one coastal margin.
   Pre-screen candidates against the validator gates (passable ≥ 0.45, connected ≥ 0.75,
   objective distances 450–1500) before baking — real terrain is not automatically valid game terrain.
3. Weight the mission rotation by mission type rather than uniform random: guardian-type
   objectives toward fv4/5/6, hunt-type toward fv2/8/9. Geography is a difficulty/texture knob.
4. Fix or drop fv3: either accept its alpine character as intentional hard-mode geography with
   looser gates, or remove it — silent fv3→fv4 aliasing means players never see it anyway.
5. fv7 is worth a repair pass (extraction-route gates) — the caldera is irreplaceable set-piece terrain.
