"""GF Kit_BK v2 - utility family (17 pieces)."""
import bpy
import math

from gfkit_v2 import (W, T, H, piece, box, rbox, cyl, _obj_va, cbox, recess, band, rib, pad,
                      louvres, slit, rubble, rebar, _rng)


@piece("utility", "Barrel", "single drum", (80, 350))
def _(r):
    cyl(r, "ba_body", "BK_Navy", 0, 0, 0, 2.8, 0.90, axis="z", seg=10)
    for z in (0.55, 1.40, 2.25):
        cyl(r, "ba_rib%d" % int(z * 10), "BK_Frame", 0, 0, z, z + 0.16, 0.95, axis="z", seg=10)
    cyl(r, "ba_lid", "BK_Frame", 0, 0, 2.8, 2.95, 0.86, axis="z", seg=10)
    box(r, "ba_hz", "BK_Hazard", -0.55, 0.55, -0.93, -0.88, 1.62, 2.02)


@piece("utility", "Barrels_Group", "four drums, one on its side", (200, 700))
def _(r):
    for i, (bx, by) in enumerate([(-1.5, -1.5), (1.5, -1.5), (-1.5, 1.6)]):
        cyl(r, "bg_body%d" % i, "BK_Navy", bx, by, 0, 2.8, 0.90, axis="z", seg=10)
        for z in (0.75, 2.05):
            cyl(r, "bg_rib%d_%d" % (i, int(z * 10)), "BK_Frame", bx, by, z, z + 0.16, 0.95, axis="z", seg=10)
        cyl(r, "bg_lid%d" % i, "BK_Frame", bx, by, 2.8, 2.95, 0.86, axis="z", seg=10)
    o = cyl(r, "bg_fallen", "BK_Navy", 0, 0, -1.4, 1.4, 0.90, axis="x", seg=10)
    o.location = (1.6, 1.9, 0.92)
    for k in (-0.75, 0.75):
        o = cyl(r, "bg_frib%d" % int(k * 10 + 10), "BK_Frame", 0, 0, k - 0.08, k + 0.08, 0.95, axis="x", seg=10)
        o.location = (1.6, 1.9, 0.92)
    box(r, "bg_pal", "BK_Soil", -2.6, 2.6, -2.6, 2.6, 0, 0.22)
    box(r, "bg_hz", "BK_Hazard", -0.55, 0.55, -0.93, -0.88, 1.62, 2.02)


@piece("utility", "Vent_Box", "wall exhaust box with louvres", (120, 450))
def _(r):
    cbox(r, "vb_body", "BK_Frame", -1.7, 1.7, 0, 1.35, 0, 2.9, ch=0.10)
    louvres(r, "vb_louvre", "BK_Frame", 0, 1.75, 2.5, 1.5, -0.02, n=4, depth=0.22, pitch_deg=34)
    cbox(r, "vb_flange", "BK_Panel", -1.95, 1.95, 0, 0.16, -0.10, 3.05, ch=0.06)
    cyl(r, "vb_duct", "BK_Frame", 0, 0.9, 2.9, 4.1, 0.62, axis="z", seg=10)
    cyl(r, "vb_cap", "BK_Frame", 0, 0.9, 4.1, 4.25, 0.72, axis="z", seg=10)


@piece("utility", "Comms_Box", "comms cabinet with cyan screen", (120, 450))
def _(r):
    cbox(r, "cb_body", "BK_Frame", -1.1, 1.1, -0.55, 0.55, 0, 3.6, ch=0.10, taper=0.03)
    recess(r, "cb_face", "BK_Panel", 0, 2.4, 1.70, 1.9, -0.56, -0.30, depth=0.07, rim=0.11, side=-1)
    box(r, "cb_screen", "BK_Cyan", -0.72, 0.72, -0.66, -0.62, 1.85, 2.75)
    for i in range(3):
        box(r, "cb_btn%d" % i, "BK_Glow", -0.70 + i * 0.5, -0.58 + i * 0.5, -0.66, -0.62, 1.30, 1.42)
    cbox(r, "cb_hood", "BK_Frame", -1.22, 1.22, -0.72, 0.58, 3.6, 3.92, ch=0.06, taper=0.14)
    for s in (-1, 1):
        box(r, "cb_foot%d" % s, "BK_Soil", s * 0.9 - 0.30, s * 0.9 + 0.30, -0.5, 0.5, 0, 0.16)


@piece("utility", "AC_Unit", "rooftop A/C with fan", (200, 700))
def _(r):
    cbox(r, "ac_body", "BK_Frame", -2.1, 2.1, -1.4, 1.4, 0, 2.3, ch=0.12)
    cbox(r, "ac_lid", "BK_Panel", -2.2, 2.2, -1.5, 1.5, 2.3, 2.55, ch=0.08, taper=0.10)
    cyl(r, "ac_fan", "BK_Frame", 0, 0.2, 2.55, 2.62, 1.05, axis="z", seg=12)
    for i in range(5):
        a = 2 * math.pi * i / 5
        rbox(r, "ac_blade%d" % i, "BK_Frame", math.cos(a) * 0.52, 0.2 + math.sin(a) * 0.52, 2.60,
             0.85, 0.26, 0.06, rz=math.degrees(a))
    louvres(r, "ac_louvre", "BK_Frame", 0, 1.35, 3.4, 1.4, -1.42, n=4, depth=0.20, pitch_deg=32)
    for s in (-1, 1):
        box(r, "ac_rail%d" % s, "BK_Frame", -2.0, 2.0, s * 1.45 - 0.06, s * 1.45 + 0.06, 1.2, 1.32)
    slit(r, "ac_hz", "BK_Hazard", -1.4, 1.4, 1.44, 0.55, 0.85, depth=0.05)


@piece("utility", "Floor_Hatch", "raised floor hatch", (120, 450))
def _(r):
    cbox(r, "fh_frame", "BK_Frame", -1.8, 1.8, -1.8, 1.8, 0, 0.62, ch=0.10)
    cbox(r, "fh_lid", "BK_Navy", -1.55, 1.55, -1.55, 1.55, 0.62, 0.82, ch=0.08)
    for i in range(3):
        box(r, "fh_rib%d" % i, "BK_Frame", -1.4, 1.4, -1.4 + i * 1.4, -1.25 + i * 1.4, 0.82, 0.90)
    cbox(r, "fh_hinge", "BK_Frame", -1.55, -1.15, -0.22, 0.22, 0.62, 0.95, ch=0.04)
    box(r, "fh_handle", "BK_Frame", 0.95, 1.45, -0.22, 0.22, 0.80, 0.92)
    slit(r, "fh_hz", "BK_Hazard", -1.3, 1.3, -1.82, 0.18, 0.44, depth=0.05)


@piece("utility", "Pipe_Straight", "14.28 pipe run with brackets", (150, 600))
def _(r):
    for i, (py, r_) in enumerate([(-0.62, 0.34), (0.42, 0.24)]):
        o = cyl(r, "ps_pipe%d" % i, "BK_Frame", 0, 0, -W / 2, W / 2, r_, axis="x", seg=8)
        o.location = (0, py, 1.65 + (0.55 if i else 0))
    for i, bx in enumerate([-5.2, 0.0, 5.2]):
        cbox(r, "ps_brk%d" % i, "BK_Frame", bx - 0.10, bx + 0.10, -1.05, 0.95, 0, 1.95, ch=0.04)
        box(r, "ps_base%d" % i, "BK_Soil", bx - 0.55, bx + 0.55, -1.05, 0.95, 0, 0.22)
        for j, (py, r_) in enumerate([(-0.62, 0.34), (0.42, 0.24)]):
            box(r, "ps_strap%d_%d" % (i, j), "BK_Frame", bx - 0.12, bx + 0.12,
                py - r_ - 0.06, py + r_ + 0.06, 1.65 + (0.55 if j else 0) - 0.06,
                1.65 + (0.55 if j else 0) + 0.06)
    o = cyl(r, "ps_valve", "BK_Hazard", 0, 0, -0.16, 0.16, 0.30, axis="x", seg=8)
    o.location = (0.0, -0.62, 1.65)


@piece("utility", "Pipe_Elbow", "90 degree pipe elbow", (150, 600))
def _(r):
    o = cyl(r, "pe_runx", "BK_Frame", 0, 0, 0, 6.2, 0.34, axis="x", seg=8)
    o.location = (0, -1.0, 1.65)
    o = cyl(r, "pe_runy", "BK_Frame", 0, 0, 0, 5.4, 0.34, axis="y", seg=8)
    o.location = (6.2, 0, 1.65)
    cyl(r, "pe_elbow", "BK_Frame", 6.2, -1.0, 1.65, 1.99, 0.40, axis="z", seg=8)
    for i, bx in enumerate([-3.4, 1.6]):
        cbox(r, "pe_brk%d" % i, "BK_Frame", bx - 0.10, bx + 0.10, -1.35, -0.65, 0, 1.55, ch=0.04)
        box(r, "pe_base%d" % i, "BK_Soil", bx - 0.5, bx + 0.5, -1.35, -0.65, 0, 0.20)
    cbox(r, "pe_support", "BK_Frame", 5.9, 6.5, -1.35, -0.65, 0, 1.55, ch=0.05)
    o = cyl(r, "pe_flange", "BK_Frame", 0, 0, -0.10, 0.10, 0.44, axis="x", seg=8)
    o.location = (-3.6, -1.0, 1.65)


@piece("utility", "Pipe_Tee", "T junction", (200, 700))
def _(r):
    o = cyl(r, "pt_run", "BK_Frame", 0, 0, -W / 2, W / 2, 0.34, axis="x", seg=8)
    o.location = (0, -0.6, 1.65)
    o = cyl(r, "pt_branch", "BK_Frame", 0, 0, 0, 4.6, 0.28, axis="y", seg=8)
    o.location = (0.0, 0.4, 1.65)
    cyl(r, "pt_joint", "BK_Frame", 0, -0.6, 1.65, 1.99, 0.40, axis="z", seg=8)
    for bx in (-4.4, 4.4):
        cbox(r, "pt_brk%d" % int(bx * 10), "BK_Frame", bx - 0.10, bx + 0.10, -1.0, -0.2, 0, 1.55, ch=0.04)
        box(r, "pt_base%d" % int(bx * 10), "BK_Soil", bx - 0.5, bx + 0.5, -1.0, -0.2, 0, 0.20)
    o = cyl(r, "pt_flange", "BK_Frame", 0, 0, -0.09, 0.09, 0.40, axis="y", seg=8)
    o.location = (0.0, 4.9, 1.65)


@piece("utility", "Pipe_Support", "pipe rack holding three runs", (250, 800))
def _(r):
    for s in (-1, 1):
        cbox(r, "psu_leg%d" % s, "BK_Frame", s * 1.5 - 0.22, s * 1.5 + 0.22, -0.22, 0.22, 0, 6.2,
             ch=0.06, taper=0.03)
        cbox(r, "psu_foot%d" % s, "BK_Soil", s * 1.5 - 0.60, s * 1.5 + 0.60, -0.60, 0.60, 0, 0.35, ch=0.08)
    box(r, "psu_beam", "BK_Frame", -1.9, 1.9, -0.26, 0.26, 5.9, 6.25)
    box(r, "psu_beam2", "BK_Frame", -1.9, 1.9, -0.20, 0.20, 3.2, 3.45)
    rib(r, "psu_brace", "BK_Frame", -0.9, 0.9, -0.10, 0.10, 0.35, 3.2, lean=0.5)
    for i, (py, r_) in enumerate([(-0.85, 0.26), (0.0, 0.30), (0.85, 0.20)]):
        o = cyl(r, "psu_pipe%d" % i, "BK_Frame", 0, 0, -W / 2, W / 2, r_, axis="x", seg=6)
        o.location = (0, py, 6.45 + r_)
        box(r, "psu_saddle%d" % i, "BK_Frame", -0.20, 0.20, py - 0.34, py + 0.34, 6.25, 6.45)


@piece("utility", "Cable_Tray", "overhead cable tray at z=8", (150, 600))
def _(r):
    box(r, "ct_floor", "BK_Frame", -W / 2, W / 2, -0.62, 0.62, 7.85, 7.95)
    for s in (-1, 1):
        box(r, "ct_wall%d" % s, "BK_Frame", -W / 2, W / 2, s * 0.62 - 0.06, s * 0.62 + 0.06, 7.95, 8.45)
    for i, (py, r_) in enumerate([(-0.30, 0.16), (0.02, 0.20), (0.32, 0.14)]):
        o = cyl(r, "ct_cable%d" % i, "BK_Frame", 0, 0, -W / 2, W / 2, r_, axis="x", seg=6)
        o.location = (0, py, 8.05)
    for i, bx in enumerate([-5.0, 0.0, 5.0]):
        box(r, "ct_hang%d" % i, "BK_Frame", bx - 0.08, bx + 0.08, -0.08, 0.08, 8.45, 10.0)
        cbox(r, "ct_clamp%d" % i, "BK_Frame", bx - 0.22, bx + 0.22, -0.70, 0.70, 7.70, 7.85, ch=0.03)


@piece("utility", "Transformer", "yard transformer with fins", (350, 1200))
def _(r):
    cbox(r, "tr_tank", "BK_Frame", -1.6, 1.6, -1.2, 1.2, 1.0, 4.2, ch=0.12)
    cbox(r, "tr_base", "BK_Soil", -1.9, 1.9, -1.5, 1.5, 0, 1.05, ch=0.10)
    for s in (-1, 1):
        for i in range(4):
            box(r, "tr_fin%d_%d" % (s, i), "BK_Frame", s * 1.6 - s * 0.10, s * 1.6 + s * 0.55,
                -1.05 + i * 0.56, -0.85 + i * 0.56, 1.3, 3.9)
    cbox(r, "tr_lid", "BK_Panel", -1.7, 1.7, -1.3, 1.3, 4.2, 4.5, ch=0.08, taper=0.10)
    for i, (cx, cy, rr) in enumerate([(-0.8, -0.5, 0.28), (0.0, 0.4, 0.34), (0.8, -0.4, 0.24)]):
        cyl(r, "tr_insul%d" % i, "BK_Panel", cx, cy, 4.5, 6.2, rr, axis="z", seg=8, r2=rr * 0.55)
        cyl(r, "tr_cap%d" % i, "BK_Frame", cx, cy, 6.2, 6.35, rr * 0.62, axis="z", seg=8)
    box(r, "tr_hz", "BK_Hazard", -1.1, 1.1, -1.28, -1.22, 1.7, 2.2)
    box(r, "tr_glow", "BK_Glow", -0.4, 0.4, -1.26, -1.22, 3.1, 3.35)


@piece("utility", "Water_Tank", "elevated cylindrical tank on four legs", (400, 1200))
def _(r):
    for sx in (-1, 1):
        for sy in (-1, 1):
            cbox(r, "wt_leg%d%d" % (sx, sy), "BK_Frame", sx * 2.1 - 0.26, sx * 2.1 + 0.26,
                 sy * 2.1 - 0.26, sy * 2.1 + 0.26, 0, 7.4, ch=0.07, taper=0.03)
            cbox(r, "wt_foot%d%d" % (sx, sy), "BK_Soil", sx * 2.1 - 0.62, sx * 2.1 + 0.62,
                 sy * 2.1 - 0.62, sy * 2.1 + 0.62, 0, 0.38, ch=0.09)
    for z in (2.4, 6.6):
        box(r, "wt_ring%d" % int(z * 10), "BK_Frame", -2.3, 2.3, -0.14, 0.14, z, z + 0.26)
        box(r, "wt_ring2%d" % int(z * 10), "BK_Frame", -0.14, 0.14, -2.3, 2.3, z, z + 0.26)
    cyl(r, "wt_tank", "BK_Navy", 0, 0, 7.4, 12.6, 2.9, axis="z", seg=14)
    cyl(r, "wt_cone", "BK_Frame", 0, 0, 12.6, 14.0, 2.9, axis="z", seg=14, r2=1.5)
    for z in (8.6, 10.4):
        cyl(r, "wt_band%d" % int(z * 10), "BK_Frame", 0, 0, z, z + 0.20, 2.98, axis="z", seg=14)
    cyl(r, "wt_hatch", "BK_Frame", 0, 0, 14.0, 14.35, 0.62, axis="z", seg=8)
    o = cyl(r, "wt_pipe", "BK_Frame", 0, 0, 0, 3.2, 0.26, axis="z", seg=8)
    o.location = (2.1, 0, 0)
    box(r, "wt_hz", "BK_Hazard", -1.5, 1.5, -2.94, -2.88, 7.9, 8.4)


@piece("utility", "Fuel_Tank", "horizontal fuel tank on cradles", (400, 1200))
def _(r):
    o = cyl(r, "ft_body", "BK_Navy", 0, 0, -4.2, 4.2, 2.6, axis="x", seg=14)
    o.location = (0, 0, 5.0)
    for i in (-1, 1):
        o = cyl(r, "ft_end%d" % i, "BK_Frame", 0, 0, -0.25, 0.25, 2.62, axis="x", seg=14)
        o.location = (i * 4.25, 0, 5.0)
    for bx in (-2.6, 2.6):
        cbox(r, "ft_cradle%d" % int(bx * 10), "BK_Soil", bx - 0.55, bx + 0.55, -1.7, 1.7, 0, 2.9,
             ch=0.10, taper=0.12)
        box(r, "ft_strap%d" % int(bx * 10), "BK_Frame", bx - 0.30, bx + 0.30, -2.66, 2.66, 2.6, 3.0)
    box(r, "ft_walk", "BK_Frame", -4.2, 4.2, 2.45, 3.05, 7.15, 7.35)
    for i in range(5):
        box(r, "ft_step%d" % i, "BK_Frame", -3.8 + i * 1.9, -3.5 + i * 1.9, 2.45, 3.05, 6.2, 7.15)
    cyl(r, "ft_vent", "BK_Frame", 0, 0, 7.5, 9.2, 0.30, axis="z", seg=8)
    box(r, "ft_hz", "BK_Hazard", -2.2, 2.2, -2.62, -2.56, 4.2, 4.7)


@piece("utility", "Generator", "diesel generator set", (300, 900))
def _(r):
    cbox(r, "gn_skid", "BK_Soil", -3.5, 3.5, -1.9, 1.9, 0, 0.60, ch=0.10)
    cbox(r, "gn_body", "BK_Frame", -3.2, 3.2, -1.6, 1.6, 0.60, 3.9, ch=0.14, taper=0.05)
    cbox(r, "gn_lid", "BK_Panel", -3.3, 3.3, -1.7, 1.7, 3.9, 4.25, ch=0.09, taper=0.12)
    louvres(r, "gn_louvre", "BK_Frame", -1.6, 2.3, 3.0, 1.5, -1.62, n=4, depth=0.20, pitch_deg=32)
    recess(r, "gn_panel", "BK_Panel", 1.9, 2.3, 1.9, 1.6, -1.62, -1.35, depth=0.08, rim=0.12, side=-1)
    box(r, "gn_screen", "BK_Cyan", 1.25, 2.55, -1.72, -1.68, 2.35, 3.1)
    cyl(r, "gn_exh", "BK_Frame", 0, 0, 4.25, 6.1, 0.28, axis="z", seg=8)
    box(r, "gn_cap", "BK_Frame", -0.42, 0.42, -0.42, 0.42, 6.1, 6.35)
    slit(r, "gn_hz", "BK_Hazard", -2.6, 2.6, -1.94, 0.10, 0.44, depth=0.05)


@piece("utility", "Container", "cargo container", (300, 900))
def _(r):
    CL, CW, CH2 = 21.82, 7.8, 7.6
    cbox(r, "ct_body", "BK_Navy", -CL / 2, CL / 2, -CW / 2, CW / 2, 0, CH2, ch=0.12)
    for s in (-1, 1):
        for i in range(5):
            box(r, "ct_rib%d_%d" % (s, i), "BK_Frame", -CL / 2 + 0.6 + i * 4.2,
                -CL / 2 + 0.95 + i * 4.2, s * CW / 2 - s * 0.06, s * CW / 2 + s * 0.06, 0.45, CH2 - 0.45)
    cbox(r, "ct_top", "BK_Frame", -CL / 2, CL / 2, -CW / 2, CW / 2, CH2, CH2 + 0.22, ch=0.06, taper=0.10)
    for s in (-1, 1):
        cbox(r, "ct_door%d" % s, "BK_Navy", CL / 2 - 0.22, CL / 2 + 0.04, s * 1.9 - 1.85, s * 1.9 + 1.85,
             0.30, CH2 - 0.25, ch=0.06)
        for k in range(3):
            box(r, "ct_latch%d_%d" % (s, k), "BK_Frame", CL / 2 + 0.04, CL / 2 + 0.14,
                s * 1.9 - 0.12, s * 1.9 + 0.12, 1.2 + k * 2.1, 1.5 + k * 2.1)
    box(r, "ct_floor", "BK_Soil", -CL / 2 + 0.15, CL / 2 - 0.15, -CW / 2 + 0.15, CW / 2 - 0.15, 0, 0.22)


@piece("utility", "Crates", "stacked supply crates", (250, 800))
def _(r):
    def crate(nm, cx, cy, cz, s, h):
        cbox(r, nm, "BK_Navy", cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, cz, cz + h, ch=0.08)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(r, nm + "_p%d%d" % (sx, sy), "BK_Frame", cx + sx * s / 2 - sx * s * 0.09,
                    cx + sx * s / 2, cy + sy * s / 2 - sy * s * 0.09, cy + sy * s / 2,
                    cz, cz + h)
        box(r, nm + "_lid", "BK_Frame", cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, cz + h, cz + h + 0.12)
        recess(r, nm + "_face", "BK_Panel", cx, cz + h * 0.55, s * 0.66, h * 0.42,
               cy - s / 2 - 0.01, cy - s / 2 + 0.12, depth=0.05, rim=0.09, side=-1)
        slit(r, nm + "_hz", "BK_Hazard", cx - s * 0.34, cx + s * 0.34, cy - s / 2 - 0.02,
             cz + 0.24, cz + 0.44, depth=0.03)
    crate("cr_a", -2.2, -0.8, 0, 3.4, 2.4)
    crate("cr_b", 2.0, -1.0, 0, 3.0, 2.2)
    crate("cr_c", -1.2, 2.0, 0, 2.8, 2.1)
    crate("cr_d", -2.0, -0.7, 2.52, 3.0, 2.1)
    crate("cr_e", 2.1, -0.9, 2.32, 2.6, 1.9)
    box(r, "cr_pal", "BK_Soil", -4.0, 4.0, -2.8, 2.8, 0, 0.20)


