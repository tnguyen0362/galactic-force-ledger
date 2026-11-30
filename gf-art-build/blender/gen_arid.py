"""GALACTIC FORCE - Arid suite: 14 base species + 3 Arid-Dune supplements (Scrub_D/E/F, same biome id 'Arid').
  Canopy x3, Mid x2, Scrub x6 (A-C base, D-F dune variants), Ground x3, Log x1, Rock x2  = 17
  blender -b --factory-startup --python gen_arid.py -- <abs_out_dir> [Scrub_D ...]
Reference: Great Basin / Colorado Plateau pinyon-juniper woodland, sagebrush steppe, Mesquite Flat dunes."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import veg_lib as L
from veg_lib import trunk, branch, fork, slab, log_body, fit

BIOME = "Arid"
COLS = [
    ("BARK",    (58, 46, 38),  (122, 102, 86), "bark"),       # shaggy juniper / mesquite bark
    ("JUNIPER", (40, 66, 56),  (110, 138, 112), "needle"),    # blue-grey scale foliage
    ("PINYON",  (44, 62, 38),  (112, 132, 72), "needle"),
    ("SAGE",    (84, 100, 84), (176, 188, 160), "leaf"),      # silvery sage
    ("SALT",    (98, 112, 82), (190, 196, 150), "leaf"),      # pale saltbush
    ("DROUGHT", (92, 86, 50),  (176, 160, 92), "leaf"),       # olive-tan stressed leaf
    ("DEAD",    (96, 90, 82),  (206, 198, 182), "bark"),      # bleached wood
    ("RINGS",   (150, 128, 96), (214, 192, 152), "rings"),
    ("SAND_A",  (132, 96, 62), (214, 170, 116), "rock"),      # sandstone band 1
    ("SAND_B",  (110, 66, 46), (186, 120, 84), "rock"),       # rusty band
    ("SAND_C",  (150, 130, 104), (224, 206, 176), "rock"),    # pale band
    ("GRASS_D", (112, 96, 56), (212, 188, 112), "grass"),
    ("YUCCA",   (58, 84, 56),  (150, 174, 100), "grass"),
    ("LICHEN",  (96, 106, 78), (190, 190, 140), "mass"),
    ("FLOWER",  (150, 90, 40), (236, 176, 70), "mass"),
    ("LOGSKIN", (96, 90, 82),  (206, 198, 182), "bark"),
]
C = {c[0]: i for i, c in enumerate(COLS)}


def plate(b, c, R, mat, lobes, flat=0.4, droop=0.18, jag=0.32, under=True, mid_k=0.58):
    b.tier(c, R, R * flat, b.sd(lobes, lo=4), mat, droop=droop, jag=jag, yaw=b.rng.uniform(0, 6.28), under=(under and b.lod < 3), mid_k=mid_k)


# ------------------------------------------------------------------ CANOPY
def canopy_a(b, H):          # twisted juniper: heavy writhing trunk, 4 contorted limbs ending in foliage pads
    rng = b.rng
    top = H * 0.55
    trunk(b, H, H * 0.075, H * 0.030, top, b.sd(8, lo=3), C["BARK"], lean=0.22, nrings=max(2, b.n(6, lo=2)), wander=0.07, bulge=0.12, flare=0.5)
    nl = b.n(5, lo=2)
    for i in range(nl):
        a = i * 2.399 + 0.4
        t = (i + 0.5) / nl
        zs = top * (0.55 + 0.45 * t)
        s0 = Vector((0.22 * top * (zs / top) ** 2, 0, zs))
        d = Vector((math.cos(a), math.sin(a), 0.5 + 0.5 * t))
        p1 = s0 + d.normalized() * H * (0.30 + 0.08 * (1 - t))
        pm = (s0 + p1) * 0.5 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.6)) * H * 0.06
        if b.lod < 3:
            b.tube([s0, pm, p1], [H * 0.03, H * 0.022, H * 0.012], 4 if b.lod == 0 else 3, C["BARK"], cap_top=True, wob=0.1)
        plate(b, p1 - Vector((0, 0, H * 0.02)), H * 0.19 * b.rk, C["JUNIPER"] if i % 2 == 0 else C["PINYON"], 9, flat=0.55, droop=0.35)
    plate(b, Vector((0.22 * top, 0, top)), H * 0.17 * b.rk, C["JUNIPER"], 8, flat=0.7, droop=0.2)


def canopy_b(b, H):          # pinyon: short stout bole, dense rounded dome of stacked foliage clouds
    rng = b.rng
    top = H * 0.30
    trunk(b, H, H * 0.07, H * 0.045, top, b.sd(8, lo=3), C["BARK"], lean=0.04, nrings=max(2, b.n(4, lo=2)), wander=0.03, flare=0.4)
    n_ = b.n(16, lo=2)
    for i in range(n_):
        t = (i + 0.5) / n_
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        prof = math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.7
        rr = H * 0.30 * prof * (0.3 + 0.7 * ((i % 3) / 2.0)) * b.ck
        z = H * (0.30 + 0.62 * t)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        R = H * 0.19 * (0.55 + 0.6 * prof) * rng.uniform(0.9, 1.15) * b.rk
        plate(b, c, R, C["PINYON"] if i % 3 else C["JUNIPER"], 8, flat=0.45, droop=0.3)


def canopy_c(b, H):          # drought tree: forked skeleton, mostly bare, foliage clinging to one side
    rng = b.rng
    depth = [3, 2, 1, 1][b.lod]
    tr = H * 0.34
    trunk(b, H, H * 0.05, H * 0.030, tr, b.sd(7, lo=3), C["DEAD"], lean=-0.10, nrings=max(2, b.n(4, lo=2)), wander=0.04, flare=0.4)
    base = Vector((-0.10 * tr, 0, tr))
    pads = []

    def leaf(p, d):
        if p.x > -0.5 or rng.random() < 0.25:     # foliage only on one flank + the odd survivor
            pads.append(p)
    for k in range(2 if b.lod < 3 else 1):
        d = Vector((math.cos(k * math.pi + 0.5) * 0.7, math.sin(k * math.pi + 0.5) * 0.7, 1.0))
        fork(b, base, d, H * 0.30, H * 0.026, depth, C["DEAD"], sides=3, spread=0.75, shrink=0.66, leaf=leaf)
    for i, p in enumerate(pads[: b.n(6, lo=1)]):
        plate(b, p + Vector((0, 0, -H * 0.01)), H * 0.12 * b.rk, C["DROUGHT"] if i % 2 else C["JUNIPER"], 6, flat=0.5, droop=0.3, under=False)


# ------------------------------------------------------------------ MID
def mid_a(b, H):             # large sagebrush: many grey stems, broad silvery layered crown
    rng = b.rng
    if b.lod >= 3:
        b.tier(Vector((0, 0, 0)), H * 0.5, H * 0.95, 4, C["SAGE"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
        return
    ns = b.n(7, lo=2)
    for i in range(ns):
        a = 2 * math.pi * i / ns + rng.uniform(-0.3, 0.3)
        tip = Vector((math.cos(a) * H * 0.30, math.sin(a) * H * 0.30, H * rng.uniform(0.55, 0.8)))
        branch(b, Vector((0, 0, 0)), tip, H * 0.035, H * 0.012, 3, C["DEAD"], bend=H * 0.04)
    n_ = b.n(12, lo=2)
    for i in range(n_):
        t = (i + 0.5) / n_
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        rr = H * 0.38 * math.sqrt(t) * b.ck
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.38 + 0.5 * (1 - abs(2 * t - 1)) * 0.5 + 0.3 * rng.random())))
        plate(b, c, H * 0.22 * b.rk * rng.uniform(0.85, 1.15), C["SAGE"] if i % 3 else C["SALT"], 7, flat=0.42, droop=0.2, under=(b.lod < 2))


def mid_b(b, H):             # yucca cluster: thick trunk stubs topped by spiky rosettes
    rng = b.rng
    heads = [(0.0, 0.0, 0.62, 1.0), (0.32, 0.18, 0.42, 0.8), (-0.26, -0.20, 0.30, 0.7)]
    for hi, (x, y, hz, s) in enumerate(heads[: max(1, b.n(3, lo=1))]):
        p0 = Vector((x * H, y * H, 0))
        p1 = Vector((x * H * 1.2, y * H * 1.2, hz * H))
        b.tube([p0, (p0 + p1) * 0.5, p1], [H * 0.05 * s, H * 0.042 * s, H * 0.035 * s], b.sd(6, lo=3), C["BARK"], cap_top=False, wob=0.08)
        nb = fit(b, 14, 6, "medium_tree") if False else max(3, b.n(16, lo=3))
        for i in range(nb):
            a = 2 * math.pi * i / nb + rng.uniform(-0.2, 0.2)
            b.blade(p1, a, H * 0.42 * s * rng.uniform(0.85, 1.1), H * 0.075, C["YUCCA"], up_deg=rng.uniform(25, 70), curl=rng.uniform(0.6, 1.2), segs=1 if b.lod >= 1 else 2)


# ------------------------------------------------------------------ SCRUB
def scrub_a(b, H):           # sagebrush: compact silvery dome of layered plates on woody stems
    rng = b.rng
    if b.lod >= 3:
        return b.tier(Vector((0, 0, 0)), H * 0.55, H * 0.95, 4, C["SAGE"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    ns = b.n(5, lo=2)
    for i in range(ns):
        a = 2 * math.pi * i / ns
        branch(b, Vector((0, 0, 0)), Vector((math.cos(a) * H * 0.25, math.sin(a) * H * 0.25, H * 0.55)), H * 0.03, H * 0.012, 3, C["DEAD"], bend=H * 0.04)
    n_ = b.n(6, lo=2)
    for i in range(n_):
        a = i * 2.399
        rr = H * 0.30 * (0.3 + 0.7 * (i % 3) / 2.0) * b.ck
        plate(b, Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.40 + 0.35 * (i / max(1, n_))))), H * 0.34 * b.rk * rng.uniform(0.9, 1.15), C["SAGE"] if i % 2 else C["SALT"], 7, flat=0.4, droop=0.2, under=(b.lod < 2))


def scrub_b(b, H):           # saltbush: wide pale mound, short, many small overlapping plates
    rng = b.rng
    if b.lod >= 3:
        return b.tier(Vector((0, 0, 0)), H * 0.8, H * 0.95, 4, C["SALT"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    n_ = b.n(8, lo=2)
    for i in range(n_):
        t = (i + 0.5) / n_
        a = i * 2.399
        rr = H * 0.70 * math.sqrt(t) * b.ck
        plate(b, Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.22 + 0.4 * (1 - t) ** 1.3))), H * 0.34 * b.rk * rng.uniform(0.9, 1.15), C["SALT"] if i % 2 else C["SAGE"], 7, flat=0.34, droop=0.18, under=(b.lod < 2))


def scrub_c(b, H):           # drought shrub: gnarled forked twigs, sparse tan leaf tufts
    rng = b.rng
    if b.lod >= 3:
        return b.tier(Vector((0, 0, 0)), H * 0.5, H * 0.95, 4, C["DROUGHT"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    depth = [3, 2, 1, 1][b.lod]
    pads = []
    fork(b, Vector((0, 0, 0)), Vector((0.4, 0.3, 1.2)), H * 0.34, H * 0.03, depth, C["DEAD"], sides=3, spread=0.8, shrink=0.66, leaf=lambda p, d: pads.append(p))
    for i, p in enumerate(pads[: b.n(5, lo=1)]):
        plate(b, p, H * 0.2 * b.rk, C["DROUGHT"], 5, flat=0.5, droop=0.2, under=False)


def scrub_d(b, H):           # sparse creosote: few tall whip stems, tiny leaf clusters, big open gaps
    rng = b.rng
    if b.lod >= 3:
        return b.tier(Vector((0, 0, 0)), H * 0.35, H * 0.95, 4, C["DROUGHT"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    ns = b.n(6, lo=2)
    for i in range(ns):
        a = 2 * math.pi * i / ns + rng.uniform(-0.3, 0.3)
        tip = Vector((math.cos(a) * H * 0.38, math.sin(a) * H * 0.38, H * rng.uniform(0.75, 1.0)))
        if b.lod >= 2:
            b.tube([Vector((0, 0, 0)), tip], [H * 0.02, H * 0.008], 3, C["DEAD"], cap_top=False, wob=0.1)
        else:
            b.tube([Vector((0, 0, 0)), tip * 0.5 + Vector((0, 0, H * 0.1)), tip], [H * 0.022, H * 0.016, H * 0.008], 3, C["DEAD"], cap_top=False, wob=0.1)
        if b.lod < 2:
            plate(b, tip, H * 0.13, C["DROUGHT"] if i % 2 else C["SAGE"], 5, flat=0.5, droop=0.2, under=False)
        elif i % 2 == 0:
            plate(b, tip, H * 0.18, C["DROUGHT"], 4, flat=0.5, droop=0.2, under=False)


def scrub_e(b, H):           # low mesquite: zigzag stem, flat-topped spreading pads
    rng = b.rng
    if b.lod >= 3:
        return b.tier(Vector((0, 0, 0)), H * 0.7, H * 0.95, 4, C["PINYON"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    pts = [Vector((0, 0, 0)), Vector((H * 0.12, H * 0.05, H * 0.35)), Vector((-H * 0.05, H * 0.12, H * 0.62))]
    b.tube(pts, [H * 0.07, H * 0.045, H * 0.03], 4 if b.lod == 0 else 3, C["BARK"], cap_top=False, wob=0.1)
    n_ = b.n(6, lo=2)
    for i in range(n_):
        a = i * 2.399 + 0.5
        rr = H * 0.45 * (0.5 + 0.5 * (i % 2)) * b.ck
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.50 + 0.14 * rng.random())))
        if b.lod < 2:
            branch(b, pts[-1], c, H * 0.02, H * 0.01, 3, C["BARK"], bend=H * 0.05, cap=False)
        plate(b, c, H * 0.30 * b.rk, C["PINYON"] if i % 2 else C["DROUGHT"], 7, flat=0.3, droop=0.15, under=(b.lod < 2))


def scrub_f(b, H):           # drought-stressed irregular shrub: half dead tangle, a few leaf tufts
    rng = b.rng
    if b.lod >= 3:
        return b.tier(Vector((0, 0, 0)), H * 0.4, H * 0.95, 4, C["DEAD"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    depth = [2, 1, 1, 1][b.lod]
    pads = []
    fork(b, Vector((0, 0, 0)), Vector((0.5, 0.2, 1.0)), H * 0.30, H * 0.032, depth, C["DEAD"], sides=3, spread=1.0, shrink=0.64, leaf=lambda p, d: pads.append(p), up_bias=0.1)
    for i, p in enumerate(pads[: [3, 1, 0, 0][b.lod]]):
        plate(b, p, H * 0.17 * b.rk, C["DROUGHT"], 5, flat=0.45, droop=0.2, under=False)


# ------------------------------------------------------------------ GROUND
def ground_a(b, H):          # dry grass tufts
    rng = b.rng
    nb = fit(b, 14, 6, "ground")
    for i in range(nb):
        a = 2 * math.pi * i / nb + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0, 0.25) * H
        b.blade(Vector((math.cos(a) * r, math.sin(a) * r, 0)), a, H * rng.uniform(0.7, 1.15), H * 0.2 * b.rk ** 0.6, C["GRASS_D"], up_deg=rng.uniform(55, 80), curl=rng.uniform(0.8, 1.4), segs=2)


def ground_b(b, H):          # stone-lichen mat: low scattered flat pebbles + lichen pads
    rng = b.rng
    n_ = fit(b, 7, 18, "ground")
    for i in range(n_):
        a = i * 2.399
        rr = H * 1.2 * math.sqrt((i + 0.4) / n_)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
        if i % 3 == 2:
            slab(b, c, H * rng.uniform(0.3, 0.45) * b.rk ** 0.5, H * 0.4, 5, C["SAND_C"], taper=0.7, jit=0.25)
        else:
            slab(b, c, H * rng.uniform(0.5, 0.8) * b.rk ** 0.5, H * 0.12, 6, C["LICHEN"], taper=0.8, jit=0.3)


def ground_c(b, H):          # sparse desert forbs: thin stems, tiny blossom plates
    rng = b.rng
    nf = fit(b, 4, 14, "ground", lo=1)
    for i in range(nf):
        a = 2 * math.pi * i / nf + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.1, 0.5) * H
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        hgt = H * rng.uniform(0.6, 1.0)
        b.blade(base, a, hgt, H * 0.07, C["YUCCA"], up_deg=80, curl=0.3, segs=1)
        b.tier(base + Vector((math.cos(a) * hgt * 0.1, math.sin(a) * hgt * 0.1, hgt)), H * 0.2, H * 0.08, 4, C["FLOWER"], droop=0.2, jag=0.3, under=False, mid_k=0.5)
        b.blade(base, a + 2.0, hgt * 0.7, H * 0.18, C["YUCCA"], up_deg=45, curl=0.7, segs=1)


# ------------------------------------------------------------------ LOG / ROCK
def log_a(b, H):             # sun-bleached twisted deadwood with snapped limb stubs
    sides, N = b.sd(8, lo=4), b.n(8, lo=2)
    log_body(b, 12.0, 0.80, 0.50, sides, N, C["LOGSKIN"], C["RINGS"], bend=0.7, amp=0.14, rise_end=0.35)
    if b.lod < 3:
        for i in range(b.n(5, lo=2)):
            t = 0.15 + 0.7 * i / 4
            x = -6 + 12 * t
            sgn = 1 if i % 2 else -1
            p0 = Vector((x, sgn * 0.3 + 0.7 * math.sin(t * math.pi) * 0.9, 1.1))
            b.tube([p0, p0 + Vector((b.rng.uniform(-0.3, 0.3), sgn * 0.7, 0.9))], [0.13, 0.04], 3, C["DEAD"], cap_top=True)


def rock_a(b, H):            # layered sandstone boulder: ringed strata with real ledges, alternating recess, banded colour
    rng = b.rng
    n, sides = [6, 4, 3, 1][b.lod], [10, 8, 6, 4][b.lod]
    R = H * 0.62
    yaw = rng.uniform(0, 6.28)
    base_n = [rng.uniform(-1, 1) for _ in range(sides)]
    bands = [C["SAND_A"], C["SAND_C"], C["SAND_A"], C["SAND_B"], C["SAND_C"], C["SAND_A"]]
    hs = [rng.uniform(0.5, 1.7) for _ in range(n)]
    zs = [0.0]
    for h in hs:
        zs.append(zs[-1] + h / sum(hs) * H * 0.78)

    def ring(z, r, vv, ph):
        out = []
        for i in range(sides):
            a = yaw + 2 * math.pi * i / sides
            rr = r * (1.0 + 0.27 * base_n[i] + 0.05 * math.sin(ph * 3.1 + i * 2.0))
            out.append(b.V(Vector((math.cos(a) * rr + H * 0.10 * (z / H) ** 1.5, math.sin(a) * rr * 0.85, z)), 0.15 + 0.7 * ((i % 2) * 0.5 + 0.25), vv))
        return out
    prev = None
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        r0 = R * (1.0 - 0.32 * t0 ** 1.6) * (1.0 + rng.uniform(-0.035, 0.035))
        r1 = r0 * 0.93
        lo = ring(zs[k], r0 * (0.99 if k == 0 else 1.0), 0.15 + 0.7 * t0, k)
        hi = ring(zs[k + 1], r1, 0.15 + 0.7 * t1, k)
        for i in range(sides):
            j = (i + 1) % sides
            b.face([lo[i], lo[j], hi[j], hi[i]], bands[k % len(bands)], False)
        if prev is not None:      # ledge: previous layer's top ring -> this layer's bottom ring
            for i in range(sides):
                j = (i + 1) % sides
                b.face([prev[i], prev[j], lo[j], lo[i]], bands[k % len(bands)], False)
        prev = hi
    cen = b.V(Vector((0, 0, zs[-1] + H * 0.04)), 0.5, 0.9)
    for i in range(sides):
        b.face([prev[i], prev[(i + 1) % sides], cen], bands[(n - 1) % len(bands)], False)


def rock_b(b, H):            # fractured sedimentary: faceted angular blocks, strong fracture noise, flat-shaded, flat-bottomed
    rng = b.rng
    if b.lod >= 3:
        return slab(b, Vector((0, 0, 0)), H * 0.55, H * 0.45, 4, C["SAND_C"], taper=0.45, jit=0.2, aspect=0.8)
    specs = [(Vector((0, 0, H * 0.12)), 0.58, 0.46, 0.34, "SAND_C", 0.34), (Vector((H * 0.45, H * 0.2, H * 0.06)), 0.34, 0.28, 0.20, "SAND_B", 0.32), (Vector((-H * 0.40, -H * 0.25, H * 0.05)), 0.30, 0.26, 0.18, "SAND_A", 0.34)]
    use = [(specs[0], 2), (specs[1], 2), (specs[2], 1)] if b.lod == 0 else [(specs[0], 2 if b.lod == 1 else 1 if b.lod == 2 else 0)]
    for (c, rx, ry, rz, m, jg), sub in use:
        b.blob(c, H * rx, H * ry, H * rz, C[m], sub=sub, jag=jg, smooth=False, yaw=rng.uniform(0, 6.28), keep_under=False)
    b.deform(lambda p: Vector((p.x, p.y, max(p.z, 0.0))))


SPECIES = [
    ("Canopy_A", 18, canopy_a, "large_tree"), ("Canopy_B", 16, canopy_b, "large_tree"), ("Canopy_C", 20, canopy_c, "large_tree"),
    ("Mid_A", 8, mid_a, "medium_tree"), ("Mid_B", 7, mid_b, "medium_tree"),
    ("Scrub_A", 3.4, scrub_a, "large_shrub"), ("Scrub_B", 2.6, scrub_b, "large_shrub"), ("Scrub_C", 3.2, scrub_c, "large_shrub"),
    ("Scrub_D", 3.6, scrub_d, "small_shrub"), ("Scrub_E", 3.0, scrub_e, "large_shrub"), ("Scrub_F", 3.0, scrub_f, "small_shrub"),
    ("Ground_A", 1.6, ground_a, "ground"), ("Ground_B", 0.8, ground_b, "ground"), ("Ground_C", 1.4, ground_c, "ground"),
    ("Log_A", 2.0, log_a, "log"),
    ("Rock_A", 8.0, rock_a, "big_rock"), ("Rock_B", 6.0, rock_b, "rock"),
]

if __name__ == "__main__":
    L.run_main(BIOME, COLS, SPECIES, weights={"Canopy": 10, "Mid": 18, "Scrub": 70, "Ground": 70, "Log": 6, "Rock": 14})
