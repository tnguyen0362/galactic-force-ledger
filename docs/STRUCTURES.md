# Structures in Galactic Force: Counteroffensive

## How structures work
There is no single "bunker" asset. Every structure (guard post, checkpoint, depot, compound, command stronghold) is assembled at runtime from small modular **Kit_BK** pieces, so one library of about 100 parts produces many different bases. Layout comes from the battlefield generator; the kit supplies the parts.

Open-air compounds, bays, gatehouses and towers for now. No walkable interiors yet, but module sizes are kept so interiors can be added later.

## The module
- Standard piece: **14.28 wide (X) x 1.4 thick (Y) x 10 tall (Z)** studs (a 4 m grid).
- Fractions are used for partial pieces (half wall 7.14, half-height 5).
- Pivot is bottom-centre. Variants (breached, cracked, scorched) keep their base piece's footprint so they swap in without gaps.
- Every piece is built from simple cuboids and cylinders (blockout grade today, awaiting polish).

## Look
- Palette: mid-grey panels, near-black graphite frames, hazard yellow stripes, amber glow lights, teal glass, navy accent (roofs, crates, barrels), cyan emissive for shield and comms pieces.
- Materials map to a shared texture atlas (plate, frame, hazard, roof, glass, concrete, vent strips). Glow parts are separate Neon objects.

## Assemblies (design tiers)
- **Guard post:** box + rooftop cab + mast.
- **Checkpoint:** canopy, boom gates, two-storey flank towers.
- **Supply depot:** open-bay gable hangar, containers, tank farm.
- **Fortified compound:** 5-module perimeter, 4 corner towers, 2x1 command bunker, radar, howitzers.
- **Command stronghold (primary tier):** 7-module perimeter, stepped 3-tier keep with spire, cyan shield emitters.
- Tower recipe: 4 walls + roof slab at z=H, then 4 windowed walls at z=H+1.6, then a smaller roof slab.

## The piece library: 103 pieces
### Original set (23, v0)
Wall_Solid, Wall_Window, Wall_Vent, Door_Frame, Blast_Door, Floor_Panel, Corner_Column, Railing, Stairs, Barricade, Crates, Roof_Slab, Roof_Gable, Container, Fuel_Tank, Light_Mast, Howitzer, Radar, Antenna, Turret, Generator, Boom_Gate and related.

### Expansion set (80, v1)

**Walls (14)**
- `Wall_Half`: 7.14 wide half wall
- `Wall_Low`: 14.28 x 5 half-height wall
- `Wall_End_Cap`: wall termination: half wall + thick end pylon
- `Wall_Corner_Outer`: L corner: post at origin, arms 7.14 along +X and +Y
- `Wall_Corner_Inner`: inside corner, thick buttress post
- `Wall_Window_Wide`: W x H wall with wide horizontal window
- `Wall_Window_Slit`: firing slit wall
- `Wall_Door_Small`: wall with man-door + light
- `Wall_Pipes`: wall with exterior pipe run
- `Wall_Sign`: wall with hazard warning plate and glowing number
- `Wall_Buttress`: wall with two external buttress ribs
- `Wall_Pilaster`: wall with 3 inset pilasters
- `Wall_Gate_Arch`: square gate portal: two heavy posts + lintel; clear opening 6 wide
- `Wall_Vent_Big`: wall with large louvre bank

**Damage and variants (16)**
- `Wall_Solid_Breach`: Wall_Solid with blown hole + rebar + rubble
- `Wall_Solid_Cracked`: Wall_Solid with stepped broken top
- `Wall_Solid_Scorched`: Wall_Solid with blast scorch (dark patches) and torn cap
- `Wall_Window_Broken`: Wall_Window with shattered glass frame
- `Wall_Vent_Breach`: vent wall with hanging grille
- `Door_Frame_Broken`: Door_Frame, buckled lintel, one post stub
- `Corner_Column_Broken`: Corner_Column snapped mid-shaft
- `Corner_Column_Scorched`: Corner_Column intact, blackened
- `Roof_Slab_Hole`: Roof_Slab with blown hole (4 panels + frame)
- `Roof_Slab_Cracked`: Roof_Slab with tilted broken plate
- `Container_Open`: Container with doors swung open
- `Container_Damaged`: Container dented, crushed corner, torn door
- `Blast_Door_Open`: Blast_Door slid open, leaves in pockets
- `Blast_Door_Damaged`: Blast_Door jammed half open, bent leaf
- `Wall_Half_Breach`: half wall with jagged top
- `Wall_Low_Breach`: low wall with gap

**Circulation (ramps, catwalks, stairs) (9)**
- `Ramp`: 14.28 wide x 14.28 long ramp rising 5 (bottom front edge at y=-7.14)
- `Ramp_Rail`: ramp with side railings
- `Catwalk`: grated walkway segment 14.28 x 3.6 x deck at z=5
- `Catwalk_Corner`: catwalk 90 degree corner
- `Catwalk_Support`: pylon pair supporting catwalk deck at z=4.2
- `Ladder`: wall ladder 10 tall, cage hoops
- `Stairs_Long`: stairs rising 10 over 14 run (two flights)
- `Stairs_Landing`: landing platform 7.14 x 7.14 at z=5
- `Platform_Small`: 3.6 x 3.6 raised pad at z=2.5 with rail

**Utility and props (13)**
- `Pipe_Straight`: pipe run 14.28 long, 1.2 dia, at z=1.2 with brackets
- `Pipe_Elbow`: 90 degree pipe: runs +X from origin then +Y
- `Pipe_Tee`: T junction
- `Pipe_Support`: pipe rack: 2 posts + cross beam holding 3 pipes at z=6
- `Cable_Tray`: overhead cable tray 14.28 long at z=8
- `AC_Unit`: rooftop A/C box with fan
- `Vent_Box`: wall exhaust box with louvres
- `Comms_Box`: comms cabinet with cyan screen
- `Transformer`: yard transformer: tank, fins, insulators
- `Water_Tank`: elevated cylindrical tank on 4 legs, 14 tall
- `Barrel`: single drum 1.8 dia x 2.8
- `Barrels_Group`: 4 drums grouped, 1 lying
- `Floor_Hatch`: floor hatch 3.6 sq, raised 0.6

**Defence and yard (15)**
- `Sandbags_Line`: straight stack 14.28 x 1.8 x 2.4
- `Sandbag_Corner`: L corner of sandbags
- `Fence`: chain-link style fence panel 14.28 x 0.3 x 6
- `Fence_Gate`: sliding gate in fence frame
- `Fence_Post`: heavy fence corner/end post
- `Jersey_Barrier`: concrete jersey barrier 7.14 long
- `Tank_Trap`: czech hedgehog, 3 crossed beams
- `Watch_Platform`: open sentry deck on 4 legs at z=8, ladder + rail
- `Gatehouse`: guard booth 7.14 x 5.4 x 8 with window and roof
- `Bunker_Module`: squat armoured bunker 14.28 x 10 x 6 w/ firing slit
- `Mortar_Pit`: ring wall 5.4 dia with mortar tube
- `Searchlight`: pedestal searchlight
- `Ammo_Stack`: stacked ammo crates 5.4 x 3 x 3.6
- `Crate_Single`: single supply crate 3.2 cube
- `Sign_Post`: hazard sign on post

**Rubble and debris (5)**
- `Rubble_Small`: small debris pile 5 x 5
- `Rubble_Large`: large collapse pile 12 x 8, with rebar
- `Debris_Wall`: toppled wall slab on rubble
- `Debris_Pipes`: fallen pipes and tangled rebar
- `Burnt_Crate`: charred crate with scattered boards

**Misc variants (8)**
- `Floor_Panel_Damaged`: Floor_Panel with missing plate and rebar
- `Floor_Grate`: Floor_Panel as steel grating
- `Roof_Gable_Damaged`: gable roof with collapsed corner (half model: 2 planes)
- `Stairs_Damaged`: Stairs with missing upper steps
- `Railing_Broken`: Railing with two posts snapped
- `Light_Mast_Short`: short floodlight mast 10 tall
- `Antenna_Short`: short comms whip antenna on pad
- `Turret_Mount`: empty hardpoint ring for Turret (pivot bottom-centre)

## Status
- Original 23: textured, uploaded to Roblox, installed in `ServerStorage.GF.Art.Kit_BK_*` (mirror into both places).
- Expansion 80: built and exported as GLBs, **not yet uploaded or installed**, awaiting a polish pass.
- Planned order: heavy polish by another contributor, then a final polish pass, then upload and install, then wire into the generator.

## Where things live
- Blend: `C:/Users/tnguy/gf-art-build/blender/basekit/basekit_v1.blend` (v0 is the rollback).
- Builders and tools: `tools/art/kit/` (`bk_pieces_v1.py`, `bk_pieces_v1b.py`, `bk_bake.py`, `bk_shot.py`, `install_bk.luau`).
- GLB exports: `C:/Users/tnguy/gf-art-build/blender/out_kit/GF_BK_<name>.glb`.
- Technical rules and commands: `tools/art/kit/BASEKIT_V1_HANDOFF.md`.
