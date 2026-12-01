"""BASEKIT v1 part B: circulation, utility, defence, rubble, misc. Exec AFTER bk_pieces_v1.py (shares its helpers/PIECES)."""
exec(open(r"C:\Users\tnguy\galactic-force\tools\art\kit\bk_pieces_v1.py").read()) if "PIECES" not in globals() else None


def _rail(r, p, x0, x1, y, z0=0.0, h=3.4, posts=3):
    for i in range(posts):
        x = x0 + (x1 - x0) * i / max(1, posts - 1)
        box(r, p + "_rp", "BK_Frame", x - 0.12, x + 0.12, y - 0.12, y + 0.12, z0, z0 + h)
    box(r, p + "_rt", "BK_Frame", x0, x1, y - 0.1, y + 0.1, z0 + h - 0.15, z0 + h + 0.1)
    box(r, p + "_rm", "BK_Frame", x0, x1, y - 0.07, y + 0.07, z0 + h * 0.5, z0 + h * 0.5 + 0.12)


# ---------------------------------------------------------------- CIRCULATION
@piece("circulation", "Ramp", "14.28 wide x 14.28 long ramp rising 5 (bottom front edge at y=-7.14)")
def _(r):
    L, Wd, Ht = 14.28, 14.28, 5.0
    rbox(r, "rp_deck", "BK_Panel", 0, 0, Ht / 2 - 0.2, Wd, math.hypot(L, Ht), 0.7, rx=math.degrees(math.atan2(Ht, L)))
    for s in (-1, 1):
        box(r, "rp_side", "BK_Frame", s * (Wd / 2 - 0.3) - 0.3, s * (Wd / 2 - 0.3) + 0.3, -L / 2, L / 2, 0, 0.8)
        rbox(r, "rp_curb", "BK_Frame", s * (Wd / 2 - 0.3), 0, Ht / 2, 0.6, math.hypot(L, Ht), 0.6, rx=math.degrees(math.atan2(Ht, L)))
    box(r, "rp_hz", "BK_Hazard", -Wd / 2 + 1, Wd / 2 - 1, -L / 2 - 0.05, -L / 2, 0, 0.5)


@piece("circulation", "Ramp_Rail", "ramp with side railings")
def _(r):
    PIECES["Ramp"][1](r)
    ang = math.atan2(5.0, 14.28)
    for s in (-1, 1):
        for i in range(5):
            t = i / 4.0
            y = -7.14 + 14.28 * t; z = 5.0 * t + 0.4
            box(r, "rr_post", "BK_Frame", s * 6.7 - 0.12, s * 6.7 + 0.12, y - 0.12, y + 0.12, z, z + 3.0)
        rbox(r, "rr_top", "BK_Frame", s * 6.7, 0, 5.0 / 2 + 3.0, 0.2, math.hypot(14.28, 5.0), 0.2, rx=math.degrees(ang))
        rbox(r, "rr_mid", "BK_Frame", s * 6.7, 0, 5.0 / 2 + 1.6, 0.14, math.hypot(14.28, 5.0), 0.14, rx=math.degrees(ang))


@piece("circulation", "Catwalk", "grated walkway segment 14.28 x 3.6 x deck at z=5")
def _(r):
    box(r, "cw_deck", "BK_Navy", -W / 2, W / 2, -1.8, 1.8, 4.7, 5.0)
    for i in range(14):
        box(r, "cw_grille%d" % i, "BK_Frame", -W / 2 + i * 1.02, -W / 2 + i * 1.02 + 0.15, -1.7, 1.7, 5.0, 5.08)
    box(r, "cw_beamN", "BK_Frame", -W / 2, W / 2, 1.5, 1.8, 4.2, 4.7)
    box(r, "cw_beamS", "BK_Frame", -W / 2, W / 2, -1.8, -1.5, 4.2, 4.7)
    _rail(r, "cw_rn", -W / 2 + 0.1, W / 2 - 0.1, 1.75, z0=5.0, posts=4)
    _rail(r, "cw_rs", -W / 2 + 0.1, W / 2 - 0.1, -1.75, z0=5.0, posts=4)
    box(r, "cw_hz", "BK_Hazard", -W / 2, W / 2, -1.82, -1.78, 4.35, 4.6)


@piece("circulation", "Catwalk_Corner", "catwalk 90 degree corner")
def _(r):
    box(r, "cwc_deck", "BK_Navy", -1.8, 7.14, -1.8, 7.14, 4.7, 5.0)
    box(r, "cwc_beam1", "BK_Frame", -1.8, 7.14, -1.8, -1.5, 4.2, 4.7)
    box(r, "cwc_beam2", "BK_Frame", -1.8, -1.5, -1.8, 7.14, 4.2, 4.7)
    _rail(r, "cwc_a", -1.75, 7.14, -1.75, z0=5.0, posts=3)
    _rail(r, "cwc_b", -1.75, -1.75, 0, z0=5.0, posts=1)
    box(r, "cwc_rb", "BK_Frame", -1.85, -1.65, -1.8, 7.14, 8.25, 8.5)
    for y in (-1.75, 2.7, 7.0):
        box(r, "cwc_pb", "BK_Frame", -1.87, -1.63, y - 0.12, y + 0.12, 5.0, 8.4)


@piece("circulation", "Catwalk_Support", "pylon pair supporting catwalk deck at z=4.2")
def _(r):
    for s in (-1, 1):
        box(r, "cs_leg", "BK_Frame", s * 1.5 - 0.35, s * 1.5 + 0.35, -0.35, 0.35, 0, 4.2)
        box(r, "cs_foot", "BK_Frame", s * 1.5 - 0.8, s * 1.5 + 0.8, -0.8, 0.8, 0, 0.4)
    box(r, "cs_beam", "BK_Frame", -2.2, 2.2, -0.4, 0.4, 3.8, 4.2)
    rbox(r, "cs_brace", "BK_Frame", 0, 0, 2.0, 0.25, 0.25, 3.7, ry=45)
    box(r, "cs_glow", "BK_Glow", -0.3, 0.3, -0.45, -0.4, 3.9, 4.1)


@piece("circulation", "Ladder", "wall ladder 10 tall, cage hoops")
def _(r):
    for s in (-1, 1):
        box(r, "ld_rail", "BK_Frame", s * 0.9 - 0.12, s * 0.9 + 0.12, -0.12, 0.12, 0, 10.0)
    for i in range(20):
        box(r, "ld_rung", "BK_Frame", -0.9, 0.9, -0.08, 0.08, 0.5 + i * 0.47, 0.6 + i * 0.47)
    for z in (4.0, 6.5, 9.0):
        cyl(r, "ld_hoop", "BK_Frame", 0, 0.0, z, z + 0.12, 1.4, axis="z", seg=14)
    box(r, "ld_mount", "BK_Frame", -1.0, 1.0, 0.3, 0.5, 9.4, 9.9)


@piece("circulation", "Stairs_Long", "stairs rising 10 over 14 run (two flights)")
def _(r):
    n = 20
    for i in range(n):
        box(r, "sl_step%d" % i, "BK_Navy" if i % 2 else "BK_Panel", -2.5, 2.5, -7.14 + i * 0.714, -7.14 + (i + 1) * 0.714, 0, (i + 1) * 0.5)
    for s in (-1, 1):
        rbox(r, "sl_stringer", "BK_Frame", s * 2.7, 0, 4.9, 0.4, 15.0, 0.6, rx=math.degrees(math.atan2(10.0, 14.28)))
    _rail(r, "sl_r", -7.0, 7.0, 2.8, z0=0.0, posts=1)
    box(r, "sl_hz", "BK_Hazard", -2.4, 2.4, -7.2, -7.14, 0, 0.3)


@piece("circulation", "Stairs_Landing", "landing platform 7.14 x 7.14 at z=5")
def _(r):
    box(r, "sd_deck", "BK_Navy", -3.57, 3.57, -3.57, 3.57, 4.6, 5.0)
    for x in (-3.2, 3.2):
        for y in (-3.2, 3.2):
            box(r, "sd_leg", "BK_Frame", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0, 4.6)
    _rail(r, "sd_r1", -3.57, 3.57, 3.5, z0=5.0, posts=3)
    _rail(r, "sd_r2", -3.57, 3.57, -3.5, z0=5.0, posts=3)
    box(r, "sd_hz", "BK_Hazard", -3.57, 3.57, -3.62, -3.57, 4.2, 4.6)


@piece("circulation", "Platform_Small", "3.6 x 3.6 raised pad at z=2.5 with rail")
def _(r):
    box(r, "ps_deck", "BK_Navy", -1.8, 1.8, -1.8, 1.8, 2.2, 2.5)
    for x in (-1.5, 1.5):
        for y in (-1.5, 1.5):
            box(r, "ps_leg", "BK_Frame", x - 0.2, x + 0.2, y - 0.2, y + 0.2, 0, 2.2)
    _rail(r, "ps_r", -1.8, 1.8, 1.7, z0=2.5, h=3.0, posts=2)
    _rail(r, "ps_r2", -1.8, 1.8, -1.7, z0=2.5, h=3.0, posts=2)
    box(r, "ps_hz", "BK_Hazard", -1.8, 1.8, -1.85, -1.8, 1.9, 2.2)


# ---------------------------------------------------------------- UTILITY
@piece("utility", "Pipe_Straight", "pipe run 14.28 long, 1.2 dia, at z=1.2 with brackets")
def _(r):
    cyl(r, "pp", "BK_Frame", 0, 1.2, -W / 2, W / 2, 0.6, axis="x", seg=12)
    for x in (-W / 2 + 0.2, W / 2 - 0.2):
        cyl(r, "pp_flange", "BK_Frame", 0, 1.2, x - 0.15, x + 0.15, 0.8, axis="x", seg=12)
    for x in (-4.5, 0, 4.5):
        box(r, "pp_bracket", "BK_Frame", x - 0.25, x + 0.25, -0.6, 0.6, 0, 1.0)


@piece("utility", "Pipe_Elbow", "90 degree pipe: runs +X from origin then +Y")
def _(r):
    cyl(r, "pe_a", "BK_Frame", 0, 1.2, 0, 6.5, 0.6, axis="x", seg=12)
    cyl(r, "pe_b", "BK_Frame", 6.5, 1.2, 0.0, 6.5, 0.6, axis="y", seg=12)
    box(r, "pe_corner", "BK_Frame", 5.9, 7.1, -0.6, 0.6, 0.6, 1.8)
    for x in (1.5, 4.5):
        box(r, "pe_br", "BK_Frame", x - 0.25, x + 0.25, -0.6, 0.6, 0, 1.0)


@piece("utility", "Pipe_Tee", "T junction")
def _(r):
    cyl(r, "pt_a", "BK_Frame", 0, 1.2, -6.5, 6.5, 0.6, axis="x", seg=12)
    cyl(r, "pt_b", "BK_Frame", 0.0, 1.2, 0, 6.0, 0.6, axis="y", seg=12)
    box(r, "pt_collar", "BK_Frame", -0.9, 0.9, -0.9, 0.9, 0.3, 2.1)
    box(r, "pt_valve", "BK_Hazard", -0.2, 0.2, -0.2, 0.2, 2.1, 3.0)
    cyl(r, "pt_wheel", "BK_Frame", 0, 0, 3.0, 3.15, 0.7, axis="z", seg=12)


@piece("utility", "Pipe_Support", "pipe rack: 2 posts + cross beam holding 3 pipes at z=6")
def _(r):
    for s in (-1, 1):
        box(r, "psr_post", "BK_Frame", s * 5.0 - 0.3, s * 5.0 + 0.3, -0.3, 0.3, 0, 6.0)
    box(r, "psr_beam", "BK_Frame", -5.6, 5.6, -0.4, 0.4, 5.6, 6.0)
    for x in (-3.0, 0.0, 3.0):
        cyl(r, "psr_pipe", "BK_Frame", x, 6.6, -7.14, 7.14, 0.55, axis="y", seg=10)


@piece("utility", "Cable_Tray", "overhead cable tray 14.28 long at z=8")
def _(r):
    box(r, "ct_floor", "BK_Frame", -W / 2, W / 2, -0.9, 0.9, 7.8, 8.0)
    for s in (-1, 1):
        box(r, "ct_side", "BK_Frame", -W / 2, W / 2, s * 0.9 - 0.1 if s > 0 else -0.9, 0.9 if s > 0 else -0.8, 8.0, 8.6)
    for x in (-5.0, 0, 5.0):
        box(r, "ct_hang", "BK_Frame", x - 0.12, x + 0.12, -0.12, 0.12, 8.6, 10.0)
    for i in range(3):
        cyl(r, "ct_cable%d" % i, "BK_Navy", (i - 1) * 0.5, 8.35, -W / 2 + 0.2, W / 2 - 0.2, 0.18, axis="x", seg=8)


@piece("utility", "AC_Unit", "rooftop A/C box with fan")
def _(r):
    box(r, "ac_body", "BK_Frame", -2.4, 2.4, -1.8, 1.8, 0.5, 3.6)
    box(r, "ac_base", "BK_Frame", -2.6, 2.6, -2.0, 2.0, 0, 0.5)
    cyl(r, "ac_fan", "BK_Navy", 0, 0, 3.6, 3.75, 1.4, axis="z", seg=16)
    for i in range(6):
        box(r, "ac_vent%d" % i, "BK_Navy", 2.41, 2.5, -1.4, 1.4, 0.9 + i * 0.4, 1.1 + i * 0.4)
    box(r, "ac_lamp", "BK_Glow", -2.4, -1.8, -1.84, -1.8, 2.9, 3.1)


@piece("utility", "Vent_Box", "wall exhaust box with louvres")
def _(r):
    box(r, "vb_body", "BK_Frame", -1.6, 1.6, -1.0, 1.0, 0, 3.2)
    for i in range(6):
        box(r, "vb_louvre%d" % i, "BK_Navy", -1.4, 1.4, -1.06, -0.9, 0.4 + i * 0.44, 0.65 + i * 0.44)
    box(r, "vb_cap", "BK_Frame", -1.7, 1.7, -1.1, 1.1, 3.2, 3.5)


@piece("utility", "Comms_Box", "comms cabinet with cyan screen")
def _(r):
    box(r, "cb_body", "BK_Frame", -1.4, 1.4, -1.0, 1.0, 0, 4.4)
    box(r, "cb_door", "BK_Panel", -1.2, 1.2, -1.04, -1.0, 0.4, 4.0)
    box(r, "cb_screen", "BK_Cyan", -0.8, 0.8, -1.08, -1.04, 2.4, 3.4)
    box(r, "cb_vent", "BK_Navy", -1.0, 1.0, -1.08, -1.04, 0.7, 1.7)
    cyl(r, "cb_ant", "BK_Frame", 0.9, 0.5, 4.4, 6.6, 0.07, axis="z", seg=6)


@piece("utility", "Transformer", "yard transformer: tank, fins, insulators")
def _(r):
    box(r, "tf_pad", "BK_Soil", -3.0, 3.0, -2.4, 2.4, 0, 0.5)
    box(r, "tf_tank", "BK_Frame", -2.4, 2.4, -1.8, 1.8, 0.5, 4.0)
    for i in range(6):
        box(r, "tf_fin%d" % i, "BK_Navy", 2.4, 3.0, -1.6 + i * 0.64, -1.4 + i * 0.64, 0.8, 3.7)
    for x in (-1.2, 0, 1.2):
        cyl(r, "tf_ins", "BK_Frame", x, 0, 4.0, 5.6, 0.28, axis="z", seg=8)
        cyl(r, "tf_insk", "BK_Frame", x, 0, 5.4, 5.6, 0.5, axis="z", seg=8)
    box(r, "tf_hz", "BK_Hazard", -2.4, 2.4, -1.84, -1.8, 0.7, 1.4)


@piece("utility", "Water_Tank", "elevated cylindrical tank on 4 legs, 14 tall")
def _(r):
    for x in (-2.2, 2.2):
        for y in (-2.2, 2.2):
            box(r, "wt_leg", "BK_Frame", x - 0.25, x + 0.25, y - 0.25, y + 0.25, 0, 8.0)
    box(r, "wt_xb", "BK_Frame", -2.4, 2.4, -0.15, 0.15, 3.0, 3.3)
    box(r, "wt_yb", "BK_Frame", -0.15, 0.15, -2.4, 2.4, 3.0, 3.3)
    cyl(r, "wt_tank", "BK_Panel", 0, 0, 8.0, 13.0, 3.2, axis="z", seg=20)
    cyl(r, "wt_band", "BK_Frame", 0, 0, 9.4, 9.6, 3.3, axis="z", seg=20)
    cyl(r, "wt_band2", "BK_Frame", 0, 0, 11.4, 11.6, 3.3, axis="z", seg=20)
    cyl(r, "wt_cap", "BK_Frame", 0, 0, 13.0, 13.6, 2.2, axis="z", seg=20, r2=1.0)
    box(r, "wt_glow", "BK_Glow", -0.5, 0.5, -3.28, -3.2, 12.0, 12.3)
    box(r, "wt_ladder", "BK_Frame", 2.9, 3.1, -0.5, 0.5, 0, 12.6)


@piece("utility", "Barrel", "single drum 1.8 dia x 2.8")
def _(r):
    cyl(r, "br_body", "BK_Navy", 0, 0, 0, 2.8, 0.9, axis="z", seg=14)
    for z in (0.4, 1.4, 2.4):
        cyl(r, "br_ring", "BK_Frame", 0, 0, z, z + 0.14, 0.95, axis="z", seg=14)
    box(r, "br_hz", "BK_Hazard", -0.4, 0.4, -0.93, -0.88, 1.0, 1.9)


@piece("utility", "Barrels_Group", "4 drums grouped, 1 lying")
def _(r):
    for i, (x, y) in enumerate(((-1.0, -0.8), (1.0, -0.6), (0.0, 1.1))):
        cyl(r, "bg_body%d" % i, "BK_Navy", x, y, 0, 2.8, 0.9, axis="z", seg=14)
        for z in (0.4, 1.4, 2.4):
            cyl(r, "bg_ring", "BK_Frame", x, y, z, z + 0.14, 0.95, axis="z", seg=14)
    cyl(r, "bg_lying", "BK_Navy", 3.3, 0.9, -1.4, 1.4, 0.9, axis="y", seg=14)


@piece("utility", "Floor_Hatch", "floor hatch 3.6 sq, raised 0.6")
def _(r):
    box(r, "fh_frame", "BK_Frame", -1.9, 1.9, -1.9, 1.9, 0, 0.4)
    box(r, "fh_lid", "BK_Panel", -1.6, 1.6, -1.6, 1.6, 0.4, 0.6)
    box(r, "fh_handle", "BK_Frame", -0.6, 0.6, -0.1, 0.1, 0.6, 0.8)
    box(r, "fh_hz", "BK_Hazard", -1.9, 1.9, -1.93, -1.88, 0, 0.4)
    box(r, "fh_lamp", "BK_Glow", 1.3, 1.5, 1.3, 1.5, 0.6, 0.7)


# ---------------------------------------------------------------- DEFENCE / YARD
@piece("defence", "Sandbags_Line", "straight stack 14.28 x 1.8 x 2.4")
def _(r):
    for row in range(3):
        n = 6 if row % 2 == 0 else 5
        off = 0 if row % 2 == 0 else W / 12
        for i in range(n):
            x = -W / 2 + W / 12 + i * W / 6 + off - (W / 12 if row % 2 else 0) + (0 if row % 2 == 0 else 0)
            x = -W / 2 + (i + 0.5) * W / n
            box(r, "sb_%d_%d" % (row, i), "BK_Soil", x - W / n / 2 + 0.05, x + W / n / 2 - 0.05, -0.9, 0.9, row * 0.8, row * 0.8 + 0.8)


@piece("defence", "Sandbag_Corner", "L corner of sandbags")
def _(r):
    for row in range(3):
        for i in range(4):
            box(r, "sbc_x%d_%d" % (row, i), "BK_Soil", -0.9 + i * 1.8 + 0.05, -0.9 + (i + 1) * 1.8 - 0.05, -0.9, 0.9, row * 0.8, row * 0.8 + 0.8)
        for i in range(1, 4):
            box(r, "sbc_y%d_%d" % (row, i), "BK_Soil", -0.9, 0.9, -0.9 + i * 1.8 + 0.05, -0.9 + (i + 1) * 1.8 - 0.05, row * 0.8, row * 0.8 + 0.8)


@piece("defence", "Fence", "chain-link style fence panel 14.28 x 0.3 x 6")
def _(r):
    for x in (-W / 2 + 0.2, 0, W / 2 - 0.2):
        box(r, "fn_post", "BK_Frame", x - 0.2, x + 0.2, -0.2, 0.2, 0, 6.4)
    for z in (0.5, 3.2, 6.0):
        box(r, "fn_rail", "BK_Frame", -W / 2, W / 2, -0.12, 0.12, z, z + 0.2)
    for i in range(18):
        box(r, "fn_mesh_grille%d" % i, "BK_Navy", -W / 2 + 0.5 + i * 0.75, -W / 2 + 0.58 + i * 0.75, -0.04, 0.04, 0.7, 5.9)
    box(r, "fn_hz", "BK_Hazard", -2.0, 2.0, -0.22, -0.2, 3.4, 4.2)


@piece("defence", "Fence_Gate", "sliding gate in fence frame")
def _(r):
    for x in (-W / 2 + 0.3, W / 2 - 0.3):
        box(r, "fg_post", "BK_Frame", x - 0.35, x + 0.35, -0.35, 0.35, 0, 7.0)
    box(r, "fg_top", "BK_Frame", -W / 2, W / 2, -0.25, 0.25, 6.6, 7.0)
    box(r, "fg_leaf", "BK_Frame", -W / 2 + 1.0, 1.0, -0.15, 0.15, 0.6, 6.2)
    for i in range(8):
        box(r, "fg_mesh_grille%d" % i, "BK_Navy", -W / 2 + 1.3 + i * 1.0, -W / 2 + 1.4 + i * 1.0, -0.05, 0.05, 0.9, 5.9)
    box(r, "fg_rail", "BK_Frame", -W / 2, W / 2, -0.3, 0.3, 0, 0.5)
    box(r, "fg_light", "BK_Glow", -0.3, 0.3, -0.3, 0.3, 7.0, 7.4)


@piece("defence", "Fence_Post", "heavy fence corner/end post")
def _(r):
    box(r, "fp_base", "BK_Frame", -0.7, 0.7, -0.7, 0.7, 0, 0.8)
    box(r, "fp_post", "BK_Frame", -0.35, 0.35, -0.35, 0.35, 0.8, 7.0)
    box(r, "fp_cap", "BK_Frame", -0.5, 0.5, -0.5, 0.5, 7.0, 7.3)
    box(r, "fp_lamp", "BK_Glow", -0.2, 0.2, -0.38, -0.34, 5.8, 6.2)
    box(r, "fp_hz", "BK_Hazard", -0.36, 0.36, -0.37, -0.35, 1.2, 2.2)


@piece("defence", "Jersey_Barrier", "concrete jersey barrier 7.14 long")
def _(r):
    box(r, "jb_base", "BK_Soil", -3.57, 3.57, -1.1, 1.1, 0, 1.2)
    box(r, "jb_mid", "BK_Soil", -3.57, 3.57, -0.8, 0.8, 1.2, 2.8)
    box(r, "jb_top", "BK_Soil", -3.57, 3.57, -0.45, 0.45, 2.8, 3.5)
    box(r, "jb_hz", "BK_Hazard", -2.5, 2.5, -0.82, -0.78, 1.6, 2.4)


@piece("defence", "Tank_Trap", "czech hedgehog, 3 crossed beams")
def _(r):
    rbox(r, "tt_a", "BK_Frame", 0, 0, 2.2, 0.5, 0.5, 5.2, rx=35, ry=0)
    rbox(r, "tt_b", "BK_Frame", 0, 0, 2.2, 0.5, 0.5, 5.2, rx=-35, ry=0)
    rbox(r, "tt_c", "BK_Frame", 0, 0, 2.2, 0.5, 0.5, 5.2, ry=35)
    box(r, "tt_hz", "BK_Hazard", -0.3, 0.3, -0.3, 0.3, 2.0, 2.6)


@piece("defence", "Watch_Platform", "open sentry deck on 4 legs at z=8, ladder + rail")
def _(r):
    for x in (-3.0, 3.0):
        for y in (-3.0, 3.0):
            box(r, "wp_leg", "BK_Frame", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0, 8.0)
    rbox(r, "wp_xb1", "BK_Frame", 0, -3.0, 4.0, 6.0, 0.2, 0.2, ry=0)
    box(r, "wp_deck", "BK_Navy", -3.6, 3.6, -3.6, 3.6, 8.0, 8.4)
    _rail(r, "wp_r1", -3.6, 3.6, 3.5, z0=8.4, posts=3)
    _rail(r, "wp_r2", -3.6, 3.6, -3.5, z0=8.4, posts=3)
    box(r, "wp_wall", "BK_Panel", -3.6, 3.6, 3.4, 3.6, 8.4, 11.0)
    box(r, "wp_roof", "BK_Frame", -3.9, 3.9, -3.9, 3.9, 11.0, 11.4)
    box(r, "wp_light", "BK_Glow", -1.0, 1.0, -3.95, -3.9, 10.6, 10.9)


@piece("defence", "Gatehouse", "guard booth 7.14 x 5.4 x 8 with window and roof")
def _(r):
    box(r, "gh_base", "BK_Frame", -3.57, 3.57, -2.7, 2.7, 0, 1.0)
    box(r, "gh_body", "BK_Panel", -3.3, 3.3, -2.4, 2.4, 1.0, 7.4)
    window_cut(r, "gh", 0, w=4.0, z0=3.6, z1=6.0)
    box(r, "gh_roof", "BK_Frame", -3.8, 3.8, -3.0, 3.0, 7.4, 8.2)
    box(r, "gh_hz", "BK_Hazard", -3.3, 3.3, -2.45, -2.4, 0.2, 0.9)
    box(r, "gh_light", "BK_Glow", -0.6, 0.6, -3.05, -3.0, 7.6, 8.0)


@piece("defence", "Bunker_Module", "squat armoured bunker 14.28 x 10 x 6 w/ firing slit")
def _(r):
    box(r, "bm_base", "BK_Frame", -W / 2, W / 2, -5.0, 5.0, 0, 1.2)
    box(r, "bm_body", "BK_Panel", -W / 2 + 0.4, W / 2 - 0.4, -4.6, 4.6, 1.2, 5.4)
    box(r, "bm_roof", "BK_Frame", -W / 2, W / 2, -5.0, 5.0, 5.4, 6.2)
    box(r, "bm_slit", "BK_Navy", -3.0, 3.0, -4.65, -4.55, 3.2, 3.9)
    box(r, "bm_slitF", "BK_Frame", -3.3, 3.3, -4.7, -4.6, 3.9, 4.2)
    box(r, "bm_door", "BK_Navy", 4.0, 6.2, -4.65, -4.55, 1.2, 4.4)
    box(r, "bm_hz", "BK_Hazard", -W / 2 + 1, W / 2 - 1, -5.02, -4.98, 0.2, 1.1)
    box(r, "bm_light", "BK_Glow", -1.6, 1.6, -5.05, -4.95, 5.0, 5.25)


@piece("defence", "Mortar_Pit", "ring wall 5.4 dia with mortar tube")
def _(r):
    cyl(r, "mp_wall", "BK_Soil", 0, 0, 0, 2.6, 4.2, axis="z", seg=18)
    cyl(r, "mp_hole", "BK_Frame", 0, 0, 2.6, 2.7, 3.0, axis="z", seg=18)
    box(r, "mp_base", "BK_Frame", -1.4, 1.4, -1.4, 1.4, 2.6, 3.0)
    rbox(r, "mp_tube", "BK_Frame", 0, 0, 4.0, 0.9, 0.9, 3.8, rx=18)


@piece("defence", "Searchlight", "pedestal searchlight")
def _(r):
    cyl(r, "sl_ped", "BK_Frame", 0, 0, 0, 3.0, 0.5, axis="z", seg=10)
    box(r, "sl_base", "BK_Frame", -1.0, 1.0, -1.0, 1.0, 0, 0.5)
    rbox(r, "sl_head", "BK_Frame", 0, 0, 3.8, 1.8, 1.8, 1.8, rx=-20)
    box(r, "sl_lens", "BK_Glow", -0.6, 0.6, -1.0, -0.9, 3.4, 4.2)


@piece("defence", "Ammo_Stack", "stacked ammo crates 5.4 x 3 x 3.6")
def _(r):
    for i in range(3):
        box(r, "as_a%d" % i, "BK_Navy", -2.6 + i * 1.75, -0.95 + i * 1.75, -1.2, 1.2, 0, 1.6)
    for i in range(2):
        box(r, "as_b%d" % i, "BK_Navy", -1.75 + i * 1.75, -0.1 + i * 1.75, -1.2, 1.2, 1.6, 3.2)
    box(r, "as_hz", "BK_Hazard", -2.4, 2.4, -1.22, -1.2, 0.3, 0.9)


@piece("defence", "Crate_Single", "single supply crate 3.2 cube")
def _(r):
    box(r, "cr_body", "BK_Navy", -1.6, 1.6, -1.6, 1.6, 0, 3.2)
    for s in (-1, 1):
        box(r, "cr_band", "BK_Frame", s * 1.2 - 0.18, s * 1.2 + 0.18, -1.65, 1.65, 0, 3.25)
    box(r, "cr_hz", "BK_Hazard", -1.0, 1.0, -1.62, -1.6, 1.0, 1.8)


@piece("defence", "Sign_Post", "hazard sign on post")
def _(r):
    cyl(r, "sp_post", "BK_Frame", 0, 0, 0, 6.0, 0.2, axis="z", seg=8)
    box(r, "sp_base", "BK_Frame", -0.6, 0.6, -0.6, 0.6, 0, 0.4)
    box(r, "sp_plate", "BK_Hazard", -1.5, 1.5, -0.12, -0.05, 3.6, 5.8)
    box(r, "sp_back", "BK_Frame", -1.55, 1.55, -0.05, 0.1, 3.55, 5.85)
    box(r, "sp_glow", "BK_Glow", -0.8, 0.8, -0.16, -0.12, 4.3, 5.1)


# ---------------------------------------------------------------- RUBBLE
@piece("rubble", "Rubble_Small", "small debris pile 5 x 5")
def _(r):
    rubble(r, "rs", 0, 0, n=8, spread=2.2, seed=41)


@piece("rubble", "Rubble_Large", "large collapse pile 12 x 8, with rebar")
def _(r):
    rubble(r, "rl", 0, 0, n=18, spread=5.5, seed=43, big=1.5)
    rebar(r, "rl", 0, 0, 1.2, n=5, span=5.0, length=2.4)


@piece("rubble", "Debris_Wall", "toppled wall slab on rubble")
def _(r):
    rbox(r, "dw_slab", "BK_Panel", 0, 0, 2.2, 7.0, 1.0, 4.5, rx=-52, rz=6)
    rubble(r, "dw", 0, -1.8, n=8, spread=4.0, seed=47)


@piece("rubble", "Debris_Pipes", "fallen pipes and tangled rebar")
def _(r):
    cyl(r, "dp_pipe1", "BK_Frame", 0.5, 0.6, -4.0, 4.0, 0.5, axis="x", seg=10)
    rbox(r, "dp_pipe2", "BK_Frame", 0, 1.4, 0.8, 7.0, 0.9, 0.9, rz=25)
    rbox(r, "dp_pipe3", "BK_Frame", -1.0, -1.2, 0.6, 5.5, 0.7, 0.7, rz=-35)
    rebar(r, "dp", 0, 0, 0.2, n=4, span=4.0, length=1.2)
    rubble(r, "dp", 0, 0, n=5, spread=3.0, seed=53, big=0.7)


@piece("rubble", "Burnt_Crate", "charred crate with scattered boards")
def _(r):
    box(r, "bc_body", "BK_Navy", -1.4, 1.4, -1.4, 1.4, 0, 2.2)
    rbox(r, "bc_board1", "BK_Frame", 2.0, 0.8, 0.25, 2.8, 0.2, 0.5, rz=20)
    rbox(r, "bc_board2", "BK_Frame", -2.0, -1.4, 0.15, 2.4, 0.2, 0.4, rz=-35)
    rubble(r, "bc", 0, 0, n=3, spread=2.2, seed=59, big=0.4)


# ---------------------------------------------------------------- MISC VARIANTS OF v0 PIECES
@piece("misc", "Floor_Panel_Damaged", "Floor_Panel with missing plate and rebar")
def _(r):
    box(r, "fpd_a", "BK_Navy", -7.14, 0, -7.14, 7.14, 0, 1.2)
    box(r, "fpd_b", "BK_Navy", 0, 7.14, -7.14, -2.0, 0, 1.2)
    rebar(r, "fpd", 3.5, 2.5, 0.0, n=4, span=3.0, length=1.4)
    rubble(r, "fpd", 3.5, 3.0, n=4, spread=2.0, seed=61, big=0.5)


@piece("misc", "Floor_Grate", "Floor_Panel as steel grating")
def _(r):
    box(r, "fgr_frame_a", "BK_Frame", -7.14, 7.14, -7.14, -6.7, 0, 1.0)
    box(r, "fgr_frame_b", "BK_Frame", -7.14, 7.14, 6.7, 7.14, 0, 1.0)
    box(r, "fgr_frame_c", "BK_Frame", -7.14, -6.7, -7.14, 7.14, 0, 1.0)
    box(r, "fgr_frame_d", "BK_Frame", 6.7, 7.14, -7.14, 7.14, 0, 1.0)
    for i in range(14):
        box(r, "fgr_grille%d" % i, "BK_Navy", -6.7 + i * 0.96, -6.7 + i * 0.96 + 0.3, -6.7, 6.7, 0.5, 0.9)


@piece("misc", "Roof_Gable_Damaged", "gable roof with collapsed corner (half model: 2 planes)")
def _(r):
    rbox(r, "rgd_a", "BK_Navy", -11.0, 0.0, 3.0, 25.0, 34.0, 0.8, ry=-28)
    rbox(r, "rgd_b", "BK_Navy", 11.0, 0.0, 3.0, 25.0, 34.0, 0.8, ry=28)
    box(r, "rgd_ridge", "BK_Frame", -0.8, 0.8, -17.0, 17.0, 5.6, 6.1)
    rebar(r, "rgd", 12.0, 8.0, 1.5, n=4, span=4.0, length=2.0)
    rubble(r, "rgd", 12.0, 8.0, n=6, spread=3.0, seed=67, big=1.0)


@piece("misc", "Stairs_Damaged", "Stairs with missing upper steps")
def _(r):
    for i in range(6):
        box(r, "std_step%d" % i, "BK_Navy" if i % 2 else "BK_Panel", -4.5, 4.5, -5.6 + i * 1.0, -4.6 + i * 1.0, 0, (i + 1) * 0.83)
    rebar(r, "std", 0, 0.5, 5.0, n=3, span=6.0, length=1.4)
    rubble(r, "std", 0, 3.5, n=5, spread=3.0, seed=71, big=0.6)


@piece("misc", "Railing_Broken", "Railing with two posts snapped")
def _(r):
    for i, x in enumerate((-6.9, -3.5, 0.0, 3.5, 6.9)):
        h = 4.1 if i in (0, 4) else (1.2 if i == 2 else 4.1)
        box(r, "rbk_post%d" % i, "BK_Frame", x - 0.15, x + 0.15, -0.15, 0.15, 0, h)
    box(r, "rbk_top", "BK_Frame", -7.1, -3.5, -0.1, 0.1, 3.9, 4.1)
    rbox(r, "rbk_hang", "BK_Frame", 5.0, 0, 2.2, 4.0, 0.12, 0.12, ry=55)
    box(r, "rbk_mid", "BK_Frame", -7.1, -3.5, -0.07, 0.07, 2.0, 2.12)


@piece("misc", "Light_Mast_Short", "short floodlight mast 10 tall")
def _(r):
    box(r, "lms_base", "BK_Frame", -1.2, 1.2, -1.2, 1.2, 0, 0.8)
    cyl(r, "lms_pole", "BK_Frame", 0, 0, 0.8, 9.2, 0.3, axis="z", seg=8)
    box(r, "lms_head", "BK_Frame", -1.6, 1.6, -0.5, 0.5, 9.2, 9.7)
    for x in (-1.1, 0, 1.1):
        box(r, "lms_lamp", "BK_Glow", x - 0.35, x + 0.35, -0.56, -0.5, 9.3, 9.6)


@piece("misc", "Antenna_Short", "short comms whip antenna on pad")
def _(r):
    box(r, "ans_base", "BK_Frame", -1.2, 1.2, -1.2, 1.2, 0, 0.8)
    cyl(r, "ans_mast", "BK_Frame", 0, 0, 0.8, 9.0, 0.2, axis="z", seg=6)
    box(r, "ans_dipole", "BK_Frame", -1.8, 1.8, -0.08, 0.08, 7.5, 7.7)
    box(r, "ans_beacon", "BK_Glow", -0.18, 0.18, -0.18, 0.18, 9.0, 9.4)


@piece("misc", "Turret_Mount", "empty hardpoint ring for Turret (pivot bottom-centre)")
def _(r):
    cyl(r, "tm_ring", "BK_Frame", 0, 0, 0, 1.0, 2.6, axis="z", seg=16)
    cyl(r, "tm_top", "BK_Navy", 0, 0, 1.0, 1.2, 2.2, axis="z", seg=16)
    box(r, "tm_glow", "BK_Glow", -0.4, 0.4, -2.65, -2.55, 0.4, 0.7)
