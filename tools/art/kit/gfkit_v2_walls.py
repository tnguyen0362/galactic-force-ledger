"""GF Kit_BK v2 - walls + damage families. Import after gfkit_v2 core."""
import bpy
import math
from mathutils import Vector

from gfkit_v2 import (W, T, H, PIECES, BUDGET, piece, box, rbox, cyl, _obj_va, cbox, recess,
                      band, rib, pad, housing, louvres, slit, jag, rubble, rebar)


# ---------------------------------------------------------------- wall chassis

def infill(r, p, cx, w, z0, z1, depth=0.11):
    """Panel plate filling a bay around an opening, so the frame core never shows."""
    if z1 - z0 < 0.12:
        return
    recess(r, p, "BK_Panel", cx, (z0 + z1) / 2, w, z1 - z0, -T / 2 - 0.06, -T / 2 + 0.15,
           depth=depth, rim=0.14, side=-1)

def bay_centers(w, bays, post_w=1.15, posts=True):
    inner = w - (2 * post_w + 0.5 if posts else 0.5)
    seg = inner / bays
    return [-inner / 2 + seg * (i + 0.5) for i in range(bays)], seg


def wall_chassis(r, p, w=W, h=H, t=T, bays=3, bay_z0=1.42, bay_z1=None, omit=(),
                 recess_depth=0.11, post_w=1.15, cap_h=0.72, hazard=True, glow=True,
                 back_detail=True, footing=True, cap=True, posts=True, collars=True, hole=None):
    """Quality baseline shared by every wall piece."""
    t2 = t / 2
    if bay_z1 is None:
        bay_z1 = h - cap_h - 0.34
    if footing:
        cbox(r, p + "_skirt", "BK_Soil", -w / 2, w / 2, -t2 - 0.10, t2 + 0.10,
             0, 1.30, ch=0.16, taper=0.10)
        for s in (-1, 1):
            box(r, p + "_foot%d" % s, "BK_Soil", s * (w / 2 - 0.86) - 0.73, s * (w / 2 - 0.86) + 0.73,
                -(t + 0.50) / 2, (t + 0.50) / 2, 0, 1.58)
    zc = 1.30 if footing else 0.0
    cx0, cx1 = -w / 2 + 0.22, w / 2 - 0.22
    if hole:
        hx0, hx1, hz0, hz1 = hole[0] - hole[1] / 2, hole[0] + hole[1] / 2, hole[2], hole[3]
        box(r, p + "_corel", "BK_Frame", cx0, hx0, -t2 + 0.15, t2 - 0.15, zc, h - cap_h)
        box(r, p + "_corer", "BK_Frame", hx1, cx1, -t2 + 0.15, t2 - 0.15, zc, h - cap_h)
        if hz0 - zc > 0.05:
            box(r, p + "_coreb", "BK_Frame", hx0, hx1, -t2 + 0.15, t2 - 0.15, zc, hz0)
        if h - cap_h - hz1 > 0.05:
            box(r, p + "_corea", "BK_Frame", hx0, hx1, -t2 + 0.15, t2 - 0.15, hz1, h - cap_h)
    else:
        box(r, p + "_core", "BK_Frame", cx0, cx1, -t2 + 0.15, t2 - 0.15, zc, h - cap_h)
    if posts:
        for s, tag in ((-1, "l"), (1, "r")):
            xo, xi = s * w / 2, s * (w / 2 - post_w)
            cbox(r, p + "_post" + tag, "BK_Frame", min(xo, xi), max(xo, xi),
                 -t2 - 0.06, t2 + 0.06, zc, h - 0.08, ch=0.13, taper=0.05)
            if collars:
                box(r, p + "_collar" + tag, "BK_Panel", min(xo, xi - s * 0.10), max(xo, xi - s * 0.10),
                    -t2 - 0.11, t2 + 0.11, h - cap_h - 0.60, h - cap_h - 0.28)
    centers, seg = bay_centers(w, bays, post_w, posts)
    bh = bay_z1 - bay_z0
    for i, cx in enumerate(centers):
        if i in omit or bh <= 0.4:
            continue
        recess(r, p + "_bay%d" % i, "BK_Panel", cx, (bay_z0 + bay_z1) / 2, seg - 0.16, bh,
               -t2 - 0.06, -t2 + 0.15, depth=recess_depth, rim=0.17, side=-1)
        # double coffer: outer reveal -> floor -> inner reveal -> inner floor.
        # two sloped reveals catch light at different angles; reads as armour, not a plate.
        yfl = -t2 - 0.06 + recess_depth
        fw = (seg - 0.16) - 0.58
        fh = bh - 0.58
        if fw > 0.8 and fh > 0.8:
            recess(r, p + "_byr%d" % i, "BK_Panel", cx, (bay_z0 + bay_z1) / 2, fw, fh,
                   yfl, yfl - 0.02, depth=0.09, rim=0.15, side=-1)
    if back_detail and bh > 1.0:
        bx0, bx1 = centers[0] - seg / 2 + 0.10, centers[-1] + seg / 2 - 0.10
        recess(r, p + "_inner", "BK_Panel", (bx0 + bx1) / 2, (bay_z0 + bay_z1) / 2, bx1 - bx0, bh,
               t2 + 0.06, t2 - 0.15, depth=recess_depth * 0.8, rim=0.20, side=1)
    # girt rail: structural horizontal that breaks the bay into readable storeys
    gz = (bay_z0 + bay_z1) / 2
    box(r, p + "_girt", "BK_Frame", -w / 2 + post_w, w / 2 - post_w,
        -t2 - 0.20, -t2 - 0.02, gz - 0.13, gz + 0.13)
    for i in range(bays - 1):
        sx = (centers[i] + centers[i + 1]) / 2
        box(r, p + "_seam%d" % i, "BK_Frame", sx - 0.09, sx + 0.09, -t2 - 0.07, t2 + 0.07,
            zc + 0.08, bay_z1 + 0.08)
    box(r, p + "_band", "BK_Frame", -w / 2, w / 2, -t2 - 0.09, t2 + 0.09, h - cap_h - 0.28, h - cap_h)
    if cap:
        cbox(r, p + "_cap", "BK_Frame", -w / 2, w / 2, -t2 - 0.14, t2 + 0.14,
             h - cap_h, h, ch=0.12, taper=0.15)
        box(r, p + "_drip", "BK_Navy", -w / 2, w / 2, -t2 - 0.155, t2 + 0.155,
            h - cap_h - 0.10, h - cap_h - 0.02)
        box(r, p + "_coping", "BK_Frame", -w / 2 + 0.30, w / 2 - 0.30, -t2 - 0.06, t2 + 0.06,
            h - 0.13, h)
    if hazard:
        span = w - 2.60
        for s in (-1, 1):
            for k in range(3):
                cx0 = -span / 2 + k * span / 3 + 0.10
                slit(r, p + "_hz%d_%d" % (s, k), "BK_Hazard", cx0, cx0 + span / 3 - 0.20,
                     s * (t2 + 0.10), 0.50, 0.84, depth=0.05)
    if glow:
        for s in (-1, 1):
            for k in (-1, 1):
                cx0 = k * (w / 4) - 0.55
                slit(r, p + "_gl%d_%d" % (s, k), "BK_Glow", cx0, cx0 + 1.10, s * (t2 + 0.09),
                     h - cap_h - 0.23, h - cap_h - 0.15, depth=0.04)
    return zc, centers, seg


def door_opening(r, p, cx, w, z0, z1, t=T, frame_w=0.32, leaf_m="BK_Navy"):
    t2 = t / 2
    for s in (-1, 1):
        xa = cx + s * w / 2
        cbox(r, "%s_jamb%d" % (p, s), "BK_Frame", min(xa, xa + s * frame_w), max(xa, xa + s * frame_w),
             -t2 - 0.10, t2 + 0.10, z0, z1 + frame_w, ch=0.06)
    cbox(r, p + "_head", "BK_Frame", cx - w / 2 - frame_w, cx + w / 2 + frame_w,
         -t2 - 0.10, t2 + 0.10, z1, z1 + frame_w, ch=0.06)
    cbox(r, p + "_thresh", "BK_Soil", cx - w / 2 - frame_w, cx + w / 2 + frame_w,
         -t2 - 0.12, t2 + 0.12, z0 - 0.18, z0, ch=0.04)
    ly = -t2 - 0.04
    box(r, p + "_leaf", leaf_m, cx - w / 2 + 0.06, cx + w / 2 - 0.06, ly - 0.14, ly, z0 + 0.06, z1 - 0.06)
    for i in range(3):
        zz = z0 + (z1 - z0) * (i + 1) / 4.0
        box(r, p + "_stif%d" % i, "BK_Frame", cx - w / 2 + 0.14, cx + w / 2 - 0.14,
            ly - 0.20, ly - 0.13, zz - 0.06, zz + 0.06)
    box(r, p + "_handle", "BK_Frame", cx + w / 2 - 0.62, cx + w / 2 - 0.40, ly - 0.30, ly - 0.20,
        z0 + (z1 - z0) * 0.42, z0 + (z1 - z0) * 0.58)


# ---------------------------------------------------------------- WALLS
@piece("walls", "Wall_Solid", "standard armour wall", (200, 450))
def _(r):
    wall_chassis(r, "ws", bays=3)


@piece("walls", "Wall_Window", "armour wall with recessed observation window", (300, 620))
def _(r):
    zc, centers, seg = wall_chassis(r, "ww", bays=3, omit=(1,), hole=(0.0, 3.6, 4.90, 7.50))
    housing(r, "ww_win", "BK_Frame", "BK_Glass", centers[1], 6.2, seg - 0.30, 2.5, -T / 2 - 0.06, depth=0.40)
    infill(r, "ww_low", centers[1], seg - 0.16, 1.42, 4.95)
    infill(r, "ww_high", centers[1], seg - 0.16, 7.45, 8.94)
    cbox(r, "ww_brow", "BK_Frame", centers[1] - seg / 2 + 0.02, centers[1] + seg / 2 - 0.02,
         -T / 2 - 0.28, -T / 2 - 0.05, 7.62, 7.92, ch=0.05)


@piece("walls", "Wall_Window_Wide", "wide horizontal window band", (400, 900))
def _(r):
    zc, centers, seg = wall_chassis(r, "wwg", bays=3, omit=(0, 1, 2), bay_z1=8.0, hole=(0.0, W - 2.8, 4.90, 7.55))
    housing(r, "wwg_win", "BK_Frame", "BK_Glass", 0.0, 6.4, W - 2.9, 2.9, -T / 2 - 0.06, depth=0.42)
    for i, hx in enumerate([-4.2, 0.0, 4.2]):
        cbox(r, "wwg_mull%d" % i, "BK_Frame", hx - 0.11, hx + 0.11, -T / 2 - 0.30, -T / 2 - 0.08,
             4.95, 7.85, ch=0.04)
    cbox(r, "wwg_brow", "BK_Frame", -W / 2 + 1.3, W / 2 - 1.3, -T / 2 - 0.30, -T / 2 - 0.05, 7.86, 8.16, ch=0.05)
    infill(r, "wwg_low", 0.0, W - 2.6, 1.42, 4.95)


@piece("walls", "Wall_Window_Slit", "firing slit, deep reveal", (250, 550))
def _(r):
    zc, centers, seg = wall_chassis(r, "wsl", bays=3, omit=(1,), hole=(0.0, 3.9, 5.45, 6.60))
    hw = 3.6
    xa, xb, za, zb = -hw / 2, hw / 2, 5.55, 6.45
    yf = -T / 2 - 0.06
    V = [(xa, yf, za), (xb, yf, za), (xb, yf, zb), (xa, yf, zb),
         (xa + 0.1, yf + 0.52, za + 0.1), (xb - 0.1, yf + 0.52, za + 0.1),
         (xb - 0.1, yf + 0.52, zb - 0.1), (xa + 0.1, yf + 0.52, zb - 0.1)]
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    _obj_va(r, "wsl_reveal", "BK_Frame", V, F)
    for tag, (bx0, bx1, bz0, bz1) in {
        "sill": (xa - 0.18, xb + 0.18, za - 0.24, za + 0.02),
        "head": (xa - 0.18, xb + 0.18, zb - 0.02, zb + 0.26),
    }.items():
        cbox(r, "wsl_" + tag, "BK_Frame", bx0, bx1, yf - 0.13, yf, bz0, bz1, ch=0.05)
    infill(r, "wsl_low", centers[1], seg - 0.16, 1.42, 5.53)
    infill(r, "wsl_high", centers[1], seg - 0.16, 6.47, 8.94)


@piece("walls", "Wall_Vent", "louvre bank wall", (300, 700))
def _(r):
    zc, centers, seg = wall_chassis(r, "wv", bays=3, omit=(1,))
    louvres(r, "wv_louvre", "BK_Frame", centers[1], 6.0, seg - 0.34, 2.9, -T / 2 - 0.06, n=6, depth=0.34)


@piece("walls", "Wall_Vent_Big", "full-width louvre bank", (400, 900))
def _(r):
    zc, centers, seg = wall_chassis(r, "wvb", bays=3, omit=(0, 1, 2), bay_z1=8.2)
    louvres(r, "wvb_louvre", "BK_Frame", 0.0, 5.6, W - 3.4, 4.4, -T / 2 - 0.06, n=9, depth=0.36)
    for i, hx in enumerate([-4.4, 4.4]):
        rib(r, "wvb_rib%d" % i, "BK_Frame", hx - 0.34, hx + 0.34, -T / 2 - 0.06, -T / 2 + 0.10, 1.3, 8.6, lean=0.25)


@piece("walls", "Wall_Door_Small", "armoured man-door with light", (350, 750))
def _(r):
    zc, centers, seg = wall_chassis(r, "wds", bays=3, omit=(1,), hole=(0.0, 4.0, 1.25, 6.45))
    door_opening(r, "wds_door", centers[1], 3.5, 1.30, 6.4)
    box(r, "wds_light", "BK_Glow", centers[1] - 0.9, centers[1] + 0.9, -T / 2 - 0.20, -T / 2 - 0.13, 7.04, 7.20)
    infill(r, "wds_left", centers[1] - seg / 2 + 0.45, seg / 2 - 0.65, 1.42, 8.94)
    infill(r, "wds_right", centers[1] + seg / 2 - 0.45, seg / 2 - 0.65, 1.42, 8.94)
    infill(r, "wds_top", centers[1], seg - 0.16, 6.75, 8.94)


@piece("walls", "Door_Frame", "freestanding portal frame", (300, 700))
def _(r):
    cbox(r, "df_postl", "BK_Frame", -W / 2, -W / 2 + 1.9, -0.78, 0.78, 0, H - 0.9, ch=0.15, taper=0.06)
    cbox(r, "df_postr", "BK_Frame", W / 2 - 1.9, W / 2, -0.78, 0.78, 0, H - 0.9, ch=0.15, taper=0.06)
    cbox(r, "df_lintel", "BK_Frame", -W / 2, W / 2, -0.80, 0.80, H - 0.9, H, ch=0.12, taper=0.10)
    for s in (-1, 1):
        pad(r, "df_pad%d" % s, "BK_Soil", s * (W / 2 - 0.95), 0, 2.2, 1.9, 0, 0.55, ch=0.10)
        cbox(r, "df_haunch%d" % s, "BK_Frame", min(s * (W / 2 - 1.9), s * (W / 2 - 0.55)),
             max(s * (W / 2 - 1.9), s * (W / 2 - 0.55)), -0.62, 0.62, H - 2.05, H - 0.9, ch=0.06)
        for i in range(3):
            zz = 1.6 + i * 2.6
            cbox(r, "df_flange%d_%d" % (s, i), "BK_Panel", min(s * (W / 2 - 1.94), s * (W / 2 - 1.72)),
                 max(s * (W / 2 - 1.94), s * (W / 2 - 1.72)), -0.66, 0.66, zz, zz + 1.5, ch=0.04)
    slit(r, "df_hz", "BK_Hazard", -1.5, 1.5, -0.81, H - 0.78, H - 0.60, depth=0.05)
    box(r, "df_glow", "BK_Glow", -1.2, 1.2, -0.84, -0.79, H - 0.70, H - 0.58)


@piece("walls", "Blast_Door", "heavy sliding blast door", (450, 900))
def _(r):
    cbox(r, "bd_frame_l", "BK_Frame", -W / 2 - 0.10, -W / 2 + 2.0, -0.95, 0.95, 0, H, ch=0.14)
    cbox(r, "bd_frame_r", "BK_Frame", W / 2 - 2.0, W / 2 + 0.10, -0.95, 0.95, 0, H, ch=0.14)
    cbox(r, "bd_lintel", "BK_Frame", -W / 2, W / 2, -0.98, 0.98, H - 2.0, H, ch=0.12, taper=0.12)
    cbox(r, "bd_sill", "BK_Soil", -W / 2 + 1.9, W / 2 - 1.9, -0.90, 0.90, 0, 0.34, ch=0.06)
    for s, tag in ((-1, "l"), (1, "r")):
        for i in range(2):
            x0 = s * 1.0 + (0 if i == 0 else s * 2.6)
            x1 = x0 + s * 2.4
            cbox(r, "bd_leaf_%s%d" % (tag, i), "BK_Navy", min(x0, x1), max(x0, x1), -0.42, 0.42,
                 0.34, H - 2.05, ch=0.08)
            for k in range(3):
                zz = 0.9 + k * 2.3
                cbox(r, "bd_stif_%s%d_%d" % (tag, i, k), "BK_Frame",
                     min(x0, x1) + 0.08, max(x0, x1) - 0.08, -0.52, -0.40, zz, zz + 0.34, ch=0.03)
    for s in (-1, 1):
        cyl(r, "bd_ram%d" % s, "BK_Frame", s * 4.1, -0.62, H - 2.2, H - 0.5, 0.20, axis="z", seg=8)
    slit(r, "bd_hz", "BK_Hazard", -W / 2 + 2.1, W / 2 - 2.1, -0.99, H - 1.32, H - 1.10, depth=0.05)
    box(r, "bd_glow", "BK_Glow", -2.6, 2.6, -1.02, -0.97, H - 1.05, H - 0.95)


@piece("walls", "Corner_Column", "structural corner column", (200, 500))
def _(r):
    cbox(r, "cc_shaft", "BK_Frame", -1.55, 1.55, -2.0, 2.0, 0, H - 0.55, ch=0.18, taper=0.06)
    cbox(r, "cc_base", "BK_Soil", -2.05, 2.05, -2.45, 2.45, 0, 1.15, ch=0.14, taper=0.14)
    cbox(r, "cc_cap", "BK_Frame", -1.85, 1.85, -2.25, 2.25, H - 0.55, H, ch=0.12, taper=0.22)
    band(r, "cc_band", "BK_Panel", -1.62, 1.62, -2.06, 2.06, H - 1.9, H - 1.35, ch=0.05)
    for s in (-1, 1):
        recess(r, "cc_face%d" % s, "BK_Panel", 0, 5.0, 2.1, 6.4, s * 2.02, s * 1.7, depth=0.12, rim=0.16, side=s)
        slit(r, "cc_hz%d" % s, "BK_Hazard", -1.25, 1.25, s * 2.06, 0.55, 0.92, depth=0.05)
    box(r, "cc_glow", "BK_Glow", -0.45, 0.45, -2.08, -2.02, 2.2, 8.4)


@piece("walls", "Railing", "steel safety railing", (100, 300))
def _(r):
    for i in range(4):
        x = -W / 2 + 0.35 + i * (W - 0.7) / 3
        cbox(r, "rl_post%d" % i, "BK_Frame", x - 0.10, x + 0.10, -0.14, 0.14, 0, 4.05, ch=0.03)
    cbox(r, "rl_top", "BK_Frame", -W / 2, W / 2, -0.17, 0.17, 3.85, 4.10, ch=0.04)
    cbox(r, "rl_mid", "BK_Frame", -W / 2, W / 2, -0.11, 0.11, 2.20, 2.36, ch=0.02)
    box(r, "rl_kick", "BK_Frame", -W / 2, W / 2, -0.05, 0.05, 0.10, 0.42)
    for i in range(3):
        x = -W / 2 + 0.35 + (i + 0.5) * (W - 0.7) / 3
        box(r, "rl_glow%d" % i, "BK_Glow", x - 0.14, x + 0.14, -0.19, -0.16, 3.55, 3.72)
