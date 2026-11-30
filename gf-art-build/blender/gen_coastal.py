"""GALACTIC FORCE - Coastal suite (9): Canopy x3 (shore pine, wind-flagged spruce, asymmetric conifer), Scrub x2, Ground x2, Rock x2.
  blender -b --factory-startup --python gen_coastal.py -- <abs_out_dir> [Canopy_A ...]
Reference: Pacific Northwest / Oregon dunes - shore pine, Sitka spruce flagged by wind, European beachgrass, salal / salt shrub, sea stacks."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import veg_lib as L
from veg_lib import trunk, branch, slab, fit

BIOME = "Coastal"
COLS = [
    ("BARK",     (56, 46, 40),  (118, 100, 86), "bark"),
    ("NEEDLE_A", (32, 62, 54),  (88, 124, 104), "needle"),    # Sitka spruce, blue-green
    ("NEEDLE_B", (54, 74, 46),  (132, 152, 92), "needle"),
    ("SHOREPINE", (62, 84, 40), (154, 170, 84), "needle"),    # yellow-green shore pine
    ("DUNEGRASS", (110, 120, 70), (206, 208, 138), "grass"),  # pale straw-green beachgrass
    ("SALT",     (70, 96, 78),  (150, 176, 140), "leaf"),     # grey-green salt shrub
    ("SUCC",     (74, 104, 60), (170, 150, 100), "mass"),     # succulent pads
    ("DRIFT",    (110, 100, 88), (218, 208, 190), "bark"),    # driftwood
    ("SAND",     (170, 150, 112), (230, 214, 172), "rock"),
    ("ROCK_A",   (84, 88, 92),  (168, 172, 172), "rock"),     # grey granite
    ("ROCK_B",   (48, 50, 56),  (112, 114, 122), "rock"),     # dark basalt
    ("ROCK_C",   (128, 124, 114), (206, 200, 184), "rock"),   # pale sedimentary
    ("BARNACLE", (132, 140, 120), (214, 214, 184), "mass"),
    ("GRASS_G",  (62, 92, 52),  (140, 170, 84), "grass"),
    ("FLOWER",   (170, 70, 70), (240, 170, 140), "mass"),
    ("DEAD",     (88, 82, 76),  (196, 188, 174), "bark"),
]
C = {c[0]: i for i, c in enumerate(COLS)}


def _dome(b, H, rad, mat, z0=0.0, h=0.95):
    b.tier(Vector((0, 0, z0)), H * rad, H * h, 4, C[mat], droop=0.0, jag=0.1, under=False, mid_k=0.7)


# ------------------------------------------------------------------ CANOPY
def canopy_a(b, H):          # shore pine: contorted bent trunk, 4-5 broad ragged foliage pads, rounded irregular crown
    rng = b.rng
    top = H * 0.85
    trunk(b, H, H * 0.07, H * 0.028, top, b.sd(7, lo=3), C["BARK"], lean=0.30, nrings=max(2, b.n(5, lo=2)), wander=0.09, flare=0.4)
    if b.lod >= 3:
        return b.tier(Vector((0.25 * top, 0, top * 0.85)), H * 0.30, H * 0.30, 4, C["SHOREPINE"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    n_ = b.n(7, lo=2)
    for i in range(n_):
        t = (i + 0.5) / n_
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        z = top * (0.45 + 0.55 * t)
        base_x = 0.30 * top * (z / top) ** 2
        rr = H * 0.20 * (1.0 - 0.4 * t) * (0.5 + 0.5 * (i % 2)) * b.ck
        c = Vector((base_x + math.cos(a) * rr + H * 0.06, math.sin(a) * rr, z))
        R = H * 0.22 * (1.0 - 0.3 * t) * rng.uniform(0.85, 1.15) * b.rk
        b.tier(c, R, R * 0.45, b.sd(8, lo=4), C["SHOREPINE"] if i % 2 else C["NEEDLE_B"], droop=0.22, jag=0.42, yaw=a, under=(b.lod < 3), mid_k=0.55)


def canopy_b(b, H):          # wind-flagged spruce: tall, foliage swept hard to the lee side, windward bare, leader leaning
    nt_ = b.n(11, lo=2)
    lob = b.sd(10, lo=4)
    top = H * 0.985
    lean = 0.14
    trunk(b, H, H * 0.045, H * 0.008, top, b.sd(7, lo=3), C["BARK"], lean=lean, nrings=max(2, b.n(5, lo=2)), wander=0.02)
    for i in range(nt_):
        t = i / max(1, nt_ - 1)
        z = H * 0.18 + (H * 0.97 - H * 0.18 - H * 0.05) * t
        R = H * 0.20 * (1.0 - 0.9 * t ** 1.05) * b.rk
        h = max(H * 0.04, H * 0.79 / nt_ * 1.8) * (0.8 + 0.2 * (1 - t))
        h = min(h, H * 0.995 - z)
        off = lean * top * (z / top) ** 2 + 0.95 * R
        b.tier(Vector((off, 0, z)), R, h, lob, C["NEEDLE_A"] if i % 2 == 0 else C["NEEDLE_B"], droop=0.10, jag=0.40, yaw=i * 0.9, under=(b.lod < 3), mid_k=0.5)


def canopy_c(b, H):          # asymmetric coastal conifer: lopsided, heavy limbs one side, thin gaps, salt-burned dead top
    rng = b.rng
    top = H * 0.92
    trunk(b, H, H * 0.05, H * 0.012, top, b.sd(7, lo=3), C["BARK"], lean=-0.10, nrings=max(2, b.n(5, lo=2)), wander=0.035, flare=0.3)
    n_ = b.n(8, lo=2)
    lob = b.sd(9, lo=4)
    for i in range(n_):
        t = i / max(1, n_ - 1)
        z = H * (0.22 + 0.62 * t)
        side = 1.0 if i % 3 else -0.35                     # most limbs on the +Y side
        R = H * 0.19 * (1.0 - 0.8 * t ** 1.1) * rng.uniform(0.8, 1.1) * b.rk
        c = Vector((-0.10 * top * (z / top) ** 2 * 0.0, side * R * 0.8, z))
        if b.lod < 3 and abs(side) < 1.0:
            R *= 0.7
        b.tier(c, R, max(H * 0.04, R * 0.5), lob, C["NEEDLE_A"] if i % 2 else C["NEEDLE_B"], droop=0.30, jag=0.42, yaw=i * 1.1, under=(b.lod < 3), mid_k=0.55)


# ------------------------------------------------------------------ SCRUB
def scrub_a(b, H):           # dune grass clump (beachgrass): stiff upright blades radiating from a crown
    rng = b.rng
    nb = fit(b, 24, 2, "grass")
    for i in range(nb):
        a = 2 * math.pi * i / nb + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0, 0.14) * H
        b.blade(Vector((math.cos(a) * r, math.sin(a) * r, 0)), a, H * rng.uniform(0.6, 1.1), H * 0.20 * b.rk ** 0.6, C["DUNEGRASS"], up_deg=rng.uniform(60, 80), curl=rng.uniform(0.5, 1.1), segs=1)


def scrub_b(b, H):           # salt shrub: low, wide, grey-green mound of overlapping plates (salal / saltbush feel)
    rng = b.rng
    if b.lod >= 3:
        return _dome(b, H, 0.8, "SALT")
    n_ = b.n(8, lo=2)
    for i in range(n_):
        t = (i + 0.5) / n_
        a = i * 2.399
        rr = H * 0.65 * math.sqrt(t) * b.ck
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.22 + 0.4 * (1 - t) ** 1.2)))
        b.tier(c, H * 0.34 * b.rk * rng.uniform(0.9, 1.15), H * 0.13, b.sd(7, lo=4), C["SALT"] if i % 2 else C["GRASS_G"], droop=0.18, jag=0.34, yaw=a, under=(b.lod < 2), mid_k=0.55)


# ------------------------------------------------------------------ GROUND
def ground_a(b, H):          # beach strand: flat succulent pads + a sliver of driftwood and sand-grass sprigs
    rng = b.rng
    n_ = fit(b, 6, 18, "ground")
    for i in range(n_):
        a = i * 2.399
        rr = H * 1.8 * math.sqrt((i + 0.4) / n_)
        slab(b, Vector((math.cos(a) * rr, math.sin(a) * rr, 0)), H * rng.uniform(0.9, 1.4) * b.rk ** 0.5, H * 0.3, 6,
             [C["SUCC"], C["SAND"], C["BARNACLE"]][i % 3], taper=0.7, jit=0.3)


def ground_b(b, H):          # low coastal grass: short, dense, windswept (all blades lean one way)
    rng = b.rng
    nb = fit(b, 24, 4, "ground")
    for i in range(nb):
        a = rng.uniform(-0.5, 0.5) + 0.4 * (i % 2)
        r = rng.uniform(0, 0.4) * H
        pa = rng.uniform(0, 6.28)
        b.blade(Vector((math.cos(pa) * r, math.sin(pa) * r, 0)), a, H * rng.uniform(0.6, 1.1), H * 0.24 * b.rk ** 0.6, C["GRASS_G"] if i % 3 else C["DUNEGRASS"], up_deg=rng.uniform(50, 70), curl=rng.uniform(0.5, 1.0), segs=1)


# ------------------------------------------------------------------ ROCK
def rock_a(b, H):            # rounded shoreline boulder: smooth wave-worn mass, flat-bottomed, barnacle crest
    rng = b.rng
    sub = [3, 2, 1, 0][b.lod]
    b.blob(Vector((0, 0, H * 0.10)), H * 0.62, H * 0.52, H * 0.42, C["ROCK_A"], sub=sub, jag=0.10, smooth=True, yaw=rng.uniform(0, 6.28), keep_under=False)
    if b.lod == 0:
        b.blob(Vector((H * 0.18, H * 0.05, H * 0.46)), H * 0.28, H * 0.24, H * 0.12, C["BARNACLE"], sub=1, jag=0.2, smooth=False, keep_under=False)
    b.deform(lambda p: Vector((p.x, p.y, max(p.z, 0.0))))
    # tide-line banding: dark wet base, grey mid, pale dry crown
    for fc in b.bm.faces:
        if fc.material_index == C["ROCK_A"]:
            zc = fc.calc_center_median().z / H
            fc.material_index = C["ROCK_B"] if zc < 0.12 else C["ROCK_C"] if zc > 0.50 else C["ROCK_A"]


def rock_b(b, H):            # fractured coastal rock: faceted dark blocks, flat-shaded
    rng = b.rng
    if b.lod >= 3:
        return slab(b, Vector((0, 0, 0)), H * 0.55, H * 0.45, 4, C["ROCK_B"], taper=0.45, jit=0.2, aspect=0.8)
    specs = [(Vector((0, 0, H * 0.12)), 0.58, 0.46, 0.38, "ROCK_B", 0.36), (Vector((H * 0.45, H * 0.2, H * 0.06)), 0.32, 0.26, 0.22, "ROCK_C", 0.32), (Vector((-H * 0.42, -H * 0.22, H * 0.05)), 0.28, 0.24, 0.18, "ROCK_A", 0.34)]
    use = [(specs[0], 2), (specs[1], 2), (specs[2], 1)] if b.lod == 0 else [(specs[0], 2 if b.lod == 1 else 1)]
    for (c, rx, ry, rz, m, jg), sub in use:
        b.blob(c, H * rx, H * ry, H * rz, C[m], sub=sub, jag=jg, smooth=False, yaw=rng.uniform(0, 6.28), keep_under=False)
    b.deform(lambda p: Vector((p.x, p.y, max(p.z, 0.0))))


SPECIES = [
    ("Canopy_A", 16, canopy_a, "medium_tree"), ("Canopy_B", 30, canopy_b, "large_tree"), ("Canopy_C", 22, canopy_c, "medium_tree"),
    ("Scrub_A", 3.0, scrub_a, "grass"), ("Scrub_B", 2.4, scrub_b, "large_shrub"),
    ("Ground_A", 0.6, ground_a, "ground"), ("Ground_B", 1.0, ground_b, "ground"),
    ("Rock_A", 7.0, rock_a, "big_rock"), ("Rock_B", 5.0, rock_b, "rock"),
]

if __name__ == "__main__":
    L.run_main(BIOME, COLS, SPECIES, weights={"Canopy": 14, "Scrub": 70, "Ground": 80, "Rock": 14})
