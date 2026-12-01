# Ascendancy Standard Issue Arsenal - gun study (from Arsenal Reference Board v1.0)
Source: `C:\Users\tnguy\Downloads\Galactic Force Arsenal Reference Board-1.png` (guns only; troopers ignored)

## Shared visual DNA (every weapon)
- **Two-tone body**: light warm-grey upper/handguard shell panels over charcoal-black chassis (stock, grip, mag, rails, barrel). Grey is the *minority shell*, charcoal is the structure.
- **Amber**: ONE diagonal slash (~35-40 deg, 2 stripes wide) across the receiver/handguard junction; amber band(s) on magazine bodies; amber only as accents, never large fills. Rocket launcher uses amber rings on the tube.
- **Ascendancy chevron "V" emblem** stamped on the receiver side, dark on grey, always centred over the ejection/receiver area.
- **Grungy scuffed metal**: edge wear showing darker metal, scratches, no clean plastic. Matte, not shiny.
- **Angular modular construction**: chamfered boxy handguard with vent slots, flat top Picatinny rail, wedge-cut stock with a hinged/skeletal folding look, straight raked pistol grip with finger-groove notches.
- **Sights**: compact red-dot/holo box on rail for AR/BR/SMG/LMG/PDW/GL/RL; magnified scope (long tube, objective bell + turret) on BR/DMR/SR; amber-lit lens glow.
- **Muzzle**: AR = 3-prong flash hider; BR/DMR/SR = long slotted muzzle brake; SG = chunky short brake; LMG = short brake; SMG/PDW = stubby.
- Silhouette priority (readable at third-person distance): long flat top line + rail, vertical mag, raked grip, angled stock.

## Per-weapon
| Code | Name | Role | Defining silhouette |
|---|---|---|---|
| AR-27 | Vanguard | Assault rifle | Mid length, curved STANAG-style mag under receiver, holo+rail, 3-prong hider, chunky stock |
| BR-14 | Hayden | Battle rifle | Longer/heavier AR; long handguard, magnified optic, straight tall mag, slotted brake |
| SMG-9 | Rook | SMG | Short, boxy, mag ahead of grip (long straight mag), folded stock, red-dot |
| DMR-9 | Longsight | Marksman | Very long barrel + brake, magnified scope, fixed skeleton stock, mag short |
| SG-12 | Breach | Shotgun | Short wide receiver, big chunky muzzle device, drum-ish/under tube, folding stock |
| SR-90 | Horizon | Sniper | Longest, thin barrel with big brake, large scope w/ turrets, bipod-less chassis stock |
| LMG-48 | Bastion | LMG | Boxy receiver, belt of visible brass rounds feeding from a big box mag on the left, vertical foregrip, short brake |
| GL-8 | Cleaver | Grenade launcher | Fat revolving drum/cylinder in front of trigger, short barrel, stock, red-dot |
| RL-7 | Halberd | Rocket launcher | Charcoal tube with amber rings, rear flare, small sight, pistol grip + short grip bracket |
| PDW-3 | Squire | PDW | Compact bullpup-ish carbine, stubby, long vertical mag, red-dot |
| P-11 | Warden | Sidearm | Angular slide, grey slide over black frame, small amber slash, flat top |

## Detail callouts on the board
- Holo sight: black box, rounded corners, glowing amber/orange lens.
- Chevron "V" plate: raised grey plate with beveled edges, scuffed.
- Magazine: charcoal with TWO amber horizontal bands and ridged ribs, stamped marking.

## Rules for building them (Roblox budget)
- One mesh per weapon, <= ~3-4k tris, hard-surface chamfers, flat shading; amber/grey/charcoal via one shared atlas texture (grey, charcoal, amber swatches + scuff normal-ish detail baked into color).
- Origin at the pistol grip; muzzle along -Z (rig faces -Z); keep a `Muzzle` attachment at the tip and `GripR`/`GripL` markers so the two-hand hold (GF_HoldFixed rifle C0) works across all 11.
- Scale vs troopers: weapon length ~ 1.0-1.2x trooper torso height at scale 1.7 (AR about 5.5-6 studs long in game).
- Make the 11 as ONE modular kit (shared stocks, grips, mags, rails, optics, brakes) so variants stay consistent with the board.

## Open
- Owner has not yet said whether to rebuild all 11 or start with AR-27 (current Asc2 rifle uses the old palette: obsidian/pink-ish). Default plan: AR-27 first, check in-game hold, then the rest by family (AR/BR/DMR/SR, SMG/PDW/P, SG/GL/RL/LMG).
