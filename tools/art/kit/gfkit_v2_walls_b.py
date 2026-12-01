"""GF Kit_BK v2 - remaining wall pieces + the damage family."""
import bpy
import math

from gfkit_v2 import (W, T, H, PIECES, piece, box, rbox, cyl, _obj_va, cbox, recess, band, rib,
                      pad, housing, louvres, slit, jag, rubble, rebar, prism_z, lpts)
from gfkit_v2_walls import wall_chassis, door_opening, bay_centers


# ---------------------------------------------------------------- remaining walls
@piece("walls", "Wall_Half", "half-width armour wall", (150, 400))
def _(r):
    wall_chassis(r, "wh", w=7.14, bays=1, post_w=0.90)


@piece("walls", "Wall_Low", "half-height armour wall", (180, 430))
def _(r):
    wall_chassis(r, "wl", h=5.0, bays=3, bay_z1=3.55, cap_h=0.60)


@piece("walls", "Wall_End_Cap", "wall termination with reinforced pylon", (300, 650))
def _(r):
    wall_chassis(r, "wec", w=7.14, bays=1, post_w=0.90)
    cbox(r, "wec_pylon", "BK_Frame", 7.14 / 2 - 0.05, 7.14 / 2 + 1.85, -1.05, 1.05, 0, H + 0.35,
         ch=0.20, taper=0.18)
    cbox(r, "wec_pylcap", "BK_Frame", 7.14 / 2 - 0.20, 7.14 / 2 + 2.00, -1.15, 1.15, H + 0.35, H + 0.95,
         ch=0.12, taper=0.30)
    band(r, "wec_pylband", "BK_Panel", 7.14 / 2 + 0.02, 7.14 / 2 + 1.78, -1.10, 1.10, 7.4, 8.05, ch=0.05)
    slit(r, "wec_pylhz", "BK_Hazard", 7.14 / 2 + 0.18, 7.14 / 2 + 1.62, -1.09, 0.55, 0.92, depth=0.05)
    box(r, "wec_pylglow", "BK_Glow", 7.14 / 2 + 0.10, 7.14 / 2 + 0.16, -0.55, 0.55, 2.6, 7.0)


@piece("walls", "Wall_Corner_Outer", "outer L corner: continuous body with pier", (350, 800))
def _(r):
    arm = 7.14
    prism_z(r, "wco_body", "BK_Frame", lpts(arm, T), 1.15, H - 0.80)
    prism_z(r, "wco_cap", "BK_Frame", lpts(arm, T + 0.24), H - 0.80, H - 0.06)
    prism_z(r, "wco_skirt", "BK_Soil", lpts(arm + 0.10, T + 0.34), 0, 1.15)
    # corner pier rising above the arms
    cbox(r, "wco_pier", "BK_Frame", -1.30, 1.30, -1.30, 1.30, 1.15, H + 0.20, ch=0.18, taper=0.05)
    cbox(r, "wco_piercap", "BK_Frame", -1.46, 1.46, -1.46, 1.46, H + 0.20, H + 0.78, ch=0.12, taper=0.26)
    cbox(r, "wco_pierbase", "BK_Soil", -1.60, 1.60, -1.60, 1.60, 0, 1.20, ch=0.13, taper=0.10)
    for s in (-1, 1):
        recess(r, "wco_pface%d" % s, "BK_Panel", 0, 5.6, 1.80, 5.8, s * 1.32, s * 1.02,
               depth=0.10, rim=0.15, side=s)
    # recessed panels on the two outward faces of each arm
    recess(r, "wco_fx", "BK_Panel", (1.9 + arm) / 2, 5.6, arm - 2.2, 5.8, -T / 2 - 0.02, -T / 2 + 0.30,
           depth=0.10, rim=0.16, side=-1)
    recess(r, "wco_fx2", "BK_Panel", (1.9 + arm) / 2, 5.6, arm - 2.2, 5.8, T / 2 + 0.02, T / 2 - 0.30,
           depth=0.10, rim=0.16, side=1)
    recess(r, "wco_fy", "BK_Panel", -T / 2 - 0.02, 5.6, arm - 2.2, 5.8, (1.9 + arm) / 2, (1.9 + arm) / 2 + 0.32,
           depth=0.10, rim=0.16, side=1)
    recess(r, "wco_fy2", "BK_Panel", T / 2 + 0.02, 5.6, arm - 2.2, 5.8, (1.9 + arm) / 2, (1.9 + arm) / 2 - 0.32,
           depth=0.10, rim=0.16, side=-1)
    for s in (-1, 1):
        slit(r, "wco_hz%d" % s, "BK_Hazard", -1.30, 1.30, s * 1.62, 0.50, 0.86, depth=0.05)
    box(r, "wco_glow", "BK_Glow", -0.30, 0.30, -1.34, -1.30, 3.0, 7.6)


@piece("walls", "Wall_Corner_Inner", "inside corner: continuous body + buttress post", (300, 700))
def _(r):
    arm = 7.14
    prism_z(r, "wci_body", "BK_Frame", lpts(arm, T), 1.15, H - 0.82)
    prism_z(r, "wci_cap", "BK_Frame", lpts(arm, T + 0.22), H - 0.82, H - 0.08)
    prism_z(r, "wci_skirt", "BK_Soil", lpts(arm + 0.10, T + 0.32), 0, 1.15)
    cbox(r, "wci_post", "BK_Frame", -1.45, 1.45, -1.45, 1.45, 1.15, H + 0.12, ch=0.18, taper=0.05)
    cbox(r, "wci_postcap", "BK_Frame", -1.60, 1.60, -1.60, 1.60, H + 0.12, H + 0.66, ch=0.10, taper=0.26)
    cbox(r, "wci_postbase", "BK_Soil", -1.72, 1.72, -1.72, 1.72, 0, 1.20, ch=0.14, taper=0.10)
    for s in (-1, 1):
        recess(r, "wci_pface%d" % s, "BK_Panel", -0.62, 5.6, 1.5, 5.6, s * 1.47 * 0 + s * 1.47, s * 1.20,
               depth=0.10, rim=0.14, side=s)
    recess(r, "wci_gx", "BK_Panel", (1.9 + arm) / 2, 5.6, arm - 2.2, 5.8, -T / 2 - 0.02, -T / 2 + 0.30,
           depth=0.10, rim=0.16, side=-1)
    recess(r, "wci_gy", "BK_Panel", -T / 2 - 0.02, 5.6, arm - 2.2, 5.8, (1.9 + arm) / 2, (1.9 + arm) / 2 + 0.32,
           depth=0.10, rim=0.16, side=1)
    for s in (-1, 1):
        slit(r, "wci_hz%d" % s, "BK_Hazard", -1.44, 1.44, s * 1.74, 0.52, 0.90, depth=0.05)
    box(r, "wci_glow", "BK_Glow", -0.28, 0.28, -1.49, -1.45, 3.2, 7.4)


@piece("walls", "Wall_Pilaster", "three inset structural pilasters", (280, 620))
def _(r):
    zc, centers, seg = wall_chassis(r, "wp", bays=3, omit=(0, 1, 2), bay_z1=8.1)
    for i, cx in enumerate(centers):
        cbox(r, "wp_pil%d" % i, "BK_Frame", cx - 0.52, cx + 0.52, -T / 2 - 0.34, -T / 2 + 0.10,
             1.30, 8.60, ch=0.10, taper=0.04)
        recess(r, "wp_pilface%d" % i, "BK_Panel", cx, 5.0, 0.72, 5.6, -T / 2 - 0.35, -T / 2 - 0.10,
               depth=0.09, rim=0.12, side=-1)
        cbox(r, "wp_pilbase%d" % i, "BK_Soil", cx - 0.68, cx + 0.68, -T / 2 - 0.42, -T / 2 + 0.12,
             1.30, 1.95, ch=0.07)
    for i in range(2):
        sx = (centers[i] + centers[i + 1]) / 2
        cbox(r, "wp_pier%d" % i, "BK_Frame", sx - 0.10, sx + 0.10, -T / 2 - 0.08, T / 2 + 0.08,
             1.30, 8.35, ch=0.04)


@piece("walls", "Wall_Buttress", "two external buttress ribs", (300, 680))
def _(r):
    zc, centers, seg = wall_chassis(r, "wb", bays=3)
    for i, s in ((0, -1), (2, 1)):
        cx = centers[i]
        rib(r, "wb_rib%d" % i, "BK_Frame", cx - 0.62, cx + 0.62, -T / 2 - 0.66, -T / 2 + 0.12, 0, 7.9, lean=0.5)
        cbox(r, "wb_ribbase%d" % i, "BK_Soil", cx - 0.82, cx + 0.82, -T / 2 - 0.78, -T / 2 + 0.14,
             0, 1.35, ch=0.10, taper=0.12)
        cbox(r, "wb_ribhead%d" % i, "BK_Frame", cx - 0.50, cx + 0.50, -T / 2 - 0.30, -T / 2 + 0.12,
             7.9, 8.35, ch=0.06)


@piece("walls", "Wall_Pipes", "exterior utility pipe run", (300, 700))
def _(r):
    zc, centers, seg = wall_chassis(r, "wpi", bays=3)
    pipes = [(-1.02, 3.4, 0.20), (-0.94, 4.25, 0.14), (-1.00, 5.0, 0.11)]
    for i, (py, pz, r_) in enumerate(pipes):
        o = cyl(r, "wpi_pipe%d" % i, "BK_Frame", 0, 0, -W / 2 + 0.9, W / 2 - 0.9, r_, axis="x", seg=6)
        o.location = (0, py, pz)
    for i, bx in enumerate([-5.0, -1.7, 1.7, 5.0]):
        box(r, "wpi_bracket%d" % i, "BK_Frame", bx - 0.10, bx + 0.10, -T / 2 - 0.26, -T / 2 + 0.08, 2.75, 5.45)
        for j, (py, pz, r_) in enumerate(pipes[:2]):
            box(r, "wpi_strap%d_%d" % (i, j), "BK_Frame", bx - 0.12, bx + 0.12,
                py - r_ - 0.05, py + r_ + 0.05, pz - 0.05, pz + 0.05)
    o = cyl(r, "wpi_valve", "BK_Hazard", 0, 0, -0.14, 0.14, 0.28, axis="x", seg=6)
    o.location = (1.7, -1.04, 3.4)


@piece("walls", "Wall_Sign", "hazard warning plate with glowing designator", (250, 560))
def _(r):
    zc, centers, seg = wall_chassis(r, "wsg", bays=3, omit=(1,))
    cx = centers[1]
    cbox(r, "wsg_plate", "BK_Frame", cx - 2.3, cx + 2.3, -T / 2 - 0.16, -T / 2 + 0.05, 3.9, 7.3, ch=0.08)
    slit(r, "wsg_hz", "BK_Hazard", cx - 2.05, cx + 2.05, -T / 2 - 0.17, 4.05, 4.55, depth=0.04)
    slit(r, "wsg_hz2", "BK_Hazard", cx - 2.05, cx + 2.05, -T / 2 - 0.17, 6.65, 7.15, depth=0.04)
    for i in range(3):
        box(r, "wsg_glow%d" % i, "BK_Glow", cx - 1.35 + i * 1.35, cx - 1.05 + i * 1.35,
            -T / 2 - 0.20, -T / 2 - 0.16, 5.05, 6.15)
    cbox(r, "wsg_brow", "BK_Frame", cx - 2.45, cx + 2.45, -T / 2 - 0.26, -T / 2 + 0.06, 7.30, 7.62, ch=0.05)


@piece("walls", "Wall_Gate_Arch", "square gate portal, 6 wide clear opening", (450, 900))
def _(r):
    post_w = 3.6
    clear = 6.0
    for s in (-1, 1):
        x0 = s * clear / 2
        x1 = x0 + s * post_w
        cbox(r, "wga_post%d" % s, "BK_Frame", min(x0, x1), max(x0, x1), -1.05, 1.05, 0, H - 1.6,
             ch=0.18, taper=0.06)
        cbox(r, "wga_postbase%d" % s, "BK_Soil", min(x0 - s * 0.12, x1), max(x0 - s * 0.12, x1),
             -1.18, 1.18, 0, 1.45, ch=0.14, taper=0.10)
        for i in range(3):
            zz = 1.9 + i * 2.5
            cbox(r, "wga_flange%d_%d" % (s, i), "BK_Panel",
                 min(x0 + s * 0.05, x1 - s * 0.15), max(x0 + s * 0.05, x1 - s * 0.15),
                 -1.12, 1.12, zz, zz + 1.5, ch=0.05)
        slit(r, "wga_hz%d" % s, "BK_Hazard", min(x0 + s * 0.2, x1 - s * 0.2),
             max(x0 + s * 0.2, x1 - s * 0.2), -1.14, 1.52, 1.92, depth=0.05)
    cbox(r, "wga_lintel", "BK_Frame", -W / 2, W / 2, -1.15, 1.15, H - 1.6, H - 0.15, ch=0.16, taper=0.10)
    cbox(r, "wga_crown", "BK_Frame", -W / 2 + 0.4, W / 2 - 0.4, -1.25, 1.25, H - 0.15, H + 0.45,
         ch=0.12, taper=0.26)
    band(r, "wga_band", "BK_Panel", -clear / 2, clear / 2, -1.16, 1.16, H - 1.7, H - 1.35, ch=0.05)
    for i in range(4):
        cx = -clear / 2 + clear * (i + 0.5) / 4
        box(r, "wga_glow%d" % i, "BK_Glow", cx - 0.22, cx + 0.22, -1.20, -1.15, H - 1.55, H - 1.30)
    for s in (-1, 1):
        cbox(r, "wga_brace%d" % s, "BK_Frame", min(s * 3.0, s * 5.2), max(s * 3.0, s * 5.2),
             -0.55, 0.55, H - 1.62, H - 1.30, ch=0.05)


# ---------------------------------------------------------------- DAMAGE (footprints match bases)
def _blown_hole(r, p, cx, cz, w, h, yf, seed=5):
    """Fractured opening: irregular rim of shards instead of a clean rectangle."""
    rnd = _rng_local(seed)
    n = 7
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rad = 0.5 + rnd() * 0.5
        pts.append((cx + math.cos(a) * w / 2 * rad, cz + math.sin(a) * h / 2 * rad))
    for i in range(n):
        x0, z0 = pts[i]
        x1, z1 = pts[(i + 1) % n]
        cbox(r, "%s_shard%d" % (p, i), "BK_Panel", min(x0, x1), max(x0, x1), yf - 0.14, yf + 0.05,
             min(z0, z1), max(z0, z1), ch=0.03)


def _rng_local(seed):
    st = [seed & 0x7FFFFFFF or 1]

    def nxt():
        st[0] = (1103515245 * st[0] + 12345) & 0x7FFFFFFF
        return st[0] / 0x7FFFFFFF
    return nxt


@piece("damage", "Wall_Solid_Breach", "solid wall blown open: exposed core, rebar, rubble", (400, 1000))
def _(r):
    zc, centers, seg = wall_chassis(r, "wsb", bays=3, omit=(0, 1), bay_z1=6.2)
    # torn opening in bays 0-1, jagged upper lip
    jag(r, "wsb_lip", "BK_Panel", -W / 2 + 1.3, -0.4, -0.52, 0.52, 6.15, 8.55, teeth=5, seed=11, drop=1.0)
    for i in range(4):
        xx = -5.4 + i * 1.35
        cbox(r, "wsb_tooth%d" % i, "BK_Frame", xx, xx + 0.34, -0.60, 0.60, 6.10, 6.10 + 0.55 + 0.2 * (i % 2),
             ch=0.03)
    # exposed internal structure
    for i in range(3):
        box(r, "wsb_slab%d" % i, "BK_Frame", -6.2, -0.6, -0.30, 0.30, 1.35 + i * 1.6, 1.55 + i * 1.6)
    rebar(r, "wsb", -3.2, 0, 6.0, n=5, span=3.4, length=2.0, seed=13)
    rebar(r, "wsb_b", -4.6, 0, 1.4, n=3, span=2.4, length=1.6, seed=17)
    rubble(r, "wsb", -3.4, -0.9, n=7, spread=3.6, base=0, seed=19, big=1.0)
    box(r, "wsb_glow", "BK_Glow", 3.4, 4.6, -0.74, -0.68, 5.55, 5.75)


@piece("damage", "Wall_Solid_Cracked", "solid wall with stepped broken top", (350, 850))
def _(r):
    zc, centers, seg = wall_chassis(r, "wsc", bays=3, cap=False, bay_z1=6.4)
    jag(r, "wsc_top", "BK_Panel", -W / 2 + 1.15, W / 2 - 1.15, -0.55, 0.55, 6.4, H - 0.6, teeth=6, seed=23, drop=2.4)
    for i in range(3):
        xx = -3.6 + i * 2.3
        cbox(r, "wsc_crack%d" % i, "BK_Frame", xx, xx + 0.16, -0.58, 0.58, 2.2, 6.2, ch=0.02)
    rubble(r, "wsc", 0.5, -0.8, n=4, spread=2.6, base=0, seed=29, big=0.7)


@piece("damage", "Wall_Solid_Scorched", "solid wall, blast scorched, torn cap", (350, 850))
def _(r):
    zc, centers, seg = wall_chassis(r, "wss", bays=3, glow=False)
    for i, (cx, cz, ww, hh) in enumerate([(-4.2, 5.4, 3.0, 3.4), (0.4, 6.4, 2.4, 2.6), (4.6, 4.2, 2.2, 3.0)]):
        recess(r, "wss_scorch%d" % i, "BK_Soil", cx, cz, ww, hh, -T / 2 - 0.07, -T / 2 + 0.10,
               depth=0.05, rim=0.10, side=-1)
    jag(r, "wss_cap", "BK_Frame", -W / 2 + 1.3, 2.0, -0.84, 0.84, 9.25, H, teeth=4, seed=31, drop=0.55)
    rubble(r, "wss", 5.6, -0.9, n=4, spread=2.2, base=0, seed=37, big=0.6)


@piece("damage", "Wall_Window_Broken", "window with shattered frame", (400, 900))
def _(r):
    zc, centers, seg = wall_chassis(r, "wwb", bays=3, omit=(1,))
    cx = centers[1]
    yf = -T / 2 - 0.06
    xa, xb, za, zb = cx - 1.35, cx + 1.35, 4.95, 7.45
    for tag, (bx0, bx1, bz0, bz1) in {
        "sill": (xa - 0.18, xb + 0.18, za - 0.22, za + 0.06),
        "head": (xa - 0.18, xb + 0.18, zb - 0.30, zb + 0.10),
        "jl": (xa - 0.16, xa + 0.06, za, zb),
        "jr": (xb - 0.06, xb + 0.16, za, zb - 0.3),
    }.items():
        cbox(r, "wwb_" + tag, "BK_Frame", bx0, bx1, yf - 0.14, yf, bz0, bz1, ch=0.05)
    for i in range(6):
        rr = _rng_local(41 + i)
        px = cx + (rr() - 0.5) * 2.2
        pz = za + 0.3 + rr() * 1.6
        rbox(r, "wwb_glass%d" % i, "BK_Glass", px, yf + 0.06, pz, 0.34, 0.03, 0.30,
             rx=rr() * 50 - 25, rz=rr() * 60 - 30)
    rebar(r, "wwb", cx, yf + 0.1, 7.3, n=3, span=1.8, length=0.9, seed=43)


@piece("damage", "Wall_Vent_Breach", "vent wall with hanging grille", (400, 900))
def _(r):
    zc, centers, seg = wall_chassis(r, "wvb2", bays=3, omit=(1,))
    cx = centers[1]
    yf = -T / 2 - 0.06
    for i in range(4):
        rr = _rng_local(47 + i)
        rbox(r, "wvb2_slat%d" % i, "BK_Frame", cx - 1.6 + i * 1.0, yf - 0.16, 5.4 - i * 0.22,
             1.0, 0.30, 0.10, rx=42 + rr() * 22, rz=rr() * 18 - 9)
    cbox(r, "wvb2_frame", "BK_Frame", cx - 1.95, cx + 1.95, yf - 0.12, yf, 7.1, 7.42, ch=0.05)
    recess(r, "wvb2_dark", "BK_Soil", cx, 5.9, 3.3, 2.5, yf + 0.02, yf + 0.30, depth=0.06, rim=0.08, side=-1)
    rubble(r, "wvb2", cx, -0.8, n=4, spread=2.0, base=0, seed=53, big=0.6)


@piece("damage", "Door_Frame_Broken", "portal frame, buckled lintel, one post stub", (400, 900))
def _(r):
    cbox(r, "dfb_postl", "BK_Frame", -W / 2, -W / 2 + 1.9, -0.78, 0.78, 0, 5.4, ch=0.15)
    jag(r, "dfb_stub", "BK_Frame", -W / 2, -W / 2 + 1.9, -0.78, 0.78, 5.4, 6.15, teeth=3, seed=59, drop=0.5)
    cbox(r, "dfb_postr", "BK_Frame", W / 2 - 1.9, W / 2, -0.78, 0.78, 0, H - 1.4, ch=0.15)
    rbox(r, "dfb_lintel", "BK_Frame", 1.4, 0, 7.6, W - 1.0, 1.56, 0.52, rz=-9.5)
    for i in range(3):
        cbox(r, "dfb_hang%d" % i, "BK_Panel", -1.2 + i * 2.0, -0.8 + i * 2.0, -0.30, 0.30,
             6.4 + i * 0.12, 7.0 + i * 0.12, ch=0.03)
    pad(r, "dfb_padl", "BK_Soil", -(W / 2 - 0.95), 0, 2.2, 1.9, 0, 0.55, ch=0.10)
    rubble(r, "dfb", 1.0, -0.8, n=6, spread=4.2, base=0, seed=61, big=0.9)
    rebar(r, "dfb", 2.2, 0, 6.3, n=3, span=2.2, length=1.1, seed=67)


@piece("damage", "Corner_Column_Broken", "column snapped mid-shaft", (400, 900))
def _(r):
    cbox(r, "ccb_base", "BK_Soil", -2.05, 2.05, -2.45, 2.45, 0, 1.15, ch=0.14, taper=0.14)
    cbox(r, "ccb_shaft", "BK_Frame", -1.55, 1.55, -2.0, 2.0, 1.15, 5.3, ch=0.16)
    jag(r, "ccb_break", "BK_Frame", -1.55, 1.55, -2.0, 2.0, 5.3, 6.1, teeth=4, seed=71, drop=0.6)
    rebar(r, "ccb", 0, 0, 5.9, n=5, span=2.4, length=1.8, seed=73)
    # fallen upper section, leaning against the stump
    rbox(r, "ccb_fallen", "BK_Frame", 2.9, 0.4, 1.5, 1.7, 3.6, 5.2, ry=74, rz=18)
    rubble(r, "ccb", 1.2, -1.2, n=5, spread=3.4, base=0, seed=79, big=0.9)
    box(r, "ccb_glow", "BK_Glow", -0.35, 0.35, -2.06, -2.0, 2.4, 4.6)


@piece("damage", "Corner_Column_Scorched", "column intact but blackened", (250, 600))
def _(r):
    cbox(r, "ccs_shaft", "BK_Frame", -1.55, 1.55, -2.0, 2.0, 0, H - 0.55, ch=0.18, taper=0.06)
    cbox(r, "ccs_base", "BK_Soil", -2.05, 2.05, -2.45, 2.45, 0, 1.15, ch=0.14, taper=0.14)
    cbox(r, "ccs_cap", "BK_Frame", -1.85, 1.85, -2.25, 2.25, H - 0.55, H, ch=0.12, taper=0.22)
    for i, (cx, cz, ww, hh) in enumerate([(0, 4.2, 2.6, 5.0), (0, 8.0, 2.2, 2.4)]):
        recess(r, "ccs_burn%d" % i, "BK_Soil", cx, cz, ww, hh, -2.03, -1.75, depth=0.05, rim=0.10, side=-1)
    jag(r, "ccs_capedge", "BK_Frame", -1.85, 1.2, -2.25, 2.25, H - 0.28, H, teeth=3, seed=83, drop=0.3)
    rubble(r, "ccs", 0, -2.6, n=3, spread=2.0, base=0, seed=89, big=0.5)


@piece("damage", "Roof_Slab_Hole", "roof slab blown open", (400, 1000))
def _(r):
    sz = 33.56
    cbox(r, "rsh_frame", "BK_Frame", -sz / 2, sz / 2, -sz / 2, sz / 2, 0, 0.34, ch=0.10)
    for i in range(3):
        for j in range(3):
            if i == 1 and j == 1:
                continue
            x0 = -sz / 2 + 0.4 + i * (sz - 0.8) / 3
            y0 = -sz / 2 + 0.4 + j * (sz - 0.8) / 3
            cbox(r, "rsh_p%d_%d" % (i, j), "BK_Panel", x0, x0 + (sz - 0.8) / 3 - 0.22, y0,
                 y0 + (sz - 0.8) / 3 - 0.22, 0.34, 1.30, ch=0.06, taper=0.04)
    jag(r, "rsh_rim", "BK_Frame", -5.2, 5.2, -5.2, 5.2, 0.30, 1.05, teeth=6, seed=97, drop=0.7)
    rebar(r, "rsh", 0, 0, 0.5, n=6, span=7.0, length=1.5, seed=101)
    rubble(r, "rsh", 0, 0, n=6, spread=6.0, base=0, seed=103, big=1.2)


@piece("damage", "Roof_Slab_Cracked", "roof slab with tilted broken plate", (350, 900))
def _(r):
    sz = 33.56
    cbox(r, "rsc_frame", "BK_Frame", -sz / 2, sz / 2, -sz / 2, sz / 2, 0, 0.34, ch=0.10)
    for i in range(3):
        for j in range(3):
            x0 = -sz / 2 + 0.4 + i * (sz - 0.8) / 3
            y0 = -sz / 2 + 0.4 + j * (sz - 0.8) / 3
            if i == 2 and j == 1:
                rbox(r, "rsc_p%d_%d" % (i, j), "BK_Panel", x0 + (sz - 0.8) / 6, y0 + (sz - 0.8) / 6,
                     0.15, (sz - 0.8) / 3 - 0.22, (sz - 0.8) / 3 - 0.22, 0.96, rx=11, ry=-6)
                continue
            cbox(r, "rsc_p%d_%d" % (i, j), "BK_Panel", x0, x0 + (sz - 0.8) / 3 - 0.22, y0,
                 y0 + (sz - 0.8) / 3 - 0.22, 0.34, 1.30, ch=0.06, taper=0.04)
    rebar(r, "rsc", 9.0, 2.0, 0.9, n=4, span=4.0, length=1.2, seed=107)
    rubble(r, "rsc", 10.5, 2.5, n=4, spread=4.0, base=0, seed=109, big=0.9)


@piece("damage", "Container_Open", "container with doors swung open", (350, 850))
def _(r):
    CL, CW, CH2 = 21.82, 7.8, 7.6
    cbox(r, "co_body", "BK_Navy", -CL / 2, CL / 2 - 1.0, -CW / 2, CW / 2, 0, CH2, ch=0.10)
    for i in range(4):
        cbox(r, "co_rib%d" % i, "BK_Frame", -CL / 2 + 0.5 + i * 4.4, -CL / 2 + 0.9 + i * 4.4,
             -CW / 2 - 0.06, CW / 2 + 0.06, 0.4, CH2 - 0.4, ch=0.03)
    for s, ang in ((1, 84), (1, 62)):
        rbox(r, "co_door%d" % int(ang), "BK_Navy", CL / 2 - 0.6, s * (CW / 2 - 1.4), CH2 / 2,
             3.6, 0.18, CH2 - 0.3, rz=ang * (1 if ang < 70 else 1))
    cbox(r, "co_floor", "BK_Soil", -CL / 2 + 0.2, CL / 2 - 1.0, -CW / 2 + 0.2, CW / 2 - 0.2, 0, 0.28, ch=0.05)
    rubble(r, "co", CL / 2 + 1.6, 0, n=4, spread=3.0, base=0, seed=113, big=0.7)


@piece("damage", "Container_Damaged", "container dented, crushed corner, torn door", (350, 850))
def _(r):
    CL, CW, CH2 = 21.82, 7.8, 7.6
    cbox(r, "cd_body", "BK_Navy", -CL / 2, CL / 2 - 1.0, -CW / 2, CW / 2, 0, CH2, ch=0.10)
    for i in range(3):
        cbox(r, "cd_rib%d" % i, "BK_Frame", -CL / 2 + 0.6 + i * 5.2, -CL / 2 + 1.0 + i * 5.2,
             -CW / 2 - 0.06, CW / 2 + 0.06, 0.4, CH2 - 0.4, ch=0.03)
    # crushed corner: stacked offset plates
    for i in range(4):
        rr = _rng_local(127 + i)
        rbox(r, "cd_crush%d" % i, "BK_Navy", CL / 2 - 0.9 - i * 0.5, -CW / 2 + 1.0 + i * 0.4,
             1.2 + i * 1.3, 1.5, 1.2, 1.1, rz=rr() * 30 - 15, rx=rr() * 20 - 10)
    rbox(r, "cd_door", "BK_Navy", CL / 2 - 0.4, -CW / 2 + 2.4, CH2 / 2 - 0.4, 3.4, 0.16, CH2 - 1.2, rz=48, rx=12)
    rubble(r, "cd", CL / 2 + 0.8, -1.2, n=5, spread=3.6, base=0, seed=131, big=0.8)


@piece("damage", "Blast_Door_Open", "blast door slid open, leaves in pockets", (450, 900))
def _(r):
    cbox(r, "bdo_frame_l", "BK_Frame", -W / 2 - 0.10, -W / 2 + 2.0, -0.95, 0.95, 0, H, ch=0.14)
    cbox(r, "bdo_frame_r", "BK_Frame", W / 2 - 2.0, W / 2 + 0.10, -0.95, 0.95, 0, H, ch=0.14)
    cbox(r, "bdo_lintel", "BK_Frame", -W / 2, W / 2, -0.98, 0.98, H - 2.0, H, ch=0.12, taper=0.12)
    cbox(r, "bdo_sill", "BK_Soil", -W / 2 + 1.9, W / 2 - 1.9, -0.90, 0.90, 0, 0.34, ch=0.06)
    for s, tag in ((-1, "l"), (1, "r")):
        x0 = s * 1.35
        x1 = x0 + s * 1.15
        cbox(r, "bdo_leaf_%s" % tag, "BK_Navy", min(x0, x1), max(x0, x1), -0.30, 0.30, 0.36, H - 2.05, ch=0.06)
        for k in range(3):
            zz = 0.9 + k * 2.3
            cbox(r, "bdo_stif_%s_%d" % (tag, k), "BK_Frame", min(x0, x1) + 0.06, max(x0, x1) - 0.06,
                 -0.40, -0.28, zz, zz + 0.30, ch=0.03)
    box(r, "bdo_glow", "BK_Glow", -2.6, 2.6, -1.02, -0.97, H - 1.05, H - 0.95)


@piece("damage", "Blast_Door_Damaged", "blast door jammed half open, bent leaf", (450, 900))
def _(r):
    cbox(r, "bdd_frame_l", "BK_Frame", -W / 2 - 0.10, -W / 2 + 2.0, -0.95, 0.95, 0, H, ch=0.14)
    cbox(r, "bdd_frame_r", "BK_Frame", W / 2 - 2.0, W / 2 + 0.10, -0.95, 0.95, 0, H, ch=0.14)
    rbox(r, "bdd_lintel", "BK_Frame", 0.4, 0, H - 1.0, W, 1.9, 0.6, rz=-4.5)
    cbox(r, "bdd_sill", "BK_Soil", -W / 2 + 1.9, W / 2 - 1.9, -0.90, 0.90, 0, 0.34, ch=0.06)
    cbox(r, "bdd_leaf_l", "BK_Navy", -W / 2 + 2.1, -1.2, -0.34, 0.34, 0.36, H - 2.4, ch=0.06)
    rbox(r, "bdd_leaf_r", "BK_Navy", 1.0, 0.10, (H - 2.0) / 2 + 0.3, 2.6, 0.60, H - 2.4, rz=17, rx=5)
    for i in range(3):
        cbox(r, "bdd_bent%d" % i, "BK_Frame", 0.2 + i * 1.0, 0.5 + i * 1.0, -0.46, -0.34,
             0.9 + i * 2.2, 1.25 + i * 2.2, ch=0.03)
    rubble(r, "bdd", 2.4, -1.0, n=5, spread=3.4, base=0, seed=137, big=0.8)


@piece("damage", "Wall_Half_Breach", "half wall with jagged top", (300, 750))
def _(r):
    wall_chassis(r, "whb", w=7.14, bays=1, post_w=0.90, cap=False, bay_z1=5.6)
    jag(r, "whb_top", "BK_Panel", -7.14 / 2 + 0.85, 7.14 / 2 - 0.85, -0.55, 0.55, 5.6, H - 1.2,
        teeth=4, seed=139, drop=2.8)
    rebar(r, "whb", 0.0, 0, H - 2.4, n=3, span=2.0, length=1.8, seed=149)
    rubble(r, "whb", 0.5, -1.0, n=4, spread=2.4, base=0, seed=151, big=0.7)


@piece("damage", "Wall_Low_Breach", "low wall with a gap blasted through", (280, 700))
def _(r):
    zc, centers, seg = wall_chassis(r, "wlb", h=5.0, bays=3, omit=(1,), bay_z1=3.55, cap_h=0.60)
    rbox(r, "wlb_jag", "BK_Panel", centers[1], -0.30, 3.3, 1.5, 0.55, 1.5, rz=14)
    jag(r, "wlb_edge", "BK_Panel", centers[1] - 0.9, centers[1] + 0.9, -0.55, 0.55, 2.6, 3.6, teeth=3, seed=157, drop=0.6)
    rubble(r, "wlb", centers[1], -0.9, n=5, spread=2.8, base=0, seed=163, big=0.8)
    rebar(r, "wlb", centers[1], 0, 2.4, n=3, span=1.8, length=1.2, seed=167)
