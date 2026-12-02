"""GF Kit_BK v2 - defence family (23 pieces)."""
import bpy
import math

from gfkit_v2 import (W, T, H, piece, box, rbox, cyl, _obj_va, cbox, recess, band, rib, pad,
                      housing, louvres, slit, jag, rubble, rebar, _rng)


@piece("defence", "Crate_Single", "single supply crate", (120, 400))
def _(r):
    cbox(r, "cs_body", "BK_Navy", -1.6, 1.6, -1.6, 1.6, 0, 2.5, ch=0.10)
    # corner castings: what makes a crate read as a cargo container rather than a box
    for sx in (-1, 1):
        for sy in (-1, 1):
            cbox(r, "cs_post%d%d" % (sx, sy), "BK_Frame", sx * 1.6 - sx * 0.26, sx * 1.6,
                 sy * 1.6 - sy * 0.26, sy * 1.6, 0, 2.5, ch=0.05)
            box(r, "cs_lug%d%d" % (sx, sy), "BK_Frame", sx * 1.62 - sx * 0.18, sx * 1.62,
                sy * 0.55 - 0.12, sy * 0.55 + 0.12, 0.35, 0.62)
    box(r, "cs_lid", "BK_Frame", -1.62, 1.62, -1.62, 1.62, 2.5, 2.66)
    recess(r, "cs_lidpanel", "BK_Panel", 0, 2.58, 2.3, 1.2, 2.68, 2.50, depth=0.05, rim=0.10, side=-1)
    for s in (-1, 1):
        recess(r, "cs_side%d" % s, "BK_Panel", 0, 1.35, 2.3, 1.5, s * 1.62, s * 1.44,
               depth=0.06, rim=0.12, side=s)
        slit(r, "cs_hz%d" % s, "BK_Hazard", -1.25, 1.25, s * 1.63, 0.55, 0.85, depth=0.04)
    cbox(r, "cs_latch", "BK_Frame", 0.8, 1.4, -1.72, -1.60, 1.6, 2.15, ch=0.03)
    box(r, "cs_hinge", "BK_Frame", -1.5, -0.9, -1.70, -1.62, 2.30, 2.44)


@piece("defence", "Ammo_Stack", "stacked ammo crates", (150, 600))
def _(r):
    def boxc(nm, cx, cy, cz, sx, sy, sz):
        cbox(r, nm, "BK_Navy", cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz, cz + sz, ch=0.07)
        box(r, nm + "_lid", "BK_Frame", cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz + sz, cz + sz + 0.10)
        for k in (-1, 1):
            box(r, nm + "_b%d" % k, "BK_Frame", cx + k * (sx / 2) - 0.05, cx + k * (sx / 2) + 0.05,
                cy - sy / 2, cy + sy / 2, cz + 0.08, cz + sz - 0.08)
        recess(r, nm + "_f", "BK_Panel", cx, cz + sz * 0.6, sx * 0.62, sz * 0.34,
               cy - sy / 2 - 0.01, cy - sy / 2 + 0.10, depth=0.045, rim=0.08, side=-1)
        slit(r, nm + "_hz", "BK_Hazard", cx - sx * 0.3, cx + sx * 0.3, cy - sy / 2 - 0.02,
             cz + 0.18, cz + 0.34, depth=0.03)
    boxc("am_a", -1.3, 0, 0, 2.7, 2.9, 1.45)
    boxc("am_b", 1.5, 0, 0, 2.7, 2.9, 1.45)
    boxc("am_c", 0.1, 0, 1.55, 2.7, 2.9, 1.35)
    box(r, "am_pal", "BK_Soil", -3.0, 3.0, -1.8, 1.8, 0, 0.16)


@piece("defence", "Sandbags_Line", "straight sandbag stack", (200, 700))
def _(r):
    rows = ((0.0, 6, 0.0), (0.50, 5, 0.88), (1.00, 6, 0.0))
    for ri, (z, n, off) in enumerate(rows):
        for i in range(n):
            rr = _rng(400 + ri * 11 + i)
            span = W - 1.1
            x = -span / 2 + span * (i + 0.5) / n + (off - 0.44 if n == 5 else 0)
            # layered bag: a squat tapered cushion, not a cube
            cbox(r, "sb_%d_%d" % (ri, i), "BK_Soil", x - 0.86 - rr() * 0.10, x + 0.86 + rr() * 0.10,
                 -0.52, 0.52, z + 0.04, z + 0.52, ch=0.22, taper=0.16)
    box(r, "sb_base", "BK_Soil", -W / 2, W / 2, -0.60, 0.60, 0, 0.10)


@piece("defence", "Sandbag_Corner", "L corner of sandbags", (200, 700))
def _(r):
    for row in range(3):
        z = row * 0.50
        for i in range(4):
            rr = _rng(430 + row * 9 + i)
            x = -3.5 + i * 1.75
            cbox(r, "sbc_x%d_%d" % (row, i), "BK_Soil", x - 0.82, x + 0.82, -0.50, 0.50,
                 z + 0.04, z + 0.46, ch=0.19, taper=0.10)
        for j in range(1, 4):
            rr = _rng(470 + row * 9 + j)
            y = -3.5 + j * 1.75
            cbox(r, "sbc_y%d_%d" % (row, j), "BK_Soil", -0.50, 0.50, y - 0.82, y + 0.82,
                 z + 0.04, z + 0.46, ch=0.19, taper=0.10)
    box(r, "sbc_base", "BK_Soil", -4.6, 0.90, -4.6, 0.90, 0, 0.10)


@piece("defence", "Jersey_Barrier", "concrete jersey barrier", (100, 450))
def _(r):
    L = 7.14
    prof = [(-0.62, 0.0), (0.62, 0.0), (0.62, 0.34), (0.30, 1.15), (0.20, 3.0), (-0.20, 3.0), (-0.30, 1.15), (-0.62, 0.34)]
    A = [(y, z) for (y, z) in prof]
    V = []
    for x in (-L / 2, L / 2):
        for (y, z) in A:
            V.append((x, y, z))
    n = len(A)
    F = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, n + j, n + i))
    _obj_va(r, "jb_body", "BK_Soil", V, F)
    for s in (-1, 1):
        box(r, "jb_hz%d" % s, "BK_Hazard", -L / 2 + 0.4, L / 2 - 0.4, s * 0.215 - s * 0.02,
            s * 0.215 + s * 0.02, 2.35, 2.75)


@piece("defence", "Tank_Trap", "czech hedgehog, three crossed beams", (100, 450))
def _(r):
    for i, (rx, ry, rz) in enumerate([(45, 0, 45), (-45, 0, 45), (0, 90, 0)]):
        rbox(r, "tt_beam%d" % i, "BK_Frame", 0, 0, 1.55, 0.34, 0.34, 4.6, rx=rx, ry=ry, rz=rz)
    for i in range(3):
        a = 2 * math.pi * i / 3
        pad(r, "tt_foot%d" % i, "BK_Soil", math.cos(a) * 1.4, math.sin(a) * 1.4, 0.8, 0.8, 0, 0.22, ch=0.06)
    cyl(r, "tt_hub", "BK_Frame", 0, 0, 1.35, 1.75, 0.30, axis="z", seg=8)


@piece("defence", "Fence", "chain-link style fence panel", (150, 650))
def _(r):
    for s in (-1, 1):
        cbox(r, "fe_post%d" % s, "BK_Frame", s * (W / 2 - 0.12) - 0.12, s * (W / 2 - 0.12) + 0.12,
             -0.12, 0.12, 0, 6.0, ch=0.03)
    cbox(r, "fe_top", "BK_Frame", -W / 2, W / 2, -0.10, 0.10, 5.75, 5.95, ch=0.02)
    cbox(r, "fe_bot", "BK_Frame", -W / 2, W / 2, -0.08, 0.08, 0.22, 0.36, ch=0.02)
    n = 7
    for i in range(n):
        x = -W / 2 + W * (i + 0.5) / n
        box(r, "fe_wire%d" % i, "BK_Frame", x - 0.035, x + 0.035, -0.035, 0.035, 0.36, 5.75)
    for j in range(4):
        z = 0.36 + (5.75 - 0.36) * (j + 0.5) / 4
        box(r, "fe_rail%d" % j, "BK_Frame", -W / 2, W / 2, -0.03, 0.03, z - 0.03, z + 0.03)


@piece("defence", "Fence_Post", "heavy fence corner post", (100, 400))
def _(r):
    cbox(r, "fp_post", "BK_Frame", -0.30, 0.30, -0.30, 0.30, 0, 6.4, ch=0.06, taper=0.03)
    cbox(r, "fp_cap", "BK_Frame", -0.42, 0.42, -0.42, 0.42, 6.4, 6.75, ch=0.05, taper=0.20)
    cbox(r, "fp_base", "BK_Soil", -0.62, 0.62, -0.62, 0.62, 0, 0.55, ch=0.08)
    for s in (-1, 1):
        rib(r, "fp_brace%d" % s, "BK_Frame", s * 0.28 - 0.06, s * 0.28 + 0.06, -0.06, 0.06, 0.55, 2.6, lean=0.7)
    box(r, "fp_glow", "BK_Glow", -0.14, 0.14, -0.32, -0.29, 5.6, 5.9)


@piece("defence", "Fence_Gate", "sliding gate in a fence frame", (250, 800))
def _(r):
    for s in (-1, 1):
        cbox(r, "fg_post%d" % s, "BK_Frame", s * (W / 2 - 0.14) - 0.16, s * (W / 2 - 0.14) + 0.16,
             -0.16, 0.16, 0, 6.4, ch=0.05)
    cbox(r, "fg_track", "BK_Frame", -W / 2, W / 2, -0.10, 0.10, 0.10, 0.30, ch=0.04)
    for i in range(5):
        x0 = -W / 2 + 1.2 + i * 1.9
        cbox(r, "fg_bar%d" % i, "BK_Frame", x0, x0 + 0.16, -0.12, 0.12, 0.30, 5.9, ch=0.03)
    for j in range(3):
        z = 0.35 + j * 2.1
        cbox(r, "fg_rail%d" % j, "BK_Frame", -W / 2 + 1.1, W / 2 - 1.1, -0.10, 0.10, z, z + 0.20, ch=0.03)
    for i in range(4):
        x = -W / 2 + 2.0 + i * 2.6
        box(r, "fg_hz%d" % i, "BK_Hazard", x, x + 0.9, -0.14, -0.12, 2.9, 3.3)


@piece("defence", "Barricade", "field barricade", (150, 600))
def _(r):
    cbox(r, "bq_base", "BK_Soil", -5.5, 5.5, -1.5, 1.5, 0, 1.05, ch=0.10, taper=0.10)
    for i in range(4):
        x0 = -5.0 + i * 2.6
        cbox(r, "bq_block%d" % i, "BK_Soil", x0, x0 + 2.2, -1.3, 1.3, 1.05, 3.4, ch=0.09, taper=0.08)
    cbox(r, "bq_rail", "BK_Frame", -5.4, 5.4, -0.16, 0.16, 3.4, 4.3, ch=0.05)
    for i in range(3):
        box(r, "bq_post%d" % i, "BK_Frame", -4.6 + i * 4.6 - 0.12, -4.6 + i * 4.6 + 0.12, -0.55, 0.55, 1.05, 3.5)
    for i in range(3):
        box(r, "bq_hz%d" % i, "BK_Hazard", -4.9 + i * 3.3, -3.1 + i * 3.3, -1.52, -1.48, 0.35, 0.7)


@piece("defence", "Boom_Gate", "boom barrier gate", (200, 700))
def _(r):
    cbox(r, "bg_post", "BK_Frame", -W / 2 + 0.3, -W / 2 + 2.0, -1.0, 1.0, 0, 6.0, ch=0.14, taper=0.05)
    cbox(r, "bg_housing", "BK_Frame", -W / 2 + 0.1, -W / 2 + 2.2, -1.15, 1.15, 4.2, 6.3, ch=0.10)
    cbox(r, "bg_base", "BK_Soil", -W / 2 + 0.1, -W / 2 + 2.2, -1.2, 1.2, 0, 0.55, ch=0.10)
    rbox(r, "bg_arm", "BK_Hazard", 3.4, 0, 4.9, 11.0, 0.34, 0.42, rz=-2.5)
    for i in range(3):
        box(r, "bg_band%d" % i, "BK_Frame", 0.6 + i * 3.0, 1.1 + i * 3.0, -0.19, 0.19, 4.72, 5.12)
    cbox(r, "bg_counter", "BK_Frame", W / 2 - 1.6, W / 2 - 0.4, -0.7, 0.7, 0, 4.2, ch=0.08)
    box(r, "bg_glow", "BK_Glow", -W / 2 + 0.6, -W / 2 + 1.6, -1.17, -1.15, 5.5, 5.9)


@piece("defence", "Sign_Post", "hazard sign on a post", (80, 300))
def _(r):
    cbox(r, "sp_post", "BK_Frame", -0.18, 0.18, -0.18, 0.18, 0, 7.0, ch=0.04)
    cbox(r, "sp_base", "BK_Soil", -0.6, 0.6, -0.6, 0.6, 0, 0.42, ch=0.07)
    cbox(r, "sp_plate", "BK_Frame", -1.4, 1.4, -0.10, 0.10, 4.4, 6.3, ch=0.06)
    slit(r, "sp_hz", "BK_Hazard", -1.2, 1.2, -0.11, 4.55, 5.05, depth=0.04)
    box(r, "sp_glow", "BK_Glow", -0.5, 0.5, -0.13, -0.11, 5.35, 5.95)
    rib(r, "sp_brace", "BK_Frame", -0.5, 0.5, -0.06, 0.06, 0.42, 2.2, lean=0.6)


@piece("defence", "Searchlight", "pedestal searchlight", (200, 700))
def _(r):
    cbox(r, "sl_base", "BK_Soil", -1.3, 1.3, -1.3, 1.3, 0, 0.75, ch=0.10)
    cbox(r, "sl_ped", "BK_Frame", -0.55, 0.55, -0.55, 0.55, 0.75, 3.6, ch=0.08, taper=0.05)
    cbox(r, "sl_yoke", "BK_Frame", -1.35, 1.35, -0.20, 0.20, 3.6, 4.3, ch=0.07)
    o = cyl(r, "sl_body", "BK_Frame", 0, 0, -0.85, 0.85, 0.85, axis="x", seg=12)
    o.location = (0, 0, 4.9)
    o = cyl(r, "sl_lens", "BK_Glow", 0, 0, 0.85, 0.95, 0.78, axis="x", seg=12)
    o.location = (0, 0, 4.9)
    cyl(r, "sl_hood", "BK_Frame", 0, 0, 4.95, 5.65, 0.95, axis="z", seg=12)
    for s in (-1, 1):
        box(r, "sl_grip%d" % s, "BK_Frame", s * 1.35 - 0.18, s * 1.35 + 0.18, -0.22, 0.22, 2.4, 3.6)


@piece("defence", "Mortar_Pit", "ring wall with mortar tube", (250, 800))
def _(r):
    n = 12
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.cos(a) * 2.7, math.sin(a) * 2.7
        rbox(r, "mp_wall%d" % i, "BK_Soil", x, y, 0.62, 1.55, 0.85, 1.35, rz=math.degrees(a))
    box(r, "mp_floor", "BK_Soil", -2.4, 2.4, -2.4, 2.4, 0, 0.24)
    cyl(r, "mp_tube", "BK_Frame", 0, 0, 0.24, 4.3, 0.52, axis="z", seg=10)
    cyl(r, "mp_muzzle", "BK_Frame", 0, 0, 4.3, 4.55, 0.62, axis="z", seg=10)
    cbox(r, "mp_mount", "BK_Frame", -1.1, 1.1, -1.1, 1.1, 0.24, 1.1, ch=0.08)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        rbox(r, "mp_leg%d" % i, "BK_Frame", math.cos(a) * 1.2, math.sin(a) * 1.2, 0.7,
             0.26, 0.26, 2.2, rx=28, rz=math.degrees(a))
    box(r, "mp_glow", "BK_Glow", -0.35, 0.35, -2.44, -2.40, 0.35, 0.62)


@piece("defence", "Watch_Platform", "open sentry deck on four legs", (400, 1100))
def _(r):
    S2 = 3.4
    for sx in (-1, 1):
        for sy in (-1, 1):
            cbox(r, "wp_leg%d%d" % (sx, sy), "BK_Frame", sx * S2 - 0.24, sx * S2 + 0.24,
                 sy * S2 - 0.24, sy * S2 + 0.24, 0, 8.0, ch=0.07, taper=0.03)
            cbox(r, "wp_foot%d%d" % (sx, sy), "BK_Soil", sx * S2 - 0.60, sx * S2 + 0.60,
                 sy * S2 - 0.60, sy * S2 + 0.60, 0, 0.40, ch=0.09)
    for z in (3.6, 7.4):
        for s in (-1, 1):
            box(r, "wp_tie%d_%d" % (z, s), "BK_Frame", -S2, S2, s * 0.12 - 0.06, s * 0.12 + 0.06, z, z + 0.22)
            box(r, "wp_tie2%d_%d" % (z, s), "BK_Frame", s * 0.12 - 0.06, s * 0.12 + 0.06, -S2, S2, z, z + 0.22)
    cbox(r, "wp_deck", "BK_Navy", -S2 - 0.5, S2 + 0.5, -S2 - 0.5, S2 + 0.5, 8.0, 8.42, ch=0.10)
    for s in (-1, 1):
        for k in (-1, 1):
            box(r, "wp_rail%d_%d" % (s, k), "BK_Frame", -S2 - 0.5, S2 + 0.5,
                k * (S2 + 0.45) - 0.06, k * (S2 + 0.45) + 0.06, 8.42, 11.5)
    for i in range(4):
        x = -S2 - 0.4 + i * (2 * S2 + 0.8) / 3
        box(r, "wp_railp%d" % i, "BK_Frame", x - 0.08, x + 0.08, -S2 - 0.5, -S2 - 0.34, 8.42, 11.5)
    box(r, "wp_top", "BK_Frame", -S2 - 0.5, S2 + 0.5, -S2 - 0.5, -S2 - 0.34, 11.30, 11.55)


@piece("defence", "Gatehouse", "guard booth with window and roof", (300, 1000))
def _(r):
    cbox(r, "gh_body", "BK_Frame", -2.4, 2.4, -1.5, 1.5, 0, 5.6, ch=0.14, taper=0.04)
    cbox(r, "gh_base", "BK_Soil", -2.7, 2.7, -1.8, 1.8, 0, 0.72, ch=0.10)
    cbox(r, "gh_roof", "BK_Frame", -2.8, 2.8, -1.9, 1.9, 5.6, 6.2, ch=0.12, taper=0.24)
    housing(r, "gh_win", "BK_Frame", "BK_Glass", 0.0, 4.0, 2.4, 1.7, -1.52, depth=0.30)
    door_opening = None
    cbox(r, "gh_doorframe", "BK_Frame", 2.42, 2.62, -0.9, 0.9, 0.72, 4.6, ch=0.05)
    box(r, "gh_door", "BK_Navy", 2.40, 2.46, -0.80, 0.80, 0.80, 4.45)
    slit(r, "gh_hz", "BK_Hazard", -2.0, 2.0, -1.52, 1.0, 1.35, depth=0.05)
    box(r, "gh_glow", "BK_Glow", -1.1, 1.1, -1.54, -1.50, 5.25, 5.45)


@piece("defence", "Bunker_Module", "squat armoured bunker with firing slit", (700, 1800))
def _(r):
    cbox(r, "bm_body", "BK_Frame", -W / 2 + 0.4, W / 2 - 0.4, -5.0, 5.0, 0, 6.0, ch=0.18, taper=0.06)
    cbox(r, "bm_base", "BK_Soil", -W / 2, W / 2, -5.4, 5.4, 0, 1.15, ch=0.14, taper=0.10)
    cbox(r, "bm_roof", "BK_Frame", -W / 2 + 0.1, W / 2 - 0.1, -5.2, 5.2, 6.0, 6.8, ch=0.14, taper=0.26)
    box(r, "bm_parapet", "BK_Frame", -W / 2 + 0.5, W / 2 - 0.5, -4.9, 4.9, 6.8, 7.15)
    for s in (-1, 1):
        xa, xb = -3.2, 2.0
        za, zb = 3.2, 4.1
        yf = s * 5.02
        yb = yf - s * 0.55
        V = [(xa, yf, za), (xb, yf, za), (xb, yf, zb), (xa, yf, zb),
             (xa + 0.1, yb, za + 0.1), (xb - 0.1, yb, za + 0.1),
             (xb - 0.1, yb, zb - 0.1), (xa + 0.1, yb, zb - 0.1)]
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if s < 0:
            F = [tuple(reversed(f)) for f in F]
        _obj_va(r, "bm_slit%d" % s, "BK_Frame", V, F)
        cbox(r, "bm_brow%d" % s, "BK_Frame", -3.6, 2.4, yf - s * 0.66, yf - s * 0.30, 4.1, 4.62, ch=0.06)
        cbox(r, "bm_sill%d" % s, "BK_Frame", -3.4, 2.2, yf - s * 0.52, yf - s * 0.20, 2.95, 3.2, ch=0.05)
        recess(r, "bm_arm%d" % s, "BK_Panel", -0.6, 1.7, 8.2, 1.5, yf - s * 0.02, yf - s * 0.34,
               depth=0.08, rim=0.13, side=s)
        for k in (-1, 1):
            cbox(r, "bm_jamb%d_%d" % (s, k), "BK_Frame", (k * 3.3) - 0.22, (k * 3.3) + 0.22,
                 yf - s * 0.44, yf - s * 0.02, 2.9, 4.7, ch=0.05)
    louvres(r, "bm_louvre", "BK_Frame", W / 2 - 0.42, 4.9, 3.2, 1.6, 5.02, n=4, depth=0.22, pitch_deg=32)
    cyl(r, "bm_exh", "BK_Frame", -4.4, 4.0, 6.8, 8.4, 0.30, axis="z", seg=8)
    cbox(r, "bm_hatch", "BK_Navy", 2.6, 4.6, 2.4, 4.4, 6.8, 7.1, ch=0.07)
    box(r, "bm_hatchrib", "BK_Frame", 2.7, 4.5, 3.3, 3.5, 7.1, 7.2)
    cyl(r, "bm_periscope", "BK_Frame", 0.4, -3.4, 6.8, 8.7, 0.22, axis="z", seg=8)
    box(r, "bm_periscopehead", "BK_Frame", 0.05, 0.75, -3.75, -3.05, 8.7, 9.05)
    for s in (-1, 1):
        slit(r, "bm_hz%d" % s, "BK_Hazard", -W / 2 + 1.6, W / 2 - 1.6, s * 5.06, 1.4, 1.8, depth=0.05)
    box(r, "bm_glow", "BK_Glow", -2.2, 2.2, -5.10, -5.02, 5.6, 5.9)
    box(r, "bm_glow2", "BK_Glow", 1.4, 2.6, 4.94, 5.02, 2.1, 2.35)


@piece("defence", "Turret", "automated turret", (600, 1600))
def _(r):
    cyl(r, "tu_base", "BK_Frame", 0, 0, 0, 1.1, 2.6, axis="z", seg=14)
    cyl(r, "tu_ring", "BK_Navy", 0, 0, 1.1, 1.5, 2.25, axis="z", seg=14)
    for i in range(6):
        a = 2 * math.pi * i / 6
        box(r, "tu_lug%d" % i, "BK_Frame", math.cos(a) * 2.2 - 0.20, math.cos(a) * 2.2 + 0.20,
            math.sin(a) * 2.2 - 0.20, math.sin(a) * 2.2 + 0.20, 1.1, 1.55)
    cbox(r, "tu_body", "BK_Frame", -1.8, 1.8, -1.6, 1.6, 1.5, 4.4, ch=0.16, taper=0.06)
    cbox(r, "tu_mantlet", "BK_Frame", -1.05, 1.05, -2.35, -1.55, 2.35, 3.95, ch=0.12, taper=0.10)
    for s in (-1, 1):
        rbox(r, "tu_arm%d" % s, "BK_Frame", s * 1.45, -0.55, 3.05, 0.55, 2.1, 1.15, rz=s * 4)
        box(r, "tu_ammo%d" % s, "BK_Navy", s * 1.9 - 0.35, s * 1.9 + 0.35, -0.9, 0.9, 1.7, 3.3)
        for k in range(3):
            box(r, "tu_ammostrap%d_%d" % (s, k), "BK_Frame", s * 1.9 - 0.38, s * 1.9 + 0.38,
                -0.95, 0.95, 1.9 + k * 0.45, 2.05 + k * 0.45)
    o = cyl(r, "tu_barrel", "BK_Frame", 0, 0, 0, 6.6, 0.26, axis="y", seg=10)
    o.location = (0, -3.7, 3.05)
    o = cyl(r, "tu_shroud", "BK_Frame", 0, 0, 0, 2.4, 0.42, axis="y", seg=10)
    o.location = (0, -2.0, 3.05)
    for k in range(3):
        o = cyl(r, "tu_vent%d" % k, "BK_Frame", 0, 0, -0.06, 0.06, 0.46, axis="y", seg=10)
        o.location = (0, -1.4 - k * 0.7, 3.05)
    o = cyl(r, "tu_brake", "BK_Frame", 0, 0, 0, 0.9, 0.38, axis="y", seg=10)
    o.location = (0, -7.0, 3.05)
    cbox(r, "tu_sight", "BK_Frame", 0.55, 1.35, -2.6, -1.5, 3.95, 4.75, ch=0.07)
    box(r, "tu_lens", "BK_Cyan", 0.62, 1.28, -2.66, -2.60, 4.05, 4.55)
    louvres(r, "tu_louvre", "BK_Frame", 0, 2.4, 2.4, 1.0, 1.62, n=3, depth=0.18, pitch_deg=30)
    box(r, "tu_conduit", "BK_Frame", -0.16, 0.16, 1.6, 1.75, 1.5, 3.6)
    box(r, "tu_glow", "BK_Glow", -0.8, 0.8, -1.66, -1.60, 1.85, 2.10)


@piece("defence", "Howitzer", "towed artillery piece", (700, 1800))
def _(r):
    for s in (-1, 1):
        cbox(r, "hz_trail%d" % s, "BK_Frame", s * 1.6 - 0.30, s * 1.6 + 0.30, 1.0, 7.2, 0, 0.85,
             ch=0.08, taper=0.06)
        rbox(r, "hz_out%d" % s, "BK_Frame", s * 2.0, 4.2, 0.5, 2.8, 0.55, 0.55, rz=-s * 24)
        cbox(r, "hz_spade%d" % s, "BK_Soil", s * 1.6 - 0.60, s * 1.6 + 0.60, 6.2, 7.6, 0, 0.60, ch=0.08)
        box(r, "hz_cross%d" % s, "BK_Frame", s * 1.6 - 0.12, s * 1.6 + 0.12, 2.1, 3.1, 0.30, 1.55)
    o = cyl(r, "hz_axle", "BK_Frame", 0, 0, -2.6, 2.6, 0.30, axis="x", seg=8)
    o.location = (0, 2.0, 1.35)
    for s in (-1, 1):
        o = cyl(r, "hz_wheel%d" % s, "BK_Frame", 0, 0, -0.34, 0.34, 1.6, axis="x", seg=14)
        o.location = (s * 2.3, 2.0, 1.6)
        o = cyl(r, "hz_hub%d" % s, "BK_Panel", 0, 0, -0.40, 0.40, 0.62, axis="x", seg=10)
        o.location = (s * 2.3, 2.0, 1.6)
        for k in range(5):
            a = 2 * math.pi * k / 5
            box(r, "hz_spoke%d_%d" % (s, k), "BK_Frame", s * 2.3 + 0.06, s * 2.3 + 0.40,
                math.cos(a) * 1.1 - 0.07, math.cos(a) * 1.1 + 0.07,
                1.6 + math.sin(a) * 1.1 - 0.07, 1.6 + math.sin(a) * 1.1 + 0.07)
    cbox(r, "hz_cradle", "BK_Frame", -1.4, 1.4, -1.7, 1.7, 1.4, 3.3, ch=0.12, taper=0.08)
    o = cyl(r, "hz_trunnion", "BK_Frame", 0, 0, -1.55, 1.55, 0.34, axis="x", seg=8)
    o.location = (0, -1.0, 3.4)
    o = cyl(r, "hz_recoil", "BK_Frame", 0, 0, -1.4, 4.2, 0.52, axis="y", seg=12)
    o.location = (0, -2.2, 4.2)
    o.rotation_euler = (math.radians(14), 0, 0)
    o = cyl(r, "hz_barrel", "BK_Frame", 0, 0, -3.4, 6.6, 0.40, axis="y", seg=12)
    o.location = (0, -2.0, 4.35)
    o.rotation_euler = (math.radians(14), 0, 0)
    o = cyl(r, "hz_muzzle", "BK_Frame", 0, 0, 0, 0.8, 0.58, axis="y", seg=12)
    o.location = (0, -6.8, 5.4)
    o.rotation_euler = (math.radians(14), 0, 0)
    cbox(r, "hz_breech", "BK_Frame", -0.75, 0.75, 0.6, 2.2, 3.5, 5.0, ch=0.09, taper=0.08)
    box(r, "hz_sight", "BK_Frame", 0.78, 1.30, -0.4, 0.9, 4.2, 4.9)
    box(r, "hz_sightlens", "BK_Cyan", 0.82, 1.26, -0.46, -0.40, 4.35, 4.75)
    for s in (-1, 1):
        box(r, "hz_shield%d" % s, "BK_Panel", s * 1.45 - 0.09, s * 1.45 + 0.09, -0.4, 2.0, 1.8, 4.0)
        box(r, "hz_shieldrib%d" % s, "BK_Frame", s * 1.55 - 0.05, s * 1.55 + 0.05, -0.3, 1.9, 2.0, 3.8)
    cbox(r, "hz_ammobox", "BK_Navy", -2.3, -1.5, 2.6, 4.2, 0.6, 1.8, ch=0.06)
    box(r, "hz_glow", "BK_Glow", -0.5, 0.5, -1.76, -1.70, 2.2, 2.5)


@piece("defence", "Radar", "rotating radar installation", (800, 1800))
def _(r):
    cyl(r, "rd_base", "BK_Soil", 0, 0, 0, 1.0, 3.2, axis="z", seg=14)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        pad(r, "rd_foot%d" % i, "BK_Soil", math.cos(a) * 2.3, math.sin(a) * 2.3, 1.3, 1.3, 0, 0.55, ch=0.08)
    cyl(r, "rd_ped", "BK_Frame", 0, 0, 1.0, 6.6, 1.7, axis="z", seg=12, r2=1.15)
    for i in range(3):
        a = 2 * math.pi * i / 3
        rib(r, "rd_leg%d" % i, "BK_Frame", math.cos(a) * 1.0 - 0.20, math.cos(a) * 1.0 + 0.20,
            math.sin(a) * 1.0 - 0.20, math.sin(a) * 1.0 + 0.20, 1.0, 4.4, lean=0.45)
    cbox(r, "rd_cab", "BK_Frame", 2.4, 4.6, -1.2, 1.2, 0, 2.6, ch=0.10)
    louvres(r, "rd_cablouvre", "BK_Frame", 3.5, 1.6, 1.5, 1.2, -1.22, n=3, depth=0.16, pitch_deg=30)
    box(r, "rd_conduit", "BK_Frame", 1.6, 2.5, -0.16, 0.16, 0.5, 4.6)
    cbox(r, "rd_yoke", "BK_Frame", -1.3, 1.3, -1.1, 1.1, 6.6, 7.8, ch=0.11, taper=0.05)
    # parabolic dish: five facets stepping back and up, so the profile curves instead of reading flat
    facets = [(-5.0, 9.4, 3.0, 6), (-2.4, 11.0, 3.4, 16), (0.4, 11.9, 3.6, 0), (3.2, 11.0, 3.4, -16), (5.6, 9.4, 3.0, -6)]
    for i, (ox, cz, hh, tilt) in enumerate(facets):
        rbox(r, "rd_facet%d" % i, "BK_Panel", ox, 1.05 - abs(ox) * 0.10, cz, 2.7, 0.26, hh,
             rx=tilt, rz=-ox * 1.9)
        rbox(r, "rd_fedge%d" % i, "BK_Frame", ox, 1.10 - abs(ox) * 0.10, cz + hh / 2,
             2.9, 0.34, 0.30, rx=tilt, rz=-ox * 1.9)
    # backing frame + feed boom
    for k in (-1, 0, 1):
        rbox(r, "rd_rib%d" % (k + 1), "BK_Frame", k * 3.4, 0.85, 11.4, 0.32, 0.85, 6.6, rx=-14, rz=-k * 5)
    rbox(r, "rd_cross", "BK_Frame", 0, 0.90, 10.6, 9.6, 0.30, 0.34, rx=-10)
    rbox(r, "rd_feed", "BK_Frame", 0, -1.9, 12.2, 0.26, 3.0, 0.26, rx=-12)
    o = cyl(r, "rd_horn", "BK_Frame", 0, 0, -0.40, 0.40, 0.44, axis="y", seg=8)
    o.location = (0, -3.3, 13.0)
    o.rotation_euler = (math.radians(-12), 0, 0)
    cyl(r, "rd_hub", "BK_Frame", 0, 0, 7.8, 8.7, 0.60, axis="z", seg=10)
    cbox(r, "rd_counter", "BK_Frame", -0.9, 0.9, 1.7, 2.9, 9.6, 11.4, ch=0.08, taper=0.12)
    box(r, "rd_glow", "BK_Glow", -0.35, 0.35, -3.28, -3.22, 6.8, 7.1)
    box(r, "rd_glow2", "BK_Glow", -1.6, 1.6, -1.16, -1.10, 2.3, 2.5)


@piece("defence", "Shield_Emitter", "shield emitter pylon", (600, 1600))
def _(r):
    cyl(r, "se_base", "BK_Soil", 0, 0, 0, 0.90, 3.0, axis="z", seg=14)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.78
        pad(r, "se_foot%d" % i, "BK_Soil", math.cos(a) * 2.2, math.sin(a) * 2.2, 1.1, 1.1, 0, 0.5, ch=0.07)
    cbox(r, "se_cab", "BK_Frame", -1.5, 1.5, -1.5, 1.5, 0.90, 2.6, ch=0.10, taper=0.05)
    for s in (-1, 1):
        recess(r, "se_cabface%d" % s, "BK_Panel", 0, 1.75, 2.1, 1.1, s * 1.52, s * 1.28,
               depth=0.07, rim=0.11, side=s)
    box(r, "se_cabglow", "BK_Glow", -0.5, 0.5, -1.56, -1.50, 1.1, 1.35)
    cbox(r, "se_column", "BK_Frame", -1.05, 1.05, -1.05, 1.05, 2.6, 9.4, ch=0.15, taper=0.05)
    for i in range(3):
        z = 3.6 + i * 2.0
        cbox(r, "se_collar%d" % i, "BK_Frame", -1.24, 1.24, -1.24, 1.24, z, z + 0.40, ch=0.06, taper=0.05)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.78
        rib(r, "se_rib%d" % i, "BK_Frame", math.cos(a) * 1.05 - 0.16, math.cos(a) * 1.05 + 0.16,
            math.sin(a) * 1.05 - 0.16, math.sin(a) * 1.05 + 0.16, 2.9, 7.6, lean=0.35)
    # emitter head: open cradle, four exposed glowing vanes, crystal tip above the ring
    cbox(r, "se_head", "BK_Frame", -1.75, 1.75, -1.75, 1.75, 9.4, 10.5, ch=0.14, taper=0.22)
    cyl(r, "se_ring", "BK_Frame", 0, 0, 10.5, 11.0, 1.45, axis="z", seg=14)
    cyl(r, "se_ringin", "BK_Soil", 0, 0, 11.0, 11.06, 1.05, axis="z", seg=12)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        px, py = math.cos(a) * 0.62, math.sin(a) * 0.62
        # vane: tall thin glowing blade, visible from every side
        rbox(r, "se_vane%d" % i, "BK_Cyan", px, py, 12.3, 0.30, 0.86, 2.8, rz=math.degrees(a))
        rbox(r, "se_vanehold%d" % i, "BK_Frame", px * 1.75, py * 1.75, 11.35, 0.24, 0.42, 0.9, rz=math.degrees(a))
    cyl(r, "se_core", "BK_Cyan", 0, 0, 11.1, 13.9, 0.42, axis="z", seg=10, r2=0.22)
    cyl(r, "se_corecap", "BK_Frame", 0, 0, 13.9, 14.25, 0.30, axis="z", seg=10, r2=0.10)
    box(r, "se_conduit", "BK_Frame", 1.05, 1.45, -0.14, 0.14, 2.6, 9.4)
    box(r, "se_glow", "BK_Glow", -0.26, 0.26, -1.10, -1.05, 3.2, 8.8)


@piece("defence", "Light_Mast", "tall floodlight mast", (200, 700))
def _(r):
    cbox(r, "lm_base", "BK_Soil", -1.3, 1.3, -1.3, 1.3, 0, 0.95, ch=0.12)
    cbox(r, "lm_pole", "BK_Frame", -0.30, 0.30, -0.30, 0.30, 0.95, 17.6, ch=0.07, taper=0.04)
    for i in range(4):
        z = 3.0 + i * 3.6
        band(r, "lm_collar%d" % i, "BK_Panel", -0.40, 0.40, -0.40, 0.40, z, z + 0.24, ch=0.04)
    cbox(r, "lm_head", "BK_Frame", -2.4, 2.4, -0.60, 0.60, 17.6, 18.4, ch=0.10, taper=0.12)
    for x in (-1.6, -0.55, 0.55, 1.6):
        box(r, "lm_lamp%d" % int(x * 10), "BK_Glow", x - 0.42, x + 0.42, -0.66, -0.58, 17.72, 18.22)
    for s in (-1, 1):
        rib(r, "lm_brace%d" % s, "BK_Frame", s * 0.95 - 0.06, s * 0.95 + 0.06, -0.06, 0.06, 0.95, 5.0, lean=0.6)


@piece("defence", "Antenna", "comms antenna array", (300, 900))
def _(r):
    cbox(r, "an_base", "BK_Soil", -1.6, 1.6, -1.6, 1.6, 0, 0.95, ch=0.12)
    cbox(r, "an_cab", "BK_Frame", -0.85, 0.85, -0.85, 0.85, 0.95, 2.8, ch=0.09)
    cyl(r, "an_mast", "BK_Frame", 0, 0, 2.8, 14.0, 0.22, axis="z", seg=8)
    for i in range(3):
        z = 5.2 + i * 3.0
        cyl(r, "an_ring%d" % i, "BK_Frame", 0, 0, z, z + 0.20, 0.34, axis="z", seg=8)
        for k in range(3):
            a = 2 * math.pi * k / 3 + i * 0.5
            rbox(r, "an_el%d_%d" % (i, k), "BK_Frame", math.cos(a) * 0.95, math.sin(a) * 0.95, z + 0.10,
                 1.5, 0.12, 0.34, rz=math.degrees(a))
    cyl(r, "an_tip", "BK_Frame", 0, 0, 14.0, 16.4, 0.14, axis="z", seg=6, r2=0.05)
    box(r, "an_beacon", "BK_Glow", -0.20, 0.20, -0.20, 0.20, 16.1, 16.5)
    for s in (-1, 1):
        rib(r, "an_guy%d" % s, "BK_Frame", s * 1.2 - 0.05, s * 1.2 + 0.05, -0.05, 0.05, 0.95, 7.0, lean=0.7)
