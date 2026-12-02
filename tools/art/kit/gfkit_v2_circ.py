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
    rubble(r, "rs", 0, 0, n=7, spread=4.2, base=0, seed=211, big=0.9)
    for i in range(4):
        rr = _rng(213 + i)
        # dark structural chunks mix with pale concrete so the pile reads as debris, not gravel
        cbox(r, "rs_slab%d" % i, "BK_Frame" if i % 2 else "BK_Panel",
             (rr() - 0.5) * 3.2 - 0.7, (rr() - 0.5) * 3.2 + 0.7,
             (rr() - 0.5) * 3.0 - 0.5, (rr() - 0.5) * 3.0 + 0.5,
             0.10 + i * 0.12, 0.42 + i * 0.14, ch=0.05)
    rebar(r, "rs", 0, 0, 0.30, n=3, span=2.6, length=1.2, seed=217)


@piece("rubble", "Rubble_Large", "collapse pile with rebar", (200, 900))
def _(r):
    rubble(r, "rl", 0, 0, n=13, spread=9.0, base=0, seed=223, big=1.5)
    for i in range(6):
        rr = _rng(227 + i)
        cbox(r, "rl_slab%d" % i, "BK_Frame" if i % 2 else "BK_Panel",
             (rr() - 0.5) * 7.0 - 1.2, (rr() - 0.5) * 7.0 + 1.2,
             (rr() - 0.5) * 6.0 - 0.9, (rr() - 0.5) * 6.0 + 0.9,
             0.30 + rr() * 0.9, 0.95 + rr() * 1.3, ch=0.06)
    rebar(r, "rl", 0, 0, 0.5, n=7, span=7.0, length=2.0, seed=229)
    box(r, "rl_glow", "BK_Glow", -0.4, 0.4, -5.0, -4.8, 0.2, 0.5)


@piece("rubble", "Debris_Wall", "toppled wall section on rubble", (250, 900))
def _(r):
    # a wall section lying on its face: thick slab, ribs on the upper face, broken end
    cbox(r, "dw_slab", "BK_Panel", -5.6, 5.0, -0.55, 0.55, 0.65, 4.55, ch=0.10)
    rbox(r, "dw_slab2", "BK_Frame", 0, 0, 0, 0, 0, 0) if False else None
    for i in range(4):
        box(r, "dw_rib%d" % i, "BK_Frame", -5.2 + i * 2.6, -4.85 + i * 2.6, -0.60, 0.60, 0.30, 0.68)
    for i in range(3):
        rr = _rng(233 + i)
        cbox(r, "dw_chunk%d" % i, "BK_Frame", (rr() - 0.5) * 7.0 - 0.9, (rr() - 0.5) * 7.0 + 0.9,
             (rr() - 0.5) * 3.2 - 0.6, (rr() - 0.5) * 3.2 + 0.6, 0.05, 0.60, ch=0.05)
    jag(r, "dw_end", "BK_Panel", 4.7, 5.4, -0.55, 0.55, 0.65, 4.55, teeth=3, seed=243, drop=1.6)
    rubble(r, "dw", 0, 0, n=9, spread=9.0, base=0, seed=239, big=1.1)
    rebar(r, "dw", 3.2, 0, 0.6, n=5, span=4.0, length=1.6, seed=241)

