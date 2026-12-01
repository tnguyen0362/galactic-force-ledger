# BASEKIT v1 handoff

Blend: `C:\Users\tnguy\gf-art-build\blender\basekit\basekit_v1.blend` (rollback: basekit_v0.blend, 23 pieces).
Total: 23 original + 80 new = 103 Kit_BK pieces. New pieces are blockout-grade (cuboid/cylinder), exported to out_kit as GF_BK_<name>.glb, NOT yet uploaded to Roblox or installed.

## Rules (do not break)
- Module: W 14.28 (X) x T 1.4 (Y) x H 10 (Z). Fractions allowed (half 7.14, half-height 5). Pivot = bottom-centre at the root EMPTY origin. Do not change footprints/pivots: damage/variant pieces must match their base piece footprint.
- Each piece = root EMPTY named exactly the piece name, with parented cuboid/cylinder meshes (loc 0, verts in root space).
- Materials: BK_Panel=PLATE, BK_Frame=FRAME, BK_Hazard=HAZARD, BK_Navy=ROOF, BK_Glass=GLASS, BK_Soil=CONCRETE strips; BK_Glow/BK_Cyan -> separate Glow object (Neon). Part names containing vent/grille/louvre get the VENT strip.
- Atlas ids: BC_v3 70699179471119, N 77699624816558, R 122940078634629, M 92499342026501.

## Commands (live Blender via MCP only, never blender -b)
```python
exec(open(r'C:\Users\tnguy\galactic-force\tools\art\kit\bk_pieces_v1.py').read())
exec(open(r'C:\Users\tnguy\galactic-force\tools\art\kit\bk_pieces_v1b.py').read())
build_family('walls')   # rebuilds that family's roots
exec(open(r'C:\Users\tnguy\galactic-force\tools\art\kit\bk_bake.py').read())
build_piece('Wall_Half'); export_piece('Wall_Half')   # -> out_kit/GF_BK_<name>.glb
exec(open(r'C:\Users\tnguy\galactic-force\tools\art\kit\bk_shot.py').read())
shot(['Wall_Half','Wall_Low'], out_png)   # contact-sheet preview
```
Next: heavy polish (detail, atlas cells), upload GLBs, extend bk_manifest.csv, run install_bk.luau into both places' ServerStorage.GF.Art.

## Pieces

### walls (14)
- `Wall_Half` - 7.14 wide half wall
- `Wall_Low` - 14.28 x 5 half-height wall
- `Wall_End_Cap` - wall termination: half wall + thick end pylon
- `Wall_Corner_Outer` - L corner: post at origin, arms 7.14 along +X and +Y
- `Wall_Corner_Inner` - inside corner, thick buttress post
- `Wall_Window_Wide` - W x H wall with wide horizontal window
- `Wall_Window_Slit` - firing slit wall
- `Wall_Door_Small` - wall with man-door + light
- `Wall_Pipes` - wall with exterior pipe run
- `Wall_Sign` - wall with hazard warning plate and glowing number
- `Wall_Buttress` - wall with two external buttress ribs
- `Wall_Pilaster` - wall with 3 inset pilasters
- `Wall_Gate_Arch` - square gate portal: two heavy posts + lintel; clear opening 6 wide
- `Wall_Vent_Big` - wall with large louvre bank

### damage (16)
- `Wall_Solid_Breach` - Wall_Solid with blown hole + rebar + rubble
- `Wall_Solid_Cracked` - Wall_Solid with stepped broken top
- `Wall_Solid_Scorched` - Wall_Solid with blast scorch (dark patches) and torn cap
- `Wall_Window_Broken` - Wall_Window with shattered glass frame
- `Wall_Vent_Breach` - vent wall with hanging grille
- `Door_Frame_Broken` - Door_Frame, buckled lintel, one post stub
- `Corner_Column_Broken` - Corner_Column snapped mid-shaft
- `Corner_Column_Scorched` - Corner_Column intact, blackened
- `Roof_Slab_Hole` - Roof_Slab with blown hole (4 panels + frame)
- `Roof_Slab_Cracked` - Roof_Slab with tilted broken plate
- `Container_Open` - Container with doors swung open
- `Container_Damaged` - Container dented, crushed corner, torn door
- `Blast_Door_Open` - Blast_Door slid open, leaves in pockets
- `Blast_Door_Damaged` - Blast_Door jammed half open, bent leaf
- `Wall_Half_Breach` - half wall with jagged top
- `Wall_Low_Breach` - low wall with gap

### circulation (9)
- `Ramp` - 14.28 wide x 14.28 long ramp rising 5 (bottom front edge at y=-7.14)
- `Ramp_Rail` - ramp with side railings
- `Catwalk` - grated walkway segment 14.28 x 3.6 x deck at z=5
- `Catwalk_Corner` - catwalk 90 degree corner
- `Catwalk_Support` - pylon pair supporting catwalk deck at z=4.2
- `Ladder` - wall ladder 10 tall, cage hoops
- `Stairs_Long` - stairs rising 10 over 14 run (two flights)
- `Stairs_Landing` - landing platform 7.14 x 7.14 at z=5
- `Platform_Small` - 3.6 x 3.6 raised pad at z=2.5 with rail

### utility (13)
- `Pipe_Straight` - pipe run 14.28 long, 1.2 dia, at z=1.2 with brackets
- `Pipe_Elbow` - 90 degree pipe: runs +X from origin then +Y
- `Pipe_Tee` - T junction
- `Pipe_Support` - pipe rack: 2 posts + cross beam holding 3 pipes at z=6
- `Cable_Tray` - overhead cable tray 14.28 long at z=8
- `AC_Unit` - rooftop A/C box with fan
- `Vent_Box` - wall exhaust box with louvres
- `Comms_Box` - comms cabinet with cyan screen
- `Transformer` - yard transformer: tank, fins, insulators
- `Water_Tank` - elevated cylindrical tank on 4 legs, 14 tall
- `Barrel` - single drum 1.8 dia x 2.8
- `Barrels_Group` - 4 drums grouped, 1 lying
- `Floor_Hatch` - floor hatch 3.6 sq, raised 0.6

### defence (15)
- `Sandbags_Line` - straight stack 14.28 x 1.8 x 2.4
- `Sandbag_Corner` - L corner of sandbags
- `Fence` - chain-link style fence panel 14.28 x 0.3 x 6
- `Fence_Gate` - sliding gate in fence frame
- `Fence_Post` - heavy fence corner/end post
- `Jersey_Barrier` - concrete jersey barrier 7.14 long
- `Tank_Trap` - czech hedgehog, 3 crossed beams
- `Watch_Platform` - open sentry deck on 4 legs at z=8, ladder + rail
- `Gatehouse` - guard booth 7.14 x 5.4 x 8 with window and roof
- `Bunker_Module` - squat armoured bunker 14.28 x 10 x 6 w/ firing slit
- `Mortar_Pit` - ring wall 5.4 dia with mortar tube
- `Searchlight` - pedestal searchlight
- `Ammo_Stack` - stacked ammo crates 5.4 x 3 x 3.6
- `Crate_Single` - single supply crate 3.2 cube
- `Sign_Post` - hazard sign on post

### rubble (5)
- `Rubble_Small` - small debris pile 5 x 5
- `Rubble_Large` - large collapse pile 12 x 8, with rebar
- `Debris_Wall` - toppled wall slab on rubble
- `Debris_Pipes` - fallen pipes and tangled rebar
- `Burnt_Crate` - charred crate with scattered boards

### misc (8)
- `Floor_Panel_Damaged` - Floor_Panel with missing plate and rebar
- `Floor_Grate` - Floor_Panel as steel grating
- `Roof_Gable_Damaged` - gable roof with collapsed corner (half model: 2 planes)
- `Stairs_Damaged` - Stairs with missing upper steps
- `Railing_Broken` - Railing with two posts snapped
- `Light_Mast_Short` - short floodlight mast 10 tall
- `Antenna_Short` - short comms whip antenna on pad
- `Turret_Mount` - empty hardpoint ring for Turret (pivot bottom-centre)
