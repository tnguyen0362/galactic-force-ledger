"""Upgrade Shield_Emitter and Radar; Radar dish becomes a curved 3-plate surface."""
import ast
import re

PATH = "gfkit_v2_def.py"


def replace_piece(path, name, block):
    s = open(path, encoding="utf-8").read()
    m = re.search(r'@piece\("(\w+)", "%s"' % re.escape(name), s)
    assert m, name
    start = m.start()
    nxt = s.find("\n@piece(", start + 10)
    end = nxt + 1 if nxt != -1 else len(s)
    s = s[:start] + block.rstrip() + "\n\n\n" + s[end:]
    open(path, "w", encoding="utf-8").write(s)
    ast.parse(s)


SHIELD = '''@piece("defence", "Shield_Emitter", "shield emitter pylon", (600, 1600))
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
    cbox(r, "se_column", "BK_Frame", -1.05, 1.05, -1.05, 1.05, 2.6, 10.2, ch=0.15, taper=0.05)
    for i in range(3):
        z = 3.6 + i * 2.3
        cbox(r, "se_collar%d" % i, "BK_Frame", -1.22, 1.22, -1.22, 1.22, z, z + 0.42, ch=0.06, taper=0.05)
        for k in range(2):
            box(r, "se_win%d_%d" % (i, k), "BK_Glow", -0.10 + k * 0.0, 0.10, -1.10 - (0.10 if k else 0.0),
                -1.02 - (0.10 if k else 0.0), z + 0.10, z + 0.32)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.78
        rib(r, "se_rib%d" % i, "BK_Frame", math.cos(a) * 1.05 - 0.16, math.cos(a) * 1.05 + 0.16,
            math.sin(a) * 1.05 - 0.16, math.sin(a) * 1.05 + 0.16, 2.9, 8.2, lean=0.35)
    # emitter head: cradle ring + four focusing fins + crystal core
    cbox(r, "se_head", "BK_Frame", -1.7, 1.7, -1.7, 1.7, 10.2, 11.4, ch=0.14, taper=0.20)
    cyl(r, "se_ring", "BK_Frame", 0, 0, 11.4, 11.85, 1.35, axis="z", seg=14)
    cyl(r, "se_ring2", "BK_Frame", 0, 0, 11.85, 12.1, 1.05, axis="z", seg=14)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        rbox(r, "se_fin%d" % i, "BK_Frame", math.cos(a) * 1.05, math.sin(a) * 1.05, 12.6,
             0.34, 0.90, 1.9, rz=math.degrees(a))
    cyl(r, "se_core", "BK_Cyan", 0, 0, 11.5, 13.6, 0.62, axis="z", seg=12, r2=0.26)
    cyl(r, "se_corecap", "BK_Frame", 0, 0, 13.6, 13.9, 0.32, axis="z", seg=10, r2=0.12)
    box(r, "se_conduit", "BK_Frame", 1.05, 1.45, -0.14, 0.14, 2.6, 10.2)
    box(r, "se_glow", "BK_Glow", -0.30, 0.30, -1.12, -1.05, 3.2, 9.4)'''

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
    # dish as three facets: a flat plate reads as a signboard, a faceted dish reads as radar
    for i, (zz, ang, wd, hh) in enumerate(((15.3, -8, 10.4, 3.4), (12.6, -20, 10.4, 4.0), (9.7, -34, 10.2, 3.6))):
        rbox(r, "rd_facet%d" % i, "BK_Panel", 0, 1.15 - i * 0.55, zz, wd, 0.26, hh, rx=ang)
        rbox(r, "rd_fedge%d" % i, "BK_Frame", 0, 1.20 - i * 0.55, zz + hh / 2, wd + 0.16, 0.34, 0.28, rx=ang)
    for k in (-1, 0, 1):
        rbox(r, "rd_rib%d" % (k + 1), "BK_Frame", k * 3.2, 0.95, 12.4, 0.30, 0.9, 7.4, rx=-22)
    rbox(r, "rd_rim", "BK_Frame", 0, 1.55, 16.9, 10.7, 0.36, 0.40, rx=-8)
    rbox(r, "rd_spine", "BK_Frame", 0, 1.05, 12.4, 0.34, 0.9, 8.4, rx=-22)
    rbox(r, "rd_feed", "BK_Frame", 0, -2.5, 13.2, 0.24, 3.6, 0.24, rx=-18)
    o = cyl(r, "rd_horn", "BK_Frame", 0, 0, -0.34, 0.34, 0.36, axis="y", seg=8)
    o.location = (0, -4.2, 15.4)
    o.rotation_euler = (math.radians(-18), 0, 0)
    cbox(r, "rd_counter", "BK_Frame", -0.9, 0.9, 1.7, 2.9, 9.6, 11.4, ch=0.08, taper=0.12)
    cyl(r, "rd_hub", "BK_Frame", 0, 0, 7.8, 8.7, 0.60, axis="z", seg=10)
    box(r, "rd_glow", "BK_Glow", -0.35, 0.35, -3.28, -3.22, 6.8, 7.1)
    box(r, "rd_glow2", "BK_Glow", -1.6, 1.6, -1.16, -1.10, 2.3, 2.5)'''

for name, blk in (("Shield_Emitter", SHIELD), ("Radar", RADAR)):
    replace_piece(PATH, name, blk)
    print("rebuilt", name)
