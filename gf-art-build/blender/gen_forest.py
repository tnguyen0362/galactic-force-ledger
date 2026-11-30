"""
GALACTIC FORCE - Forest vegetation suite (15 species x up to 4 LODs).
  blender -b --factory-startup --python gen_forest.py -- <out_dir> [Canopy_A ...]
Deterministic: seed = crc32("Veg_Forest_<Role>_<Letter>"), identical across LODs.
Reference terrain: Teton front range - spruce/fir/lodgepole with aspen.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import veg_lib as L
from veg_lib import B, trunk, branch, log_body

BIOME = "Forest"
COLS = [
    ("BARK",    (52, 40, 30),  (104, 84, 64),  "bark"),
    ("BIRCH",   (150, 146, 132), (214, 208, 190), "birch"),
    ("NEEDLE_A", (18, 42, 36),  (56, 100, 74),  "needle"),     # spruce / blue-green
    ("NEEDLE_B", (30, 54, 34),  (92, 124, 60),  "needle"),     # fir / pine, warmer
    ("LEAF_A",  (60, 92, 34),  (160, 176, 66), "leaf"),       # aspen
    ("LEAF_B",  (34, 62, 36),  (92, 128, 58),  "leaf"),       # understory
    ("BERRY",   (66, 26, 40),  (150, 62, 72),  "mass"),
    ("ROCK",    (70, 68, 64),  (138, 134, 126), "rock"),
    ("DUFF",    (44, 34, 24),  (92, 76, 56),   "rock"),
    ("DEAD",    (82, 76, 68),  (170, 162, 148), "bark"),
    ("RINGS",   (138, 110, 74), (208, 178, 130), "rings"),
    ("MOSS",    (32, 56, 26),  (98, 134, 52),  "mass"),
    ("FERN",    (32, 68, 34),  (112, 152, 62), "leaf"),
    ("GRASS",   (64, 86, 36),  (172, 172, 90), "grass"),
    ("LOGSKIN", (80, 70, 50),  (120, 100, 70), "logskin"),
    ("FLOWER",  (96, 70, 100), (210, 190, 120), "mass"),
]
C = {c[0]: i for i, c in enumerate(COLS)}


# ------------------------------------------------------------------ helpers
def conifer(b, H, nt, R0, tr, matA, matB, bare=0.16, lobes=12, droop=0.22, jag=0.28, taper=1.0,
            lean=0.0, th_k=1.9, mid_k=0.55, rbias=None):
    nt_ = b.n(nt, lo=2)
    lob = b.sd(lobes, lo=4)
    top = H * 0.985
    pts, radii = trunk(b, H, tr, tr * 0.18, top, b.sd(8, lo=3), C["BARK"], lean=lean, nrings=max(2, b.n(5, lo=2)))
    dz = H * (0.97 - bare) / max(1, nt_ - 1) if nt_ > 1 else 0
    for i in range(nt_):
        t = i / max(1, nt_ - 1)
        z = H * bare + (H * (0.97 - bare) - H * 0.06) * t
        R = R0 * (1.0 - 0.93 * t ** taper)
        if rbias:
            R *= rbias(t, b)
        h = max(H * 0.05, (H * (0.97 - bare)) / nt_ * th_k) * (0.75 + 0.25 * (1 - t))
        off = Vector((lean * top * (z / top) ** 2, 0, 0))
        h = min(h, H * 0.995 - z)
        b.tier(Vector((off.x, off.y, z)), R, h, lob, C["NEEDLE_A"] if i % 2 == 0 else C["NEEDLE_B"] if matB is None else matB,
               droop=droop, jag=jag, yaw=i * 0.9, under=(b.lod < 3), mid_k=mid_k)
    if matA is not None:
        pass


# ------------------------------------------------------------------ CANOPY
def canopy_a(b, H):          # narrow spruce spire: dense tiers, long, close-set
    conifer(b, H, 15, H * 0.115, H * 0.024, None, None, bare=0.12, lobes=12, droop=0.30, jag=0.30, taper=1.25, th_k=2.1)


def canopy_b(b, H):          # irregular lodgepole: long bare bole, ragged clumpy crown high up, leaning
    lean = 0.07
    top = H * 0.985
    trunk(b, H, H * 0.026, H * 0.006, top, b.sd(7, lo=3), C["BARK"], lean=lean, nrings=max(2, b.n(6, lo=2)), wander=0.02)
    nc = b.n(7, lo=2)
    lob = b.sd(8, lo=4)
    rng = b.rng
    for i in range(nc):
        t = i / max(1, nc - 1)
        z = H * (0.52 + 0.44 * t) + rng.uniform(-0.02, 0.02) * H
        a = i * 2.39 + rng.uniform(-0.4, 0.4)
        r_off = H * 0.055 * (1.0 - t * 0.6) * (1.0 if i % 2 else 0.35)
        c = Vector((lean * top * (z / top) ** 2 + math.cos(a) * r_off, math.sin(a) * r_off, z))
        R = H * 0.115 * (1.0 - 0.72 * t ** 1.3) * rng.uniform(0.75, 1.15) * b.rk
        if b.lod < 3 and r_off > 0.1:
            branch(b, Vector((lean * top * (z / top) ** 2, 0, z - H * 0.02)), c + Vector((0, 0, -H * 0.012)), H * 0.006,
                   H * 0.003, 3, C["BARK"], cap=False)
        b.tier(c, R, H * 0.06, lob, C["NEEDLE_B"] if i % 2 == 0 else C["NEEDLE_A"], droop=0.10, jag=0.42, yaw=a,
               under=(b.lod < 3), mid_k=0.5)
    b.tier(Vector((lean * top, 0, H * 0.93)), H * 0.035, H * 0.07, max(4, lob - 2), C["NEEDLE_B"], droop=0.1, jag=0.3, under=False)


def canopy_c(b, H):          # aspen: pale trunk, narrow ovoid crown of many small drooping leaf plates
    top = H * 0.86
    trunk(b, H, H * 0.020, H * 0.007, top, b.sd(7, lo=3), C["BIRCH"], lean=0.03, nrings=max(2, b.n(5, lo=2)), wander=0.014)
    np_ = b.n(26, lo=3)
    lob = b.sd(8, lo=4)
    rng = b.rng
    z0, z1 = H * 0.40, H * 0.97
    for i in range(np_):
        t = (i + 0.5) / np_                      # 0 bottom .. 1 top
        ang = i * 2.399 + rng.uniform(-0.3, 0.3)
        prof = math.sin(math.pi * min(1.0, 0.12 + 0.88 * t)) ** 0.8      # ovoid, fullest low-mid
        rr = H * 0.17 * prof * (0.45 + 0.55 * (i % 3) / 2.0) * b.ck
        z = z0 + (z1 - z0) * t + rng.uniform(-0.015, 0.015) * H
        c = Vector((math.cos(ang) * rr, math.sin(ang) * rr, z))
        R = H * 0.085 * (0.55 + 0.6 * prof) * rng.uniform(0.85, 1.15) * b.rk
        if b.lod < 3 and rr > H * 0.05 and i % 3 == 0 and z < top:
            branch(b, Vector((0, 0, min(top * 0.97, z - H * 0.02))), c + Vector((0, 0, -H * 0.01)), H * 0.006, H * 0.003, 3, C["BIRCH"], bend=H * 0.012, cap=False)
        b.tier(c, R, R * 0.45, lob, C["LEAF_A"] if i % 3 else C["LEAF_B"], droop=0.30, jag=0.34, yaw=ang, under=(b.lod < 3), mid_k=0.55)


# ------------------------------------------------------------------ MID
def mid_a(b, H):             # young spruce / fir: full, symmetric, wide at base
    conifer(b, H, 10, H * 0.25, H * 0.025, None, None, bare=0.07, lobes=10, droop=0.26, jag=0.30, taper=1.0, th_k=2.0)


def mid_b(b, H):             # slender deciduous sapling-tree: pale thin stem, small airy leaf plates up top
    top = H * 0.74
    trunk(b, H, H * 0.017, H * 0.008, top, b.sd(6, lo=3), C["BIRCH"], lean=0.05, nrings=max(2, b.n(4, lo=2)), wander=0.02)
    npl = b.n(9, lo=2)
    lob = b.sd(7, lo=4)
    rng = b.rng
    for i in range(npl):
        t = i / max(1, npl - 1)
        z = H * (0.44 + 0.54 * t)
        ang = i * 2.1 + rng.uniform(-0.3, 0.3)
        rr = H * 0.10 * (1.0 - 0.6 * t) * (1 if i % 2 else 0.5)
        c = Vector((math.cos(ang) * rr, math.sin(ang) * rr, z))
        R = H * 0.13 * (1.0 - 0.45 * t) * rng.uniform(0.85, 1.1) * b.rk
        b.tier(c, R, R * 0.32, lob, C["LEAF_A"] if i % 2 else C["LEAF_B"], droop=0.08, jag=0.34, yaw=ang, under=(b.lod < 3), mid_k=0.6)


def mid_c(b, H):             # irregular understory conifer: one-sided, lopsided, broken leader, gaps
    lean = 0.14
    top = H * 0.92
    trunk(b, H, H * 0.028, H * 0.010, top, b.sd(7, lo=3), C["BARK"], lean=lean, nrings=max(2, b.n(4, lo=2)), wander=0.025)
    nt = b.n(7, lo=2)
    lob = b.sd(9, lo=4)
    rng = b.rng
    for i in range(nt):
        t = i / max(1, nt - 1)
        z = H * (0.20 + 0.66 * t)
        side = 1.0 if i % 2 == 0 else -0.35
        R = H * 0.26 * (1.0 - 0.8 * t) * rng.uniform(0.7, 1.15) * (1.0 if i % 3 else 0.55) * b.rk
        off = H * 0.07 * side * (1.0 - t)
        c = Vector((lean * top * (z / top) ** 2 + off, off * 0.4, z))
        b.tier(c, R, H * 0.075, lob, C["NEEDLE_A"] if i % 2 else C["NEEDLE_B"], droop=0.30, jag=0.38, yaw=i * 1.3,
               under=(b.lod < 3), mid_k=0.5)
    if b.lod < 3:
        b.tier(Vector((lean * top, 0, H * 0.84)), H * 0.05, H * 0.10, max(4, lob - 3), C["NEEDLE_B"], droop=0.2, jag=0.3, under=False)


# ------------------------------------------------------------------ SCRUB
def lod3_blob(b, H, R, matc):
    b.tier(Vector((0, 0, 0)), R, H * 0.95, 4, matc, droop=0.0, jag=0.1, under=False, mid_k=0.7)


def stems_plates(b, H, nst, npl, spread, matL, matS, Rk=0.30, jag=0.34, lobes=7, flat=0.34, lift=0.0):
    if b.lod >= 3:
        return lod3_blob(b, H, spread * 0.55, matL)
    rng = b.rng
    nst = b.n(nst, lo=2)
    npl = b.n(npl, lo=2)
    lob = b.sd(lobes, lo=4)
    for i in range(nst):
        a = 2 * math.pi * i / nst + rng.uniform(-0.3, 0.3)
        tip = Vector((math.cos(a) * spread * 0.7, math.sin(a) * spread * 0.7, H * rng.uniform(0.55, 0.85)))
        branch(b, Vector((0, 0, 0)), tip, H * 0.035, H * 0.014, 4 if b.lod < 2 else 3, matS, bend=H * 0.06, cap=True)
    for i in range(npl):
        t = (i + 0.5) / npl
        a = i * 2.399 + rng.uniform(-0.4, 0.4)
        rr = spread * 0.55 * (0.35 + 0.65 * math.sqrt(t)) * (1 if i % 2 else 0.6)
        z = H * (0.30 + 0.62 * (1 - abs(2 * t - 1) ** 1.5 * 0.4)) * (0.55 + 0.45 * t) + lift
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        R = H * Rk * rng.uniform(0.85, 1.2) * (1.0 + 0.35 * (1 - t)) * b.rk
        b.tier(c, R, R * flat, lob, matL if i % 3 else C["LEAF_B"], droop=0.14, jag=jag, yaw=a, under=(b.lod < 2), mid_k=0.6)


def scrub_a(b, H):           # rounded leaf shrub (red-osier / serviceberry feel): many stems, layered leaf plates
    stems_plates(b, H, 6, 7, H * 0.55, C["LEAF_B"], C["BARK"], Rk=0.34)


def scrub_b(b, H):           # berry thicket: arching canes with leaf tufts and berry clusters
    if b.lod >= 3:
        return lod3_blob(b, H, H * 0.62, C["LEAF_B"])
    rng = b.rng
    ncane = b.n(6, lo=2)
    for i in range(ncane):
        a = 2 * math.pi * i / ncane + rng.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        p0 = d * H * 0.04
        pm = d * H * 0.30 + Vector((0, 0, H * 0.78))
        p1 = d * H * 0.62 + Vector((0, 0, H * rng.uniform(0.42, 0.7)))
        b.tube([p0, pm, p1], [H * 0.022, H * 0.016, H * 0.009], 3, C["BARK"], cap_top=False)
        if b.lod < 3:
            b.tier(p1, H * 0.20, H * 0.07, b.sd(6, lo=4), C["LEAF_B"] if i % 2 else C["LEAF_A"], droop=0.2, jag=0.3, yaw=a, under=(b.lod < 2))
            if b.lod < 2 and i % 2 == 0:
                b.tier(pm + d * H * 0.07, H * 0.075, H * 0.05, 4, C["BERRY"], droop=0.1, jag=0.1, under=False)
    if b.lod < 3:
        b.tier(Vector((0, 0, H * 0.20)), H * 0.30, H * 0.12, b.sd(8, lo=4), C["LEAF_B"], droop=0.1, jag=0.3, under=(b.lod < 2))


def scrub_c(b, H):           # low spreading mat-shrub (kinnikinnick / juniper feel): wide, flat, low
    if b.lod >= 3:
        return lod3_blob(b, H, H * 0.9, C["LEAF_B"])
    rng = b.rng
    nm = b.n(4, lo=2)
    lob = b.sd(8, lo=4)
    for i in range(nm):
        a = i * 2.399
        rr = H * 0.52 * math.sqrt((i + 0.4) / nm)
        c = Vector((math.cos(a) * rr * 1.25, math.sin(a) * rr, H * (0.14 + 0.10 * rng.random())))
        R = H * 0.42 * rng.uniform(0.85, 1.1) * b.rk
        b.tier(c, R, R * 0.30, lob, C["NEEDLE_B"] if i % 2 else C["LEAF_B"], droop=0.09, jag=0.32, yaw=a, under=(b.lod < 2), mid_k=0.6)
    if b.lod < 2:
        b.tier(Vector((0, 0, H * 0.30)), H * 0.30, H * 0.40, b.sd(7, lo=4), C["LEAF_A"], droop=0.10, jag=0.3, under=False)


# ------------------------------------------------------------------ GROUND
def ground_a(b, H):          # fern tuft
    rng = b.rng
    nf = 2 if b.lod >= 2 else b.n(6, lo=3)
    for i in range(nf):
        a = 2 * math.pi * i / nf + rng.uniform(-0.2, 0.2)
        b.frond(Vector((0, 0, 0)), a, H * rng.uniform(1.0, 1.4), H * 0.75, math.radians(rng.uniform(52, 68)), 0.95,
                C["FERN"], nst=2 if b.lod >= 2 else max(2, b.n(4, lo=2)), sweep=0.4, hang=0.3)


def ground_b(b, H):          # woodland grass + forb tuft
    rng = b.rng
    nb = b.n(15, lo=4)
    for i in range(nb):
        a = rng.uniform(0, 2 * math.pi)
        base = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.0, 0.35) * H
        b.blade(base, a + rng.uniform(-0.5, 0.5), H * rng.uniform(0.8, 1.2), H * 0.16, C["GRASS"], up_deg=rng.uniform(62, 82),
                curl=rng.uniform(0.7, 1.3), segs=2 if b.lod < 2 else 1)


def ground_c(b, H):          # leafy floor: overlapping cupped broad leaves + moss pad (wild-ginger / strawberry feel)
    rng = b.rng
    nl = 2 if b.lod >= 2 else b.n(9, lo=2)
    for i in range(nl):
        a = 2 * math.pi * i / nl + rng.uniform(-0.3, 0.3)
        rr = H * 0.65 * rng.uniform(0.15, 0.9)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.05 + 0.25 * rng.random())))
        b.card_leaf(c, a, H * rng.uniform(0.42, 0.58), C["LEAF_B"] if i % 3 else C["MOSS"], tilt=0.35, sides=5 if b.lod < 2 else 4, cup=0.2)


# ------------------------------------------------------------------ LOGS (long axis X, centered)
def log_a(b, H):             # fallen conifer: mossy top, grey weathered flanks, branch stubs
    sides, N = b.sd(8, lo=4), b.n(8, lo=2)
    rings, cx = log_body(b, 13.0, 0.95, 0.52, sides, N, C["LOGSKIN"], C["RINGS"], bend=0.35, amp=0.07)
    if b.lod < 3:
        ns = b.n(6, lo=2)
        for i in range(ns):
            t = 0.12 + 0.75 * i / max(1, ns - 1)
            x = -6.5 + 13.0 * t
            r = 0.95 + (0.52 - 0.95) * t
            sgn = 1 if i % 2 else -1
            p0 = Vector((x, sgn * r * 0.5, r * 1.55))
            p1 = p0 + Vector((b.rng.uniform(-0.3, 0.3), sgn * 0.5, 0.9 + b.rng.random() * 0.7))
            b.tube([p0, p1], [0.14, 0.05], 3 if b.lod > 0 else 4, C["DEAD"], cap_top=True)


def log_b(b, H):             # bare weathered log: grey, deeply grained, one lifted splintered end
    sides, N = b.sd(8, lo=4), b.n(7, lo=2)
    log_body(b, 11.5, 0.78, 0.66, sides, N, C["DEAD"], C["RINGS"], bend=-0.2, amp=0.10, rise_end=0.45, broken_len=0.9)
    if b.lod < 2:
        for i in range(b.n(3, lo=1)):
            x = -3.0 + i * 2.6 + b.rng.uniform(-0.5, 0.5)
            p0 = Vector((x, 0.1, 1.45))
            b.tube([p0, p0 + Vector((0.2, 0.3, 0.7))], [0.10, 0.03], 3, C["DEAD"], cap_top=True)


def log_c(b, H):             # decaying trunk with exposed root plate; moss + duff
    sides, N = b.sd(9, lo=4), b.n(7, lo=2)
    log_body(b, 10.0, 1.30, 0.62, sides, N, C["LOGSKIN"], C["RINGS"], bend=0.15, amp=0.12, flat_start=False)
    nr = 0 if b.lod >= 3 else b.n(6, lo=3)
    for i in range(nr):
        a = math.pi * 0.5 + (i - (nr - 1) / 2) * (math.pi * 0.9 / max(1, nr - 1)) + b.rng.uniform(-0.1, 0.1)
        p0 = Vector((-5.0, math.cos(a) * 0.5, 1.2 + math.sin(a) * 0.5))
        p1 = Vector((-5.0 - 1.0 - b.rng.random() * 0.9, math.cos(a) * 1.8, 1.2 + math.sin(a) * 1.5 - 0.1))
        p2 = p1 + Vector((-0.6, math.cos(a) * 0.7, -0.7)) if b.lod < 2 else p1 + Vector((-0.2, 0, -0.4))
        b.tube([p0, p1, p2] if b.lod < 2 else [p0, p2], [0.34, 0.2, 0.08] if b.lod < 2 else [0.34, 0.08], 4 if b.lod < 2 else 3,
               C["BARK"], cap_top=True)
    # root-plate disc (soil + roots)
    if b.lod < 3:
        b.tier(Vector((-5.0, 0, 1.2)), 1.6, 0.0, b.sd(8, lo=4), C["DUFF"], droop=0.0, jag=0.25, under=False, mid_k=0.5)


SPECIES = [
    ("Canopy_A", 40, canopy_a, "large_tree"), ("Canopy_B", 36, canopy_b, "large_tree"), ("Canopy_C", 40, canopy_c, "large_tree"),
    ("Mid_A", 16, mid_a, "medium_tree"), ("Mid_B", 18, mid_b, "medium_tree"), ("Mid_C", 14, mid_c, "medium_tree"),
    ("Scrub_A", 4.8, scrub_a, "large_shrub"), ("Scrub_B", 4.4, scrub_b, "large_shrub"), ("Scrub_C", 3.0, scrub_c, "small_shrub"),
    ("Ground_A", 1.6, ground_a, "ground"), ("Ground_B", 1.8, ground_b, "ground"), ("Ground_C", 1.2, ground_c, "ground"),
    ("Log_A", 2.0, log_a, "log"), ("Log_B", 1.6, log_b, "log"), ("Log_C", 3.0, log_c, "log"),
]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = argv[0] if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_forest")
    only = set(argv[1:]) or None
    L.clear_scene()
    img, _ = L.make_palette(BIOME, COLS)
    mat = L.make_material(BIOME, img)
    recs, objs, viol = L.build_suite(BIOME, SPECIES, mat, out, only)
    L.print_report(recs, viol)
    import json
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(recs, f, indent=1)
    img.filepath_raw = os.path.join(out, "Forest_Palette.png")
    img.file_format = "PNG"
    img.save()
    if os.environ.get("GF_REVIEW") == "1":
        import veg_review
        order = [sid for sid, _, _, _ in SPECIES]
        print("REVIEW engine:", veg_review.run(BIOME, objs, out, order))
    if "--keep" in sys.argv:
        return
    sys.exit(2 if viol else 0)


main()
