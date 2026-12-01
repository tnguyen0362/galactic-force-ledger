"""One-shot patch: upgrade the four under-detailed defence heroes."""
import ast
import re
import sys

PATH = "gfkit_v2_def.py"


def replace_piece(path, name, new_block):
    s = open(path, encoding="utf-8").read()
    m = re.search(r'@piece\("(\w+)", "%s"' % re.escape(name), s)
    assert m, ("missing piece", name)
    start = m.start()
    nxt = s.find("\n@piece(", start + 10)
    end = nxt + 1 if nxt != -1 else len(s)
    s = s[:start] + new_block.rstrip() + "\n\n\n" + s[end:]
    open(path, "w", encoding="utf-8").write(s)
    ast.parse(s)


RADAR = '''@piece("defence", "Radar", "rotating radar installation", (800, 1800))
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
    rbox(r, "rd_dish", "BK_Panel", 0, 0.4, 12.2, 10.5, 0.30, 9.2, rx=-18)
    for i in range(5):
        rbox(r, "rd_rib%d" % i, "BK_Frame", 0, 0.62, 12.2, 0.24, 0.40, 8.9, rx=-18, rz=-28 + i * 14)
    rbox(r, "rd_rim", "BK_Frame", 0, 0.42, 16.6, 10.7, 0.34, 0.42, rx=-18)
    rbox(r, "rd_spine", "BK_Frame", 0, 0.66, 12.2, 0.30, 0.34, 9.0, rx=-18)
    rbox(r, "rd_feed", "BK_Frame", 0, -2.4, 12.6, 0.24, 3.4, 0.24, rx=-18)
    o = cyl(r, "rd_horn", "BK_Frame", 0, 0, -0.32, 0.32, 0.34, axis="y", seg=8)
    o.location = (0, -4.0, 14.6)
    o.rotation_euler = (math.radians(-18), 0, 0)
    cbox(r, "rd_counter", "BK_Frame", -0.9, 0.9, 1.4, 2.6, 9.4, 11.2, ch=0.08, taper=0.12)
    cyl(r, "rd_hub", "BK_Frame", 0, 0, 7.8, 8.7, 0.60, axis="z", seg=10)
    box(r, "rd_glow", "BK_Glow", -0.35, 0.35, -3.28, -3.22, 6.8, 7.1)
    box(r, "rd_glow2", "BK_Glow", -1.6, 1.6, -1.16, -1.10, 2.3, 2.5)'''

TURRET = '''@piece("defence", "Turret", "automated turret", (600, 1600))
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
    box(r, "tu_glow", "BK_Glow", -0.8, 0.8, -1.66, -1.60, 1.85, 2.10)'''

BUNKER = '''@piece("defence", "Bunker_Module", "squat armoured bunker with firing slit", (700, 1800))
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
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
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
    box(r, "bm_glow2", "BK_Glow", 1.4, 2.6, 4.94, 5.02, 2.1, 2.35)'''

HOWITZER = '''@piece("defence", "Howitzer", "towed artillery piece", (700, 1800))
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
    box(r, "hz_glow", "BK_Glow", -0.5, 0.5, -1.76, -1.70, 2.2, 2.5)'''

for name, blk in (("Radar", RADAR), ("Turret", TURRET), ("Bunker_Module", BUNKER), ("Howitzer", HOWITZER)):
    replace_piece(PATH, name, blk)
    print("rebuilt", name)
print("done")
