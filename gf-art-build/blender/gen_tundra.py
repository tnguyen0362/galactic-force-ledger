"""GALACTIC FORCE - Tundra suite (14): Canopy x3 (stunted/flagged/sparse conifers), Mid x2, Scrub x3, Ground x3, Log x3. Rocks reuse terrain rocks.
  blender -b --factory-startup --python gen_tundra.py -- <abs_out_dir> [Canopy_A ...]
Reference: Rocky Mountain treeline / Scandinavian fjell - Engelmann spruce, subalpine fir krummholz, dwarf willow, cushion plants."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import veg_lib as L
from veg_lib import trunk, branch, fork, slab, log_body, fit

BIOME = "Tundra"
COLS = [
    ("BARK",     (52, 44, 40),  (112, 98, 88), "bark"),
    ("NEEDLE_A", (28, 52, 48),  (80, 112, 96), "needle"),     # dark blue-green spruce
    ("NEEDLE_B", (46, 66, 54),  (118, 142, 112), "needle"),   # grey-green fir
    ("WILLOW",   (84, 98, 56),  (170, 176, 96), "leaf"),
    ("ALPINE",   (96, 62, 44),  (176, 118, 76), "leaf"),      # russet alpine shrub
    ("CUSHION",  (62, 92, 74),  (140, 176, 128), "mass"),
    ("GRASS",    (104, 94, 56), (200, 182, 112), "grass"),    # tawny tundra grass
    ("MOSS",     (50, 84, 52),  (124, 164, 88), "mass"),
    ("LICHEN",   (132, 140, 96), (216, 218, 168), "mass"),
    ("FLOWER",   (130, 60, 96), (226, 148, 190), "mass"),
    ("DEAD",     (88, 84, 80),  (190, 186, 178), "bark"),     # silvered snag wood
    ("RINGS",    (140, 122, 96), (206, 188, 150), "rings"),
    ("LOGSKIN",  (80, 76, 72),  (176, 170, 160), "bark"),
    ("ROCKLICHEN", (120, 126, 100), (204, 200, 150), "mass"),
    ("FORB",     (70, 100, 60), (150, 180, 104), "grass"),
    ("DUFF",     (64, 54, 44),  (124, 108, 84), "rock"),
]
C = {c[0]: i for i, c in enumerate(COLS)}


def tiers(b, H, nt, R0, h_k, bare, lobes, droop, jag, taper=1.0, shift=0.0, lean=0.0, trk=None, mats=("NEEDLE_A", "NEEDLE_B"), top_k=0.985):
    """stack of foliage tiers on a trunk; `shift` offsets tier centres along +X proportional to tier radius (wind flagging)"""
    nt_ = b.n(nt, lo=2)
    lob = b.sd(lobes, lo=4)
    top = H * top_k
    tr = trk or H * 0.03
    trunk(b, H, tr, tr * 0.2, top, b.sd(7, lo=3), C["BARK"], lean=lean, nrings=max(2, b.n(5, lo=2)), wander=0.02)
    for i in range(nt_):
        t = i / max(1, nt_ - 1)
        z = H * bare + (H * (0.97 - bare) - H * 0.05) * t
        R = R0 * (1.0 - 0.92 * t ** taper) * b.rk
        h = max(H * 0.04, H * (0.97 - bare) / nt_ * h_k) * (0.8 + 0.2 * (1 - t))
        h = min(h, H * 0.995 - z)
        off = lean * top * (z / top) ** 2 + shift * R
        b.tier(Vector((off, 0, z)), R, h, lob, C[mats[i % 2]], droop=droop, jag=jag, yaw=i * 0.9, under=(b.lod < 3), mid_k=0.55)


# ------------------------------------------------------------------ CANOPY
def canopy_a(b, H):          # stunted spruce: squat, dense, broad-based narrow spire, short tiers
    tiers(b, H, 11, H * 0.24, 2.0, 0.05, 11, 0.32, 0.30, taper=1.15)


def canopy_b(b, H):          # wind-deformed fir: leaning trunk, all branches swept to the lee side, bare windward flank
    tiers(b, H, 9, H * 0.22, 1.9, 0.14, 9, 0.12, 0.40, taper=1.0, shift=0.85, lean=0.16, mats=("NEEDLE_B", "NEEDLE_A"))


def canopy_c(b, H):          # sparse alpine conifer: tall thin, few small widely spaced tiers, long bare lower bole
    tiers(b, H, 6, H * 0.12, 1.1, 0.30, 8, 0.28, 0.42, taper=1.1, trk=H * 0.024)


# ------------------------------------------------------------------ MID
def mid_a(b, H):             # krummholz: mat-forming spruce, low overlapping drooped plates hugging the ground, one leader
    rng = b.rng
    if b.lod >= 3:
        return _low_dome(b, H, 0.5, "NEEDLE_A")
    n_ = b.n(9, lo=2)
    lob = b.sd(9, lo=4)
    trunk(b, H, H * 0.05, H * 0.02, H * 0.55, b.sd(6, lo=3), C["BARK"], lean=0.2, nrings=max(2, b.n(3, lo=2)), wander=0.03)
    for i in range(n_):
        t = (i + 0.5) / n_
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        rr = H * 0.55 * math.sqrt(t) * b.ck * (1.0 + 0.5 * math.cos(a))        # elongated downwind
        c = Vector((math.cos(a) * rr, math.sin(a) * rr * 0.7, H * (0.12 + 0.42 * (1 - t) ** 1.2)))
        R = H * 0.30 * rng.uniform(0.85, 1.15) * b.rk
        b.tier(c, R, R * 0.4, lob, C["NEEDLE_A"] if i % 2 else C["NEEDLE_B"], droop=0.35, jag=0.34, yaw=a, under=(b.lod < 2), mid_k=0.55)


def mid_b(b, H):             # twisted dwarf pine: bent trunk, 3-4 windswept foliage clumps along it
    rng = b.rng
    top = H * 0.9
    if b.lod >= 3:
        trunk(b, H, H * 0.05, H * 0.03, top, 3, C["BARK"], lean=0.28, nrings=2, wander=0.0)
        return b.tier(Vector((0.3 * top, 0, top * 0.9)), H * 0.3, H * 0.3, 4, C["NEEDLE_A"], droop=0.0, jag=0.1, under=False, mid_k=0.7)
    trunk(b, H, H * 0.05, H * 0.022, top, b.sd(7, lo=3), C["BARK"], lean=0.28, nrings=max(2, b.n(5, lo=2)), wander=0.07, flare=0.3)
    n_ = b.n(5, lo=2)
    for i in range(n_):
        t = (i + 1) / n_
        z = top * (0.35 + 0.65 * t)
        cx = 0.28 * top * (z / top) ** 2 + H * 0.12 * (1 if i % 2 else 0.4)
        c = Vector((cx, H * 0.06 * (-1) ** i, z))
        R = H * 0.22 * (1.0 - 0.35 * t) * rng.uniform(0.85, 1.1) * b.rk
        b.tier(c, R, R * 0.5, b.sd(8, lo=4), C["NEEDLE_B"] if i % 2 else C["NEEDLE_A"], droop=0.2, jag=0.4, yaw=i * 1.3, under=(b.lod < 3), mid_k=0.55)


# ------------------------------------------------------------------ SCRUB
def _low_dome(b, H, rad, mat, z0=0.0):
    b.tier(Vector((0, 0, z0)), H * rad, H * 0.95, 4, C[mat], droop=0.0, jag=0.1, under=False, mid_k=0.7)


def scrub_a(b, H):           # dwarf willow: thin rust-brown stems fanning out, small leaf plates at tips
    rng = b.rng
    if b.lod >= 3:
        return _low_dome(b, H, 0.45, "WILLOW")
    ns = b.n(6, lo=2)
    for i in range(ns):
        a = 2 * math.pi * i / ns + rng.uniform(-0.3, 0.3)
        tip = Vector((math.cos(a) * H * 0.45, math.sin(a) * H * 0.45, H * rng.uniform(0.6, 0.95)))
        b.tube([Vector((0, 0, 0)), tip * 0.5 + Vector((0, 0, H * 0.12)), tip] if b.lod < 2 else [Vector((0, 0, 0)), tip],
               [H * 0.025, H * 0.016, H * 0.008] if b.lod < 2 else [H * 0.025, H * 0.008], 3, C["ALPINE"], cap_top=False, wob=0.08)
        if b.lod < 3 and (b.lod < 2 or i % 2 == 0):
            b.tier(tip, H * 0.2 * b.rk, H * 0.07, b.sd(6, lo=4), C["WILLOW"], droop=0.2, jag=0.3, yaw=a, under=False, mid_k=0.5)


def scrub_b(b, H):           # hardy alpine shrub: dense, low, gnarled russet mound of overlapping plates
    rng = b.rng
    if b.lod >= 3:
        return _low_dome(b, H, 0.6, "ALPINE")
    n_ = b.n(8, lo=2)
    for i in range(n_):
        t = (i + 0.5) / n_
        a = i * 2.399
        rr = H * 0.55 * math.sqrt(t) * b.ck
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, H * (0.25 + 0.4 * (1 - t))))
        b.tier(c, H * 0.32 * b.rk * rng.uniform(0.9, 1.15), H * 0.14, b.sd(7, lo=4), C["ALPINE"] if i % 3 else C["WILLOW"], droop=0.2, jag=0.34, yaw=a, under=(b.lod < 2), mid_k=0.55)


def scrub_c(b, H):           # cushion plant: tight smooth dome, tiny flower dots
    if b.lod >= 3:
        return _low_dome(b, H, 0.7, "CUSHION")
    b.blob(Vector((0, 0, H * 0.25)), H * 0.85, H * 0.8, H * 0.55, C["CUSHION"], sub=1 if b.lod == 0 else 0, jag=0.10, smooth=True, keep_under=False)
    if b.lod == 0:
        for i in range(5):
            a = i * 2.399
            b.tier(Vector((math.cos(a) * H * 0.4, math.sin(a) * H * 0.38, H * 0.66)), H * 0.12, H * 0.05, 4, C["FLOWER"], droop=0.0, jag=0.2, under=False, mid_k=0.5)
    b.deform(lambda p: Vector((p.x, p.y, max(p.z, 0.0))))


# ------------------------------------------------------------------ GROUND
def ground_a(b, H):          # alpine grass tussock: dense short tawny blades
    rng = b.rng
    nb = fit(b, 14, 6, "ground")
    for i in range(nb):
        a = 2 * math.pi * i / nb + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0, 0.2) * H
        b.blade(Vector((math.cos(a) * r, math.sin(a) * r, 0)), a, H * rng.uniform(0.7, 1.1), H * 0.2 * b.rk ** 0.6, C["GRASS"], up_deg=rng.uniform(58, 80), curl=rng.uniform(0.8, 1.3), segs=2)


def ground_b(b, H):          # moss / lichen mat: low flat irregular pads
    rng = b.rng
    n_ = fit(b, 6, 18, "ground")
    for i in range(n_):
        a = i * 2.399
        rr = H * 2.2 * math.sqrt((i + 0.4) / n_)
        slab(b, Vector((math.cos(a) * rr, math.sin(a) * rr, 0)), H * rng.uniform(1.0, 1.6) * b.rk ** 0.5, H * 0.35, 6,
             [C["MOSS"], C["LICHEN"], C["ROCKLICHEN"]][i % 3], taper=0.75, jit=0.3)


def ground_c(b, H):          # sparse hardy forbs: short stems, small pink flower plates, tiny leaves
    rng = b.rng
    nf = fit(b, 4, 14, "ground", lo=1)
    for i in range(nf):
        a = 2 * math.pi * i / nf + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.1, 0.5) * H
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        hgt = H * rng.uniform(0.6, 1.0)
        b.blade(base, a, hgt, H * 0.07, C["FORB"], up_deg=82, curl=0.2, segs=1)
        b.tier(base + Vector((0, 0, hgt)), H * 0.2, H * 0.08, 4, C["FLOWER"], droop=0.2, jag=0.3, under=False, mid_k=0.5)
        b.blade(base, a + 2.0, hgt * 0.6, H * 0.2, C["FORB"], up_deg=40, curl=0.6, segs=1)


# ------------------------------------------------------------------ LOGS
def log_a(b, H):             # weathered standing snag: tall silvered trunk, dead limb stubs, ragged top
    rng = b.rng
    top = H * 0.96
    trunk(b, H, H * 0.045, H * 0.012, top, b.sd(7, lo=3), C["DEAD"], lean=0.05, nrings=max(2, b.n(5, lo=2)), wander=0.02, flare=0.4)
    if b.lod < 3:
        for i in range(b.n(7, lo=2)):
            t = 0.25 + 0.65 * i / 6
            z = top * t
            a = i * 2.399
            p0 = Vector((0.05 * z * t, 0, z))
            r0 = H * 0.045 * (1 - 0.7 * t) * 0.6
            b.tube([p0, p0 + Vector((math.cos(a) * H * 0.14 * (1.1 - t), math.sin(a) * H * 0.14 * (1.1 - t), H * 0.04))], [r0, r0 * 0.3], 3, C["DEAD"], cap_top=True)


def log_b(b, H):             # broken trunk: thick stump with splintered, jagged top and a leaning fragment
    rng = b.rng
    top = H * 0.85
    trunk(b, H, H * 0.10, H * 0.07, top, b.sd(8, lo=3), C["DEAD"], lean=0.0, nrings=max(2, b.n(4, lo=2)), wander=0.02, flare=0.6)
    if b.lod < 3:
        ns = b.n(5, lo=2)
        for i in range(ns):
            a = 2 * math.pi * i / ns + rng.uniform(-0.3, 0.3)
            p0 = Vector((math.cos(a) * H * 0.04, math.sin(a) * H * 0.04, top * 0.98))
            tip = p0 + Vector((math.cos(a) * H * 0.02, math.sin(a) * H * 0.02, H * rng.uniform(0.10, 0.28)))
            b.tube([p0, tip], [H * 0.035, H * 0.004], 3, C["RINGS"] if i % 2 else C["DEAD"], cap_top=True)


def log_c(b, H):             # fallen deadwood: silvered log, bare, cracked, with a couple of limb stubs
    sides, N = b.sd(8, lo=4), b.n(7, lo=2)
    log_body(b, 10.0, 0.70, 0.45, sides, N, C["LOGSKIN"], C["RINGS"], bend=0.25, amp=0.08, rise_end=0.2, broken_len=0.6)
    if b.lod < 2:
        for i in range(b.n(3, lo=1)):
            x = -2.5 + i * 2.6
            p0 = Vector((x, 0.1, 0.95))
            b.tube([p0, p0 + Vector((0.2, 0.4, 0.7))], [0.09, 0.03], 3, C["DEAD"], cap_top=True)


SPECIES = [
    ("Canopy_A", 20, canopy_a, "medium_tree"), ("Canopy_B", 18, canopy_b, "medium_tree"), ("Canopy_C", 24, canopy_c, "medium_tree"),
    ("Mid_A", 6, mid_a, "small_tree"), ("Mid_B", 9, mid_b, "small_tree"),
    ("Scrub_A", 2.4, scrub_a, "large_shrub"), ("Scrub_B", 2.6, scrub_b, "large_shrub"), ("Scrub_C", 1.2, scrub_c, "small_shrub"),
    ("Ground_A", 1.2, ground_a, "ground"), ("Ground_B", 0.5, ground_b, "ground"), ("Ground_C", 1.0, ground_c, "ground"),
    ("Log_A", 12, log_a, "snag"), ("Log_B", 6, log_b, "snag"), ("Log_C", 2.0, log_c, "log"),
]

if __name__ == "__main__":
    L.run_main(BIOME, COLS, SPECIES, weights={"Canopy": 14, "Mid": 22, "Scrub": 60, "Ground": 90, "Log": 8})
