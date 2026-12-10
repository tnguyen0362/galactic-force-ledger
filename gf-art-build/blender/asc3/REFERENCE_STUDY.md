# Ascendancy reference sheet - art-dev case study (v2, 2026-12-10)
Source: `Desktop/Ascendancy Automaton Enemy Forces.png` (1536x1024). Working crops (3-12x upscale) in `gf-art-build/study/`:
ortho_front/side/back/upper, back_upper/lower, front_head/lower, hero, roster_b, assault_infil, exo, hound, drone_walker, elite, dl_panels.
Authority order: ORTHO trooper panel (production spec) > roster silhouettes > design-language close-ups > hero close-up (perspective-exaggerated).

## 1. Measured proportions (ortho front, pixel-measured; figure = 243 px tall incl. antenna tips, y 737-980)
| feature | sheet | ours (Synth, 1.9 m) | verdict |
|---|---|---|---|
| total height in heads | ~8.0 (head ~30 px tall) | 5.3 (head 0.34 w x 0.36 h = 19% of height) | OUR HEAD IS ~55% TOO BIG |
| head width / height | 0.09-0.10 | 0.18 | head ~1.8x too wide |
| shoulder span (incl. guards) | 0.35 H | torso alone 0.40 H (0.76/1.9), arms add much more | too wide |
| thigh plate width | ~0.10 H | 0.137 H (0.26 m) | ~35% too fat |
| lower leg width | ~0.09 H, tapers | block | too boxy |
| crotch height | ~0.49 H | ~0.5 H | OK |
| chest-to-belt length | 0.24 H | 0.27 H | OK |
Conclusion: the sheet figure is a SLIM, TALL soldier (8 heads, small head, narrow limbs). Ours is a stocky 5.3-head toy. Re-proportioning (head down ~45%, limbs slimmer, shoulders narrower) is the single highest-impact change.

## 2. Part-by-part (front/side/back ortho + roster)
### Head (front_head, dl_panels top-left)
- Closed rounded dome, off-white, 2-3 panel seams across the crown + small rivet dots; slightly squared brow ridge that overhangs the visor.
- Visor: dark smoked glass, single THIN horizontal orange-red slit (~25% of head width each side of centre is dark, slit spans the full visor width, height ~1/10 head). Glow is orange-red (hero: pure red).
- Below visor: dark lower face with an angular white cheek/chin guard (notched in hero) and a small chin vent.
- Side: round ear/comm pod each side (hero: large ring-shaped dark headset disc), plus a thin whip antenna per side rising ~0.6 head above the dome (ortho shows two; hero shows one big bar antenna on the right).
- Neck: black ribbed collar, visible as a dark gap between helmet and chest plate.
### Torso front (front_head, ortho_upper, back_upper)
- Chest plate: ONE broad trapezoid plate, top edge ~ shoulder width, tapering to ~60% width at the bottom (V). Flat front with chamfered corners. Small red "A" arrow insignia in the upper-middle. Two dark round lights/ports at the plate's upper corners (near clavicles). Side "pec" plates fold back and are grey-white with damage.
- Trapezius guards: small white angular plates on each side of the neck, on top of the shoulder line.
- Under plate: dark ribbed/segmented abdomen (many small rectangular dark-grey panels), with a small orange-red panel near the sternum on some views.
- Belt: dark webbing belt, centre buckle/box plate (grey), two side pouches/holster plates (brown-grey), vertical.
- Pelvis: white rounded-trapezoid codpiece/tabard hanging in front; black crotch gusset and inner-thigh dark undersuit either side.
### Torso back (back_upper)
- Big white back plate/pack, rectangular with chamfered top; inset darker panel containing a red "A" insignia and a column of red chevron/rib lights below it (glowing). Dark ribbed lower back, belt with centre box, round dark hip-pad plates on the rear hips.
### Shoulders (all views)
- Ortho shows a SMALL, SEPARATE angular shoulder guard on each shoulder: a flat white plate (wedge/parallelogram) roughly head-height tall and ~1.3 head widths wide, standing slightly proud of the arm; dark undersuit visible between it and the chest plate. It does NOT wrap or flare over the arm. [Owner position: the reference has no real pauldrons. The only candidate on the ortho is this small guard. Hero/roster Assault/Shield/Exo/Prime show larger angular shoulder armour with red inserts; those are heavier variants, NOT the base trooper. Owner to confirm: remove base-trooper pauldrons entirely, or keep only this small guard.]
### Arms (ortho_front, back_upper)
- Upper arm: mostly dark sleeve, with a short white plate on the outer upper arm; round dark elbow pad with plate.
- Forearm: one long white plate on the outer face, tapering toward the wrist, with a dark vertical slot (vent) cut in it; inner side dark. Cuff band at wrist.
- Hand: dark glove, slightly open claw-like fingers.
- A-pose: arms hang down, ~15-20 deg from body, elbows slightly bent.
### Legs (front_lower, side)
- Thigh: tall white plate on the front, rectangular with one angled (chamfered) bottom corner, slight taper; vertical scratch/wear marks; dark undersuit visible at the sides and between legs; plate stops just above the knee.
- Knee: dark rounded block (matte grey with bevel), with a black gaiter above and below it. Side view: a small separate knee cap protruding forward.
- Shin: long white greave, widest just below the knee, tapering to the ankle; slightly angled lower front edge; a dark vertical vent slot on the outside in the side view.
- Ankle: dark black ribbed cuff.
- Boot: grey/dark upper with ridged ankle, WHITE chunky toe cap with chamfered front; low profile (not a tall black block).
### Side silhouette (ortho_side)
- Very slim in depth: chest ~0.18 H deep, big back pack/plate sticks out a little, forearm and thigh plates stand slightly proud, knee cap protrudes, head tilted slightly forward; legs nearly straight.
### Surface (hero, dl_panels)
- Warm off-white/stone ceramic (~RGB 185,170,160) with edge wear: dark chipped paint at edges, scratches, small black rivet/screw dots, grime streaks. Edges of plates are crisp, bevelled (1-2 mm look), panel gaps are black.
- Dark parts: matte charcoal composite with fine grid/ribbing, plus a few brushed-metal grey pieces (knee, hip pads, belt box).
- Red used sparingly: insignia, tiny round lights, thin strip lights (visor, backpack strip, rifle strip). Where red plates exist (hero shoulder, Assault/Shield pauldron, Officer cloak, Shield face) it is deep brick red (~130,40,40), chipped.

## 3. Unit variants (roster, assault_infil, exo, roster_b, elite)
- **Synth Trooper**: base above, holds long energy rifle with red light strip, slung low across body.
- **Assault Synth**: bulkier than Trooper; larger white shoulder plates with orange-red trim, chest has red indicator panel, thigh plates carry a red vertical stripe, small short red cape/cloth at back, helmet with two antennas and orange crest-like side pieces. Slightly wider stance, still ~7 heads.
- **Infiltrator**: LEAN, longest-limbed; small shoulder plates on one side (asymmetric: left shoulder has a white+red plate), open dark mid-torso, long pink-red tattered CAPE hanging from the left shoulder to knee; helmet rounder with one antenna; feet white/dark.
- **Support Unit**: Trooper body plus a tall dark ribbed cylindrical BACKPACK taller than the head with a glowing vertical red double strip and two short antennas on top; rifle.
- **Shield Synth**: Trooper body (one white+red shoulder plate) plus a big upright rectangular TOWER SHIELD in the off hand: dark metal frame with bevelled corners, upper red face with white A emblem inside ring, red glow strip across the top edge, taller than the body's shoulder to knee.
- **Exo Sentinel**: heavy bulky frame (~6.5 heads), huge forearms/gauntlets, wide chest, rectangular shoulder blocks with tall vents/rockets sticking up above shoulders, boxy head with red visor, chunky shins with large knee pads, red panels on thighs.
- **Drone Hound**: 4-legged crab. Low armoured body with a forward turret-like head carrying a big red glowing square eye; four angular white-and-black segmented legs (hip pod, long plate, lower leg splaying outward), mid-body dark core with grey box. Legs at ~60 deg down/out.
- **Surveillance Drone**: small flyer, central grey pod with single red glowing eye, two swept wings with red underglow, four little angled fins/stabilisers around the pod, thin red downward spike/laser below.
- **War Walker**: 4-legged tall platform, boxy turret on top (grey slab hull with forward gun barrel + red light strips), dark central hip block, four long segmented legs (white upper plate, dark joints, dark lower leg).
- **Officer**: deep-red hood and cloak with off-white high cowl/scarf, gold trim on cloak edges, A emblem on the shoulder, black armour beneath, dark metal faceplate with red T-shaped visor (horizontal bar + vertical stripe), belt with buckle.
- **Prime Automaton**: boxy angular head with side cylindrical pods and TWO tall thin antennas; red visor of two eye dots plus one long vertical red line; chest big off-white plate with small star/A mark; broad shoulders with brown-red plates; vertical red strip light at the abdomen; thick dark arms.

## 4. Palette
Ceramic off-white/grey (185,170,160); industrial brushed metal dark grey; Ascendancy red (130,40,40) for markings only; composite undersuit near-black matte; emissive red/orange-red strips and visor.

## 5. Where ASC3 v15 differs (ranked by impact)
1. Proportions: 5.3 heads vs 8; huge head; fat limbs; wide torso.
2. Oversized, torn, mismatched pauldrons skinned to the arm (sheet: small separate guard at most).
3. Torso: solid black block + black bars (sheet: ribbed segmented abdomen, belt with buckle and pouches, white codpiece).
4. Chest plate: flat shield (sheet: tapered trapezoid with corner lights and small A).
5. Head: missing ear pods, antennas, cheek/chin guard, brow overhang; visor bar too thick.
6. Legs: flat thigh slabs, no angled bottom corner, tiny knees, stubby shins, black block boots (sheet: knee blocks, tapered greaves with vent slot, white toe-cap boots).
7. Forearms: no plate with vent slot; hands blocky.
8. Back: nothing (sheet: back plate with glowing A and rib lights).
9. Surface: speckle noise grain instead of clean ceramic with edge wear and rivets.
10. Variant-specific items per section 3 (Support pack, Shield face, Officer cloak, Prime head/antennas, Exo blocks, Infiltrator cape).

## 6. Addendum - second inspection pass (rifle, roster trooper, side upper/lower, hands/hips)
- **Rifle (hero crop)**: long chunky matte-black energy rifle, boxy receiver with panel lines and rivets, rail on top, a LONG red emissive strip along the lower side of the barrel shroud plus a short second red strip above it, bulky grip/magazine block, tapered muzzle. Held low across the chest with BOTH hands, forearm plate on top. Roster trooper (3/4 view) shows a thinner, longer barrel with a single orange strip.
- **Roster trooper (3/4)**: reads as ~7.5 heads; helmet dome with 3 dark spots/vents on top, left whip antenna, chest plate with red wear patch, upper-arm cap plate with red/maroon inner panel, big angular forearm plate, tapered thigh plate, dark knee blocks, tapered white shin, white-grey boots with dark sole.
- **Side upper (ortho)**: helmet dome slopes forward with visor angled down at front; shoulder in side view is a TALL slab guard standing above the arm with a ragged torn lower edge; behind it a big white back plate/pack rising to the neck, with a red-brown rear strip; upper arm is dark sleeve with a small grey block at elbow; forearm plate is a clean white box with a black vent window (side of forearm); belt with white band; hand dark and blocky.
- **Side lower (ortho)**: thigh plate ends square above knee; dark ribbed knee gaiter; separate knee cap plate sticking FORWARD; shin greave has a bulged "calf/shin-front" ridge, a dark vent window low on the side, a small round scuff hole near top, then dark ankle cuff; boot is low, long, with white toe wedge, grey strap/ridges across the instep and a heel block. No fins.
- **Hands/hips (front)**: gloves are dark with thin claw-like articulated fingers, slightly curled; hip pouches are tall narrow rectangles hanging at each side of the belt; belt has a centre buckle box plus two smaller squares each side; codpiece is light grey, rounded-rectangle tapering to a point/curve at the bottom with a brown lower edge; dark triangular undersuit patches either side between pouch and thigh plate.
- **Ortho back lower**: dark round hip pads on the rear pelvis, white thigh plates start below, tail-bone box on belt.
- **Style notes**: every plate has a crisp chamfer (about 1 plate-thickness) and a dark panel gap; plates are slightly separate from the undersuit (visible dark gaps), giving layered depth. Damage = chipped edges, not noise.
- **Build order recommendation**: 1) rebuild base trooper to 8-head proportions (head 0.12 H, shoulders 0.30-0.35 H, thighs 0.10 H) 2) head with brow/visor/cheek guard/ear pods/antennas 3) chest trapezoid + back plate with A 4) ribbed abdomen + belt + pouches + codpiece 5) forearm plate with vent, thin claw hands 6) thigh/knee/shin/boot set 7) shoulder guard (small, separate, torso-parented) 8) rifle 9) variants.
