"""Polish pass on the most-repeated props: crates, sandbags, rubble, debris wall."""
import ast
import re


def replace_piece(path, name, block):
    s = open(path, encoding="utf-8").read()
    m = re.search(r'@piece\("(\w+)", "%s"' % re.escape(name), s)
    assert m, (path, name)
    start = m.start()
    nxt = s.find("\n@piece(", start + 10)
    end = nxt + 1 if nxt != -1 else len(s)
    s = s[:start] + block.rstrip() + "\n\n\n" + s[end:]
    open(path, "w", encoding="utf-8").write(s)
    ast.parse(s)


CRATE = '''@piece("defence", "Crate_Single", "single supply crate", (120, 400))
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
    box(r, "cs_hinge", "BK_Frame", -1.5, -0.9, -1.70, -1.62, 2.30, 2.44)'''

CRATES = '''@piece("utility", "Crates", "stacked supply crates", (250, 800))
def _(r):
    def crate(nm, cx, cy, cz, s, h):
        cbox(r, nm, "BK_Navy", cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, cz, cz + h, ch=0.08)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cbox(r, nm + "_p%d%d" % (sx, sy), "BK_Frame", cx + sx * s / 2 - sx * s * 0.09,
                     cx + sx * s / 2, cy + sy * s / 2 - sy * s * 0.09, cy + sy * s / 2,
                     cz, cz + h, ch=0.04)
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
    box(r, "cr_pal", "BK_Soil", -4.0, 4.0, -2.8, 2.8, 0, 0.20)'''

AMMO = '''@piece("defence", "Ammo_Stack", "stacked ammo crates", (150, 600))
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
    box(r, "am_pal", "BK_Soil", -3.0, 3.0, -1.8, 1.8, 0, 0.16)'''

SANDBAGS = '''@piece("defence", "Sandbags_Line", "straight sandbag stack", (200, 700))
def _(r):
    rows = ((0.0, 6, 0.0), (0.50, 5, 0.88), (1.00, 6, 0.0))
    for ri, (z, n, off) in enumerate(rows):
        for i in range(n):
            rr = _rng(400 + ri * 11 + i)
            span = W - 1.1
            x = -span / 2 + span * (i + 0.5) / n + (off - 0.44 if n == 5 else 0)
            # layered bag: a squat tapered cushion, not a cube
            cbox(r, "sb_%d_%d" % (ri, i), "BK_Soil", x - 0.86 - rr() * 0.10, x + 0.86 + rr() * 0.10,
                 -0.52, 0.52, z + 0.04, z + 0.46, ch=0.20, taper=0.10)
            cbox(r, "sb_cap%d_%d" % (ri, i), "BK_Soil", x - 0.70, x + 0.70, -0.40, 0.40,
                 z + 0.40, z + 0.54, ch=0.16, taper=0.12)
    box(r, "sb_base", "BK_Soil", -W / 2, W / 2, -0.60, 0.60, 0, 0.10)'''

SANDBAG_CORNER = '''@piece("defence", "Sandbag_Corner", "L corner of sandbags", (200, 700))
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
                 z + 0.04, z + 0.46, ch=0.19, taper=0.10)'''

RUBBLE_SMALL = '''@piece("rubble", "Rubble_Small", "small debris pile", (100, 500))
def _(r):
    rubble(r, "rs", 0, 0, n=7, spread=4.2, base=0, seed=211, big=0.9)
    for i in range(4):
        rr = _rng(213 + i)
        # dark structural chunks mix with pale concrete so the pile reads as debris, not gravel
        cbox(r, "rs_slab%d" % i, "BK_Frame" if i % 2 else "BK_Panel",
             (rr() - 0.5) * 3.2 - 0.7, (rr() - 0.5) * 3.2 + 0.7,
             (rr() - 0.5) * 3.0 - 0.5, (rr() - 0.5) * 3.0 + 0.5,
             0.10 + i * 0.12, 0.42 + i * 0.14, ch=0.05)
    rebar(r, "rs", 0, 0, 0.30, n=3, span=2.6, length=1.2, seed=217)'''

RUBBLE_LARGE = '''@piece("rubble", "Rubble_Large", "collapse pile with rebar", (200, 900))
def _(r):
    rubble(r, "rl", 0, 0, n=13, spread=9.0, base=0, seed=223, big=1.5)
    for i in range(6):
        rr = _rng(227 + i)
        cbox(r, "rl_slab%d" % i, "BK_Frame" if i % 2 else "BK_Panel",
             (rr() - 0.5) * 7.0 - 1.2, (rr() - 0.5) * 7.0 + 1.2,
             (rr() - 0.5) * 6.0 - 0.9, (rr() - 0.5) * 6.0 + 0.9,
             0.30 + rr() * 0.9, 0.95 + rr() * 1.3, ch=0.06)
    rebar(r, "rl", 0, 0, 0.5, n=7, span=7.0, length=2.0, seed=229)
    box(r, "rl_glow", "BK_Glow", -0.4, 0.4, -5.0, -4.8, 0.2, 0.5)'''

DEBRIS_WALL = '''@piece("rubble", "Debris_Wall", "toppled wall slab on rubble", (200, 900))
def _(r):
    # slab lying face-up with its ribs exposed, so it reads as a wall section, not a plate
    rbox(r, "dw_slab", "BK_Panel", 0, 0, 0.95, W - 1.2, 0.62, 4.2, rx=78, rz=5)
    for i in range(4):
        rbox(r, "dw_rib%d" % i, "BK_Frame", -W / 2 + 1.6 + i * 3.2, 0.10, 1.34,
             0.34, 0.34, 3.9, rx=78, rz=5)
    for i in range(3):
        rr = _rng(233 + i)
        cbox(r, "dw_chunk%d" % i, "BK_Frame", (rr() - 0.5) * 8.0 - 0.8, (rr() - 0.5) * 4.0 - 0.6,
             (rr() - 0.5) * 3.4 - 0.5, (rr() - 0.5) * 3.4 + 0.5, 0.06, 0.55, ch=0.05)
    rubble(r, "dw", 0, 0, n=9, spread=9.0, base=0, seed=239, big=1.2)
    rebar(r, "dw", 1.5, 0, 0.40, n=5, span=5.0, length=1.7, seed=241)'''

JOBS = [
    ("gfkit_v2_def.py", "Crate_Single", CRATE),
    ("gfkit_v2_def.py", "Ammo_Stack", AMMO),
    ("gfkit_v2_util.py", "Crates", CRATES),
    ("gfkit_v2_def.py", "Sandbags_Line", SANDBAGS),
    ("gfkit_v2_def.py", "Sandbag_Corner", SANDBAG_CORNER),
    ("gfkit_v2_circ.py", "Rubble_Small", RUBBLE_SMALL),
    ("gfkit_v2_circ.py", "Rubble_Large", RUBBLE_LARGE),
    ("gfkit_v2_circ.py", "Debris_Wall", DEBRIS_WALL),
]

for path, name, blk in JOBS:
    replace_piece(path, name, blk)
    print("polished", name)
