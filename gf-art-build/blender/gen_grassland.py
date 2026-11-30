"""GALACTIC FORCE - Grassland suite (8): Mid x2, Scrub x3 (bunchgrass), Ground x3. No Canopy by design.
  blender -b --factory-startup --python gen_grassland.py -- <abs_out_dir> [Scrub_A ...]
Reference: Nebraska Sandhills / Valles Caldera - little bluestem, needlegrass, prairie forbs, lone cottonwoods."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import veg_lib as L
from veg_lib import trunk, branch, fit

BIOME = "Grassland"
COLS = [
    ("BARK",   (62, 52, 42),  (126, 110, 90), "bark"),
    ("LEAF_A", (70, 98, 40),  (170, 184, 78), "leaf"),      # cottonwood
    ("LEAF_B", (54, 82, 44),  (130, 156, 76), "leaf"),      # shrub
    ("GRASS_G", (70, 96, 48), (160, 176, 84), "grass"),     # green meadow grass
    ("GRASS_D", (112, 98, 52), (214, 190, 112), "grass"),   # cured gold
    ("GRASS_B", (66, 92, 78), (150, 170, 138), "grass"),    # little bluestem blue-green
    ("SEED",   (120, 88, 52), (206, 168, 104), "mass"),
    ("FL_Y",   (150, 118, 30), (240, 206, 70), "mass"),
    ("FL_P",   (84, 52, 110), (170, 128, 190), "mass"),
    ("FL_W",   (176, 172, 150), (240, 236, 220), "mass"),
    ("DUFF",   (70, 58, 40),  (130, 110, 76), "rock"),
]
C = {c[0]: i for i, c in enumerate(COLS)}


def tuft(b, H, n, mats, per, cat, spread=0.30, w=0.16, segs=2, up=(66, 86), curl=(0.6, 1.3), lenj=(0.65, 1.15)):
    rng = b.rng
    nb = fit(b, n, per, cat)
    for i in range(nb):
        a = 2 * math.pi * i / nb + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0, spread) * H
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        b.blade(base, a + rng.uniform(-0.4, 0.4), H * rng.uniform(*lenj), H * w * b.rk ** 0.6, C[mats[i % len(mats)]],
                up_deg=rng.uniform(*up), curl=rng.uniform(*curl), segs=segs)


def scrub_a(b, H):   # dense upright bunchgrass, spiky, mixed green/blue
    tuft(b, H, 32, ["GRASS_B", "GRASS_G"], 2, "grass", spread=0.16, w=0.22, segs=1, up=(74, 86), curl=(0.2, 0.5), lenj=(0.6, 1.1))


def scrub_b(b, H):   # arched fountain bunch: long curving cured blades
    tuft(b, H, 10, ["GRASS_D", "GRASS_G", "GRASS_D"], 6, "grass", spread=0.10, w=0.17, segs=2, up=(60, 74), curl=(1.0, 1.6), lenj=(0.8, 1.15))


def scrub_c(b, H):   # seed-head bunch: short blades + tall stalks topped by seed heads
    rng = b.rng
    nst = fit(b, 5, 6, "grass", lo=1)
    for i in range(nst):
        a = 2 * math.pi * i / nst + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.0, 0.12) * H
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        L_ = H * rng.uniform(0.8, 1.0)
        b.blade(base, a, L_, H * 0.045, C["GRASS_D"], up_deg=80, curl=0.35, segs=1)
        tip = base + Vector((math.cos(a) * L_ * 0.12, math.sin(a) * L_ * 0.12, L_ * 0.98))
        sd = Vector((-math.sin(a), math.cos(a), 0)) * H * 0.035
        up = Vector((0, 0, H * 0.20))
        b.dface([b.V(tip - sd, 0.2, 0.3), b.V(tip + sd, 0.8, 0.3), b.V(tip + sd * 0.7 + up, 0.7, 0.9), b.V(tip - sd * 0.7 + up, 0.3, 0.9)], C["SEED"])
    used = nst * 6
    rest = max(0, min(b.n(16, lo=0), (L.BUDGET["grass"][b.lod] - used) // 2))
    for i in range(rest):
        a = 2 * math.pi * i / max(1, rest) + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0, 0.14) * H
        b.blade(Vector((math.cos(a) * r, math.sin(a) * r, 0)), a, H * rng.uniform(0.5, 0.8), H * 0.18, C["GRASS_B"], up_deg=rng.uniform(66, 82), curl=0.5, segs=1)


def ground_a(b, H):  # meadow grass: soft, slightly arched green
    tuft(b, H, 15, ["GRASS_G", "GRASS_G", "GRASS_D"], 6, "ground", spread=0.45, w=0.20, segs=2, up=(58, 78), curl=(0.8, 1.3))


def ground_b(b, H):  # short prairie grass: low, dense, many tiny blades
    tuft(b, H, 40, ["GRASS_D", "GRASS_G", "GRASS_B"], 2, "ground", spread=0.45, w=0.30, segs=1, up=(50, 74), curl=(0.2, 0.5), lenj=(0.5, 1.0))


def ground_c(b, H):  # wildflower cluster: stems + 4-petal heads
    rng = b.rng
    fl = [C["FL_Y"], C["FL_P"], C["FL_W"], C["FL_Y"], C["FL_P"]]
    nf = fit(b, 5, 14, "flower")
    for i in range(nf):
        a = 2 * math.pi * i / nf + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.1, 0.4) * H
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        hgt = H * rng.uniform(0.7, 1.0)
        b.blade(base, a, hgt, H * 0.06, C["GRASS_G"], up_deg=84, curl=0.15, segs=1)
        tip = base + Vector((math.cos(a) * hgt * 0.06, math.sin(a) * hgt * 0.06, hgt))
        b.tier(tip, H * 0.20 * b.rk ** 0.5, H * 0.08, 4, fl[i % 5], droop=0.2, jag=0.3, under=False, mid_k=0.5)


def mid_a(b, H):     # lone cottonwood: stout trunk, broad open ovoid crown of leaf plates
    top = H * 0.60
    trunk(b, H, H * 0.045, H * 0.018, top, b.sd(7, lo=3), C["BARK"], lean=0.04, nrings=max(2, b.n(4, lo=2)), wander=0.02, flare=0.3)
    rng = b.rng
    np_ = 2 if b.lod >= 3 else b.n(18, lo=3)
    lob = b.sd(8, lo=4)
    for i in range(np_):
        t = (i + 0.5) / np_
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        prof = math.sin(math.pi * (0.1 + 0.8 * t)) ** 0.7
        rr = H * 0.34 * prof * (0.4 + 0.6 * ((i % 3) / 2.0)) * b.ck
        z = H * (0.46 + 0.52 * t) + rng.uniform(-0.02, 0.02) * H
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        R = H * 0.16 * (0.6 + 0.5 * prof) * rng.uniform(0.85, 1.15) * b.rk
        if b.lod < 3 and rr > H * 0.08 and i % 3 == 0:
            branch(b, Vector((0, 0, min(top * 0.95, z - H * 0.05))), c + Vector((0, 0, -H * 0.02)), H * 0.014, H * 0.006, 3, C["BARK"], bend=H * 0.03, cap=False)
        b.tier(c, R, R * 0.42, lob, C["LEAF_A"] if i % 3 else C["LEAF_B"], droop=0.28, jag=0.34, yaw=a, under=(b.lod < 3), mid_k=0.55)


def mid_b(b, H):     # low shrub thicket: many stems, broad overlapping low plates
    rng = b.rng
    ns = 2 if b.lod >= 2 else b.n(9, lo=2)
    np_ = b.n(10, lo=2)
    lob = b.sd(7, lo=4)
    if b.lod >= 3:
        b.tier(Vector((0, 0, 0)), H * 0.55, H * 0.9, 4, C["LEAF_B"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
        return
    for i in range(ns):
        a = 2 * math.pi * i / ns + rng.uniform(-0.3, 0.3)
        tip = Vector((math.cos(a) * H * 0.45, math.sin(a) * H * 0.45, H * rng.uniform(0.5, 0.8)))
        branch(b, Vector((0, 0, 0)), tip, H * 0.03, H * 0.012, 3, C["BARK"], bend=H * 0.05)
    for i in range(np_):
        t = (i + 0.5) / np_
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        rr = H * 0.50 * math.sqrt(t) * b.ck
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.30 + 0.45 * rng.random())))
        R = H * 0.30 * rng.uniform(0.85, 1.2) * b.rk
        b.tier(c, R, R * 0.4, lob, C["LEAF_B"] if i % 2 else C["LEAF_A"], droop=0.14, jag=0.34, yaw=a, under=(b.lod < 2), mid_k=0.6)


SPECIES = [
    ("Mid_A", 14, mid_a, "medium_tree"), ("Mid_B", 7, mid_b, "small_tree"),
    ("Scrub_A", 3.2, scrub_a, "grass"), ("Scrub_B", 3.4, scrub_b, "grass"), ("Scrub_C", 3.6, scrub_c, "grass"),
    ("Ground_A", 1.4, ground_a, "ground"), ("Ground_B", 0.9, ground_b, "ground"), ("Ground_C", 1.3, ground_c, "flower"),
]

if __name__ == "__main__":
    L.run_main(BIOME, COLS, SPECIES, weights={"Mid": 8, "Scrub": 120, "Ground": 220})
