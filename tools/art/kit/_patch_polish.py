"""Final polish: radar dish reads as a dish, shield emitter reads as an emitter."""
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
    box(r, "rd_glow2", "BK_Glow", -1.6, 1.6, -1.16, -1.10, 2.3, 2.5)'''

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
    box(r, "se_glow", "BK_Glow", -0.26, 0.26, -1.10, -1.05, 3.2, 8.8)'''

for name, blk in (("Radar", RADAR), ("Shield_Emitter", SHIELD)):
    replace_piece(PATH, name, blk)
    print("polished", name)
