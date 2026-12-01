"""GF Kit_BK v2 - circulation, rubble and misc families (26 pieces)."""
import bpy
import math

from gfkit_v2 import (W, T, H, PIECES, piece, box, rbox, cyl, _obj_va, cbox, recess, band, rib,
                      pad, housing, louvres, slit, jag, rubble, rebar, _rng)


def rails(r, p, x0, x1, y, z0, h=3.6, posts=4, m="BK_Frame"):
    for i in range(posts):
        x = x0 + (x1 - x0) * i / max(1, posts - 1)
        cbox(r, "%s_post%d" % (p, i), m, x - 0.10, x + 0.10, y - 0.13, y + 0.13, z0, z0 + h, ch=0.03)
    cbox(r, "%s_top" % p, m, x0, x1, y - 0.16, y + 0.16, z0 + h - 0.22, z0 + h, ch=0.04)
    cbox(r, "%s_mid" % p, m, x0, x1, y - 0.10, y + 0.10, z0 + h * 0.52, z0 + h * 0.52 + 0.14, ch=0.02)
    box(r, "%s_kick" % p, m, x0, x1, y - 0.05, y + 0.05, z0 + 0.08, z0 + 0.40)


def grated_deck(r, p, x0, x1, y0, y1, z, thick=0.30, ribs=9, m="BK_Navy"):
    cbox(r, "%s_deck" % p, m, x0, x1, y0, y1, z, z + thick, ch=0.06)
    for i in range(ribs):
        xx = x0 + (x1 - x0) * (i + 0.5) / ribs
        box(r, "%s_rib%d" % (p, i), "BK_Frame", xx - 0.06, xx + 0.06, y0 + 0.10, y1 - 0.10,
            z + thick, z + thick + 0.07)
    for tag, (bx0, bx1, by0, by1) in {"a": (x0, x1, y0, y0 + 0.16), "b": (x0, x1, y1 - 0.16, y1)}.items():
        box(r, "%s_edge%s" % (p, tag), "BK_Frame", bx0, bx1, by0, by1, z - 0.24, z + thick)


# ---------------------------------------------------------------- circulation
@piece("circulation", "Ramp", "14.28 x 14.28 ramp rising 5", (200, 700))
def _(r):
    L, Ht = 14.28, 5.0
    ang = math.degrees(math.atan2(Ht, L))
    rbox(r, "rp_deck", "BK_Panel", 0, 0, Ht / 2, L, math.hypot(L, Ht) + 0.3, 0.62, rx=ang)
    for s in (-1, 1):
        rbox(r, "rp_stringer%d" % s, "BK_Frame", s * (L / 2 - 0.35), 0, Ht / 2 - 0.30,
             0.70, math.hypot(L, Ht) + 0.4, 0.95, rx=ang)
        cbox(r, "rp_base%d" % s, "BK_Soil", s * (L / 2 - 0.35) - 0.42, s * (L / 2 - 0.35) + 0.42,
             -L / 2, -L / 2 + 1.4, 0, 0.85, ch=0.08)
        cbox(r, "rp_head%d" % s, "BK_Soil", s * (L / 2 - 0.35) - 0.42, s * (L / 2 - 0.35) + 0.42,
             L / 2 - 1.4, L / 2, Ht - 0.85, Ht, ch=0.08)
    for i in range(5):
        t = (i + 0.5) / 5
        yy = -L / 2 + L * t
        zz = Ht * t
        rbox(r, "rp_grip%d" % i, "BK_Frame", 0, yy, zz + 0.34, L - 1.4, 0.18, 0.10, rx=ang)
    slit(r, "rp_hz", "BK_Hazard", -L / 2 + 0.9, L / 2 - 0.9, -0.06, 0.30, 0.55, depth=0.05)


@piece("circulation", "Ramp_Rail", "ramp with side railings", (300, 800))
def _(r):
    PIECES["Ramp"][1](r)
    L, Ht = 14.28, 5.0
    for s in (-1, 1):
        for i in range(5):
            t = i / 4.0
            yy = -L / 2 + L * t
            zz = Ht * t + 0.55
            cbox(r, "rr_post%d_%d" % (s, i), "BK_Frame", s * (L / 2 - 0.30) - 0.09,
                 s * (L / 2 - 0.30) + 0.09, yy - 0.09, yy + 0.09, zz, zz + 3.2, ch=0.03)
        rbox(r, "rr_top%d" % s, "BK_Frame", s * (L / 2 - 0.30), 0, Ht / 2 + 3.55,
             0.18, math.hypot(L, Ht), 0.16, rx=math.degrees(math.atan2(Ht, L)))


@piece("circulation", "Catwalk", "grated walkway, deck at z=5", (250, 700))
def _(r):
    grated_deck(r, "cw", -W / 2, W / 2, -1.8, 1.8, 4.70, ribs=9)
    for s in (-1, 1):
        box(r, "cw_girder%d" % s, "BK_Frame", -W / 2, W / 2, s * 1.55 - 0.14, s * 1.55 + 0.14, 4.10, 4.72)
        rails(r, "cw_r%d" % s, -W / 2 + 0.10, W / 2 - 0.10, s * 1.72, 5.00, posts=4)
    slit(r, "cw_hz", "BK_Hazard", -W / 2 + 0.8, W / 2 - 0.8, -1.83, 4.25, 4.48, depth=0.05)


@piece("circulation", "Catwalk_Corner", "90 degree catwalk corner", (250, 700))
def _(r):
    grated_deck(r, "cwc", -1.8, 7.0, -1.8, 1.8, 4.70, ribs=5)
    grated_deck(r, "cwc2", -1.8, 1.8, 1.8, 7.0, 4.70, ribs=3)
    for tag, (x0, x1, y0, y1) in {"a": (-1.8, 7.0, 1.55, 1.83), "b": (1.55, 1.83, 1.8, 7.0)}.items():
        box(r, "cwc_g%s" % tag, "BK_Frame", x0, x1, y0, y1, 4.10, 4.72)
    rails(r, "cwc_r1", -1.72, 7.0, -1.72, 5.00, posts=4)
    rails(r, "cwc_r2", 1.72, 1.72, 1.8, 5.00, posts=1)
    cbox(r, "cwc_out", "BK_Frame", -1.90, 7.0, 6.86, 7.0, 5.0, 8.3, ch=0.04)


@piece("circulation", "Catwalk_Support", "pylon pair under a catwalk deck", (150, 500))
def _(r):
    for s in (-1, 1):
        cbox(r, "cs_leg%d" % s, "BK_Frame", s * 1.50 - 0.32, s * 1.50 + 0.32, -0.32, 0.32, 0, 4.2,
             ch=0.10, taper=0.06)
        cbox(r, "cs_foot%d" % s, "BK_Soil", s * 1.50 - 0.75, s * 1.50 + 0.75, -0.75, 0.75, 0, 0.45, ch=0.10)
        cbox(r, "cs_cap%d" % s, "BK_Frame", s * 1.50 - 0.45, s * 1.50 + 0.45, -0.45, 0.45, 3.85, 4.2, ch=0.06)
    rib(r, "cs_brace", "BK_Frame", -1.05, 1.05, -0.12, 0.12, 0.45, 3.85, lean=0.5)
    box(r, "cs_beam", "BK_Frame", -2.2, 2.2, -0.34, 0.34, 3.60, 3.88)
    box(r, "cs_glow", "BK_Glow", -0.30, 0.30, -0.36, -0.33, 3.62, 3.86)


@piece("circulation", "Ladder", "caged wall ladder, 10 tall", (120, 450))
def _(r):
    for s in (-1, 1):
        cbox(r, "ld_rail%d" % s, "BK_Frame", s * 0.42 - 0.07, s * 0.42 + 0.07, -0.07, 0.07, 0.4, H, ch=0.02)
    n = 11
    for i in range(n):
        z = 0.75 + i * (H - 1.1) / (n - 1)
        box(r, "ld_rung%d" % i, "BK_Frame", -0.42, 0.42, -0.05, 0.05, z - 0.04, z + 0.04)
    for i in range(4):
        z = 3.4 + i * 1.85
        cbox(r, "ld_hoop%d" % i, "BK_Frame", -0.78, 0.78, -0.72, 0.16, z, z + 0.13, ch=0.03)
        for s in (-1, 1):
            box(r, "ld_side%d_%d" % (i, s), "BK_Frame", s * 0.72 - 0.05, s * 0.72 + 0.05,
                -0.72, 0.12, z - 1.75, z)
    box(r, "ld_top", "BK_Frame", -0.62, 0.62, -0.60, 0.10, H - 0.32, H - 0.10)


@piece("circulation", "Stairs", "monumental stairs rising 5 over 11", (250, 700))
def _(r):
    RW, RD, Ht, n = 11.6, 11.2, 5.0, 8
    for i in range(n):
        y0 = -RD / 2 + RD * i / n
        z = Ht * (i + 1) / n
        cbox(r, "st_tread%d" % i, "BK_Soil", -RW / 2, RW / 2, y0, y0 + RD / n + 0.02, 0, z, ch=0.05)
    for s in (-1, 1):
        cbox(r, "st_string%d" % s, "BK_Frame", s * (RW / 2) - 0.30, s * (RW / 2) + 0.30,
             -RD / 2, RD / 2, 0, Ht + 0.55, ch=0.09, taper=0.05)
    for i in range(3):
        yy = -RD / 2 + RD * (i + 0.5) / 3
        for s in (-1, 1):
            slit(r, "st_hz%d_%d" % (i, s), "BK_Hazard", s * (RW / 2 - 1.1) - 0.45,
                 s * (RW / 2 - 1.1) + 0.45, s * 0.31, 0.30, 0.62, depth=0.04)


@piece("circulation", "Stairs_Long", "two flights rising 10", (350, 900))
def _(r):
    RW, RD, Ht, n = 14.28, 14.0, 10.0, 10
    for i in range(n):
        y0 = -RD / 2 + RD * i / n
        z = Ht * (i + 1) / n
        cbox(r, "sl_tread%d" % i, "BK_Soil", -RW / 2, RW / 2, y0, y0 + RD / n + 0.02, 0, z, ch=0.05)
    for s in (-1, 1):
        cbox(r, "sl_string%d" % s, "BK_Frame", s * (RW / 2) - 0.30, s * (RW / 2) + 0.30,
             -RD / 2, RD / 2, 0, Ht + 0.6, ch=0.09, taper=0.05)
        rails(r, "sl_rail%d" % s, -RD / 2 + 0.5, RD / 2 - 0.5, s * (RW / 2 - 0.02), Ht + 0.5, posts=4)


@piece("circulation", "Stairs_Landing", "landing platform 7.14 sq at z=5", (200, 600))
def _(r):
    grated_deck(r, "sld", -3.57, 3.57, -3.57, 3.57, 4.70, ribs=5)
    for s in (-1, 1):
        rails(r, "sld_r%d" % s, -3.47, 3.47, s * 3.47, 5.00, posts=3)
        box(r, "sld_g%d" % s, "BK_Frame", -3.57, 3.57, s * 3.35 - 0.12, s * 3.35 + 0.12, 4.20, 4.72)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(r, "sld_leg%d%d" % (sx, sy), "BK_Frame", sx * 3.0 - 0.28, sx * 3.0 + 0.28,
                sy * 3.0 - 0.28, sy * 3.0 + 0.28, 0, 4.70)
            cbox(r, "sld_foot%d%d" % (sx, sy), "BK_Soil", sx * 3.0 - 0.55, sx * 3.0 + 0.55,
                 sy * 3.0 - 0.55, sy * 3.0 + 0.55, 0, 0.40, ch=0.08)


@piece("circulation", "Platform_Small", "raised pad with rail", (150, 500))
def _(r):
    cbox(r, "ps_pad", "BK_Soil", -1.8, 1.8, -1.8, 1.8, 0, 2.5, ch=0.14, taper=0.06)
    cbox(r, "ps_top", "BK_Navy", -1.86, 1.86, -1.86, 1.86, 2.5, 2.82, ch=0.08)
    for s in (-1, 1):
        rails(r, "ps_r%d" % s, -1.7, 1.7, s * 1.72, 2.82, h=3.2, posts=2)
    slit(r, "ps_hz", "BK_Hazard", -1.5, 1.5, -1.87, 0.55, 0.95, depth=0.05)


# ---------------------------------------------------------------- rubble
@piece("rubble", "Rubble_Small", "small debris pile", (100, 500))
def _(r):
    rubble(r, "rs", 0, 0, n=9, spread=4.6, base=0, seed=211, big=1.0)
    for i in range(3):
        rr = _rng(213 + i)
        rbox(r, "rs_slab%d" % i, "BK_Panel", (rr() - 0.5) * 3.0, (rr() - 0.5) * 3.0, 0.28 + i * 0.1,
             1.4, 0.9, 0.22, rz=rr() * 90, rx=rr() * 22)
    rebar(r, "rs", 0, 0, 0.3, n=3, span=2.6, length=1.1, seed=217)


@piece("rubble", "Rubble_Large", "collapse pile with rebar", (200, 900))
def _(r):
    rubble(r, "rl", 0, 0, n=16, spread=10.0, base=0, seed=223, big=1.7)
    for i in range(5):
        rr = _rng(227 + i)
        rbox(r, "rl_slab%d" % i, "BK_Panel", (rr() - 0.5) * 7.0, (rr() - 0.5) * 6.0,
             0.4 + rr() * 1.0, 2.6, 1.7, 0.30, rz=rr() * 120, rx=rr() * 26)
    rebar(r, "rl", 0, 0, 0.5, n=7, span=7.0, length=2.2, seed=229)
    box(r, "rl_glow", "BK_Glow", -0.4, 0.4, -5.0, -4.8, 0.2, 0.5)


@piece("rubble", "Debris_Wall", "toppled wall slab on rubble", (200, 900))
def _(r):
    rbox(r, "dw_slab", "BK_Panel", 0, 0, 1.05, W - 1.2, 0.55, 4.4, rx=76, rz=6)
    for i in range(4):
        rr = _rng(233 + i)
        box(r, "dw_rib%d" % i, "BK_Frame", -W / 2 + 1.0 + i * 3.2, -W / 2 + 1.3 + i * 3.2,
            -0.9, 0.9, 0.05, 1.9)
    rubble(r, "dw", 0, 0, n=8, spread=9.0, base=0, seed=239, big=1.2)
    rebar(r, "dw", 1.5, 0, 0.4, n=5, span=5.0, length=1.8, seed=241)


@piece("rubble", "Debris_Pipes", "fallen pipes and tangled rebar", (150, 600))
def _(r):
    for i in range(5):
        rr = _rng(251 + i)
        c = (rr() - 0.5) * 6.0
        o = cyl(r, "dp_pipe%d" % i, "BK_Frame", 0, 0, -3.6 + rr(), 3.6 - rr(), 0.24,
                axis="x", seg=6)
        o.location = (0, c, 0.28 + rr() * 1.1)
        o.rotation_euler = (rr() * 0.22, rr() * 0.3, rr() * 0.5)
    rebar(r, "dp", 0, 0, 0.2, n=6, span=6.0, length=1.6, seed=257)
    rubble(r, "dp", 0, 0, n=6, spread=6.0, base=0, seed=263, big=0.9)


@piece("rubble", "Burnt_Crate", "charred crate with scattered boards", (100, 400))
def _(r):
    cbox(r, "bc_body", "BK_Soil", -1.6, 1.6, -1.6, 1.6, 0, 2.6, ch=0.10, taper=0.06)
    for i in range(3):
        rr = _rng(269 + i)
        rbox(r, "bc_board%d" % i, "BK_Soil", (rr() - 0.5) * 3.4, (rr() - 0.5) * 3.4, 0.10,
             2.2, 0.7, 0.14, rz=rr() * 80)
    jag(r, "bc_top", "BK_Soil", -1.6, 1.6, -1.6, 1.6, 2.2, 2.9, teeth=3, seed=271, drop=0.7)
    rubble(r, "bc", 0, 0, n=4, spread=4.0, base=0, seed=277, big=0.6)


# ---------------------------------------------------------------- misc
@piece("misc", "Floor_Panel", "14.28 sq floor plate", (200, 600))
def _(r):
    S2 = 14.28
    cbox(r, "fp_slab", "BK_Soil", -S2 / 2, S2 / 2, -S2 / 2, S2 / 2, 0, 1.10, ch=0.12)
    box(r, "fp_top", "BK_Navy", -S2 / 2 + 0.16, S2 / 2 - 0.16, -S2 / 2 + 0.16, S2 / 2 - 0.16, 1.10, 1.21)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            cx, cy = i * S2 / 3.6, j * S2 / 3.6
            box(r, "fp_seam%d%d" % (i, j), "BK_Frame", cx - 0.05, cx + 0.05, -S2 / 2 + 0.2, S2 / 2 - 0.2, 1.21, 1.24)
    for i in (-1, 1):
        slit(r, "fp_hz%d" % i, "BK_Hazard", -S2 / 2 + 1.4, S2 / 2 - 1.4, i * (S2 / 2 - 0.01), 0.30, 0.60, depth=0.05)


@piece("misc", "Floor_Grate", "floor panel as steel grating", (150, 500))
def _(r):
    S2 = 14.28
    box(r, "fg_frame", "BK_Frame", -S2 / 2, S2 / 2, -S2 / 2, -S2 / 2 + 0.4, 0, 1.0)
    box(r, "fg_frame2", "BK_Frame", -S2 / 2, S2 / 2, S2 / 2 - 0.4, S2 / 2, 0, 1.0)
    for s in (-1, 1):
        box(r, "fg_side%d" % s, "BK_Frame", s * S2 / 2 - 0.2, s * S2 / 2 + (0.2 if s > 0 else 0) - (0 if s > 0 else 0.4), -S2 / 2, S2 / 2, 0, 1.0)
    n = 7
    for i in range(n):
        x = -S2 / 2 + S2 * (i + 0.5) / n
        box(r, "fg_bar%d" % i, "BK_Frame", x - 0.11, x + 0.11, -S2 / 2 + 0.4, S2 / 2 - 0.4, 0.72, 1.0)
    for j in range(3):
        y = -S2 / 2 + S2 * (j + 1) / 4.0
        box(r, "fg_cross%d" % j, "BK_Frame", -S2 / 2 + 0.4, S2 / 2 - 0.4, y - 0.08, y + 0.08, 0.52, 0.74)


@piece("misc", "Floor_Panel_Damaged", "floor plate missing a section, exposed rebar", (250, 800))
def _(r):
    S2 = 14.28
    cbox(r, "fpd_slab", "BK_Soil", -S2 / 2, S2 / 2, -S2 / 2, S2 / 2, 0, 1.10, ch=0.12)
    for i in range(3):
        for j in range(3):
            if i == 2 and j == 1:
                continue
            x0 = -S2 / 2 + 0.3 + i * (S2 - 0.6) / 3
            y0 = -S2 / 2 + 0.3 + j * (S2 - 0.6) / 3
            box(r, "fpd_p%d_%d" % (i, j), "BK_Navy", x0, x0 + (S2 - 0.6) / 3 - 0.3, y0,
                y0 + (S2 - 0.6) / 3 - 0.3, 1.10, 1.21)
    rebar(r, "fpd", S2 / 2 - 3.2, 0, 0.5, n=5, span=3.2, length=0.9, seed=281)
    rubble(r, "fpd", S2 / 2 - 3.2, 0, n=4, spread=3.4, base=0.6, seed=283, big=0.7)


@piece("misc", "Stairs_Damaged", "stairs with missing upper steps", (250, 800))
def _(r):
    PIECES["Stairs"][1](r)
    for i in (6, 7):
        for o in list(r.children):
            if o.name.startswith("st_tread%d" % i):
                bpy.data.objects.remove(o, do_unlink=True)
    rubble(r, "sd", 0, 3.0, n=5, spread=5.0, base=0, seed=287, big=0.9)
    rebar(r, "sd", 0, 3.4, 3.2, n=4, span=4.0, length=1.6, seed=293)



@piece("misc", "Railing_Broken", "railing with two posts snapped", (100, 350))
def _(r):
    for i in (0, 3):
        x = -W / 2 + 0.35 + i * (W - 0.7) / 3
        cbox(r, "rb_post%d" % i, "BK_Frame", x - 0.10, x + 0.10, -0.14, 0.14, 0, 4.05, ch=0.03)
    for i in (1, 2):
        x = -W / 2 + 0.35 + i * (W - 0.7) / 3
        cbox(r, "rb_stub%d" % i, "BK_Frame", x - 0.10, x + 0.10, -0.14, 0.14, 0, 2.1 + 0.3 * i, ch=0.03)
    box(r, "rb_top_a", "BK_Frame", -W / 2, -2.0, -0.17, 0.17, 3.85, 4.10)
    rbox(r, "rb_top_b", "BK_Frame", 2.4, 0.20, 3.20, 5.2, 0.30, 0.24, rz=-9, rx=8)
    box(r, "rb_kick", "BK_Frame", -W / 2, 2.0, -0.05, 0.05, 0.10, 0.42)
    rubble(r, "rb", 2.6, 0, n=3, spread=3.0, base=0, seed=307, big=0.5)


@piece("misc", "Light_Mast_Short", "short floodlight mast", (150, 500))
def _(r):
    cbox(r, "lms_base", "BK_Soil", -1.2, 1.2, -1.2, 1.2, 0, 0.85, ch=0.12)
    cbox(r, "lms_pole", "BK_Frame", -0.24, 0.24, -0.24, 0.24, 0.85, 9.1, ch=0.06, taper=0.03)
    for i in range(3):
        z = 2.2 + i * 2.6
        band(r, "lms_collar%d" % i, "BK_Panel", -0.32, 0.32, -0.32, 0.32, z, z + 0.22, ch=0.04)
    cbox(r, "lms_head", "BK_Frame", -1.7, 1.7, -0.55, 0.55, 9.1, 9.75, ch=0.08, taper=0.10)
    for x in (-1.1, 0, 1.1):
        box(r, "lms_lamp%d" % int(x * 10), "BK_Glow", x - 0.34, x + 0.34, -0.60, -0.54, 9.20, 9.56)
    rib(r, "lms_brace", "BK_Frame", -0.9, 0.9, -0.10, 0.10, 0.85, 4.2, lean=0.5)


@piece("misc", "Antenna_Short", "short comms whip on a pad", (120, 450))
def _(r):
    cbox(r, "ans_base", "BK_Soil", -1.2, 1.2, -1.2, 1.2, 0, 0.85, ch=0.12)
    cbox(r, "ans_box", "BK_Frame", -0.62, 0.62, -0.62, 0.62, 0.85, 2.1, ch=0.08)
    cyl(r, "ans_mast", "BK_Frame", 0, 0, 2.1, 9.0, 0.16, axis="z", seg=6)
    for z in (4.6, 6.8):
        box(r, "ans_dip%d" % int(z), "BK_Frame", -1.75, 1.75, -0.07, 0.07, z, z + 0.16)
    box(r, "ans_beacon", "BK_Glow", -0.16, 0.16, -0.16, 0.16, 9.0, 9.4)
    for s in (-1, 1):
        rib(r, "ans_guy%d" % s, "BK_Frame", s * 0.9 - 0.05, s * 0.9 + 0.05, -0.05, 0.05, 0.9, 5.4, lean=0.6)


@piece("misc", "Roof_Gable_Damaged", "gable roof with collapsed corner", (300, 900))
def _(r):
    span, run = 47.44, 34.5
    for i in range(6):
        x0 = -span / 2 + i * span / 6
        if i >= 4:
            jag(r, "rgd_truss%d" % i, "BK_Frame", x0, x0 + span / 6 - 0.3, -run / 2, run / 2,
                4.2, 6.1, teeth=2, seed=311 + i, drop=0.9)
            continue
        cbox(r, "rgd_truss%d" % i, "BK_Frame", x0, x0 + span / 6 - 0.3, -run / 2, run / 2,
             4.2, 6.1, ch=0.08, taper=0.14)
    for s in (-1, 1):
        rbox(r, "rgd_deck%d" % s, "BK_Panel", 0, s * run / 4, 5.1, span, run / 2.1, 0.4, rx=s * 26)
    rebar(r, "rgd", span / 2 - 5.0, 0, 4.0, n=5, span=4.0, length=1.8, seed=317)
    rubble(r, "rgd", span / 2 - 6.0, 0, n=5, spread=6.0, base=0, seed=319, big=1.1)


@piece("misc", "Roof_Gable", "33 x 34 gable roof assembly", (400, 1000))
def _(r):
    span, run = 47.44, 34.5
    for i in range(6):
        x0 = -span / 2 + i * span / 6
        cbox(r, "rgf_truss%d" % i, "BK_Frame", x0, x0 + span / 6 - 0.3, -run / 2, run / 2,
             4.2, 6.1, ch=0.08, taper=0.14)
    for s in (-1, 1):
        rbox(r, "rgf_deck%d" % s, "BK_Panel", 0, s * run / 4, 5.1, span, run / 2.1, 0.4, rx=s * 26)
        box(r, "rgf_eave%d" % s, "BK_Frame", -span / 2, span / 2, s * run / 2 - 0.2, s * run / 2 + 0.2, 4.05, 4.45)


@piece("misc", "Roof_Slab", "33.56 sq roof slab assembly", (400, 1000))
def _(r):
    sz = 33.56
    cbox(r, "rsl_frame", "BK_Frame", -sz / 2, sz / 2, -sz / 2, sz / 2, 0, 0.42, ch=0.10)
    for i in range(3):
        for j in range(3):
            x0 = -sz / 2 + 0.4 + i * (sz - 0.8) / 3
            y0 = -sz / 2 + 0.4 + j * (sz - 0.8) / 3
            cbox(r, "rsl_p%d_%d" % (i, j), "BK_Panel", x0, x0 + (sz - 0.8) / 3 - 0.22, y0,
                 y0 + (sz - 0.8) / 3 - 0.22, 0.42, 1.42, ch=0.07, taper=0.05)
            recess(r, "rsl_r%d_%d" % (i, j), "BK_Panel",
                   x0 + ((sz - 0.8) / 3 - 0.22) / 2, y0 + ((sz - 0.8) / 3 - 0.22) / 2,
                   1.0, 1.0, 1.44, 1.30, depth=0.06, rim=0.10, side=-1)
            for k in range(2):
                box(r, "rsl_s%d_%d_%d" % (i, j, k), "BK_Frame", x0, x0 + (sz - 0.8) / 3 - 0.22,
                    y0 + ((sz - 0.8) / 3) * (k + 1) / 2 - 0.05 - 0.2,
                    y0 + ((sz - 0.8) / 3) * (k + 1) / 2 + 0.05 - 0.2, 1.42, 1.48)


@piece("misc", "Turret_Mount", "empty hardpoint ring", (200, 600))
def _(r):
    cyl(r, "tm_ring", "BK_Frame", 0, 0, 0, 1.0, 2.6, axis="z", seg=14)
    cyl(r, "tm_top", "BK_Navy", 0, 0, 1.0, 1.24, 2.15, axis="z", seg=14)
    cyl(r, "tm_inner", "BK_Soil", 0, 0, 1.24, 1.30, 1.55, axis="z", seg=12)
    for i in range(6):
        a = 2 * math.pi * i / 6
        box(r, "tm_lug%d" % i, "BK_Frame", math.cos(a) * 2.25 - 0.22, math.cos(a) * 2.25 + 0.22,
            math.sin(a) * 2.25 - 0.22, math.sin(a) * 2.25 + 0.22, 1.0, 1.55)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        box(r, "tm_bolt%d" % i, "BK_Frame", math.cos(a) * 2.75 - 0.14, math.cos(a) * 2.75 + 0.14,
            math.sin(a) * 2.75 - 0.14, math.sin(a) * 2.75 + 0.14, 0.10, 0.55)
    box(r, "tm_glow", "BK_Glow", -0.42, 0.42, -2.62, -2.54, 0.35, 0.75)
