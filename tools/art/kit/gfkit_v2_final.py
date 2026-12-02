"""Final polish pass on kit v2. Idempotent: every part added here is named zz_*, removed before re-running.
Usage (live Blender): exec bk_bake.py, then
    import gfkit_v2_final as FP; FP.apply(['Container', ...])  or FP.apply_all()
then build_piece(name) to re-bake and bk_finalize.finalize_all()."""
import bpy, math
from mathutils import Vector
import gfkit_v2_util as U

cb, cy = U.cbox, U.cyl
FIN = {}


def fin(*names):
    def deco(f):
        for n in names:
            FIN[n] = f
        return f
    return deco


def _clear(r):
    for c in [c for c in r.children if c.name.startswith("zz_")]:
        m = c.data
        bpy.data.objects.remove(c, do_unlink=True)
        if m and m.users == 0:
            bpy.data.meshes.remove(m)


def bounds(c):
    vs = [c.matrix_basis @ v.co for v in c.data.vertices]
    return [(min(getattr(v, a) for v in vs), max(getattr(v, a) for v in vs)) for a in "xyz"]


def part(r, name):
    c = bpy.data.objects[name]
    return bounds(c)


def base_bolts(r, n=4, rad=0.1, tag="bb"):
    """bolt heads on the top face of the lowest/largest ground pad"""
    best = None
    for c in r.children:
        if c.type != "MESH" or c.name.startswith("zz_"):
            continue
        b = bounds(c)
        if abs(b[2][0]) < 0.02 and (b[0][1] - b[0][0]) * (b[1][1] - b[1][0]) > 0.2:
            a = (b[0][1] - b[0][0]) * (b[1][1] - b[1][0])
            if best is None or a > best[0]:
                best = (a, b)
    if not best:
        return
    b = best[1]
    ix, iy = 0.28, 0.28
    pts = [(b[0][0] + ix, b[1][0] + iy), (b[0][1] - ix, b[1][0] + iy),
           (b[0][1] - ix, b[1][1] - iy), (b[0][0] + ix, b[1][1] - iy)]
    if n > 4:
        pts += [(0, b[1][0] + iy), (0, b[1][1] - iy), (b[0][0] + ix, 0), (b[0][1] - ix, 0)]
    for i, (x, y) in enumerate(pts[:n]):
        cy(r, "zz_%s%d" % (tag, i), "BK_Frame", x, y, b[2][1], b[2][1] + 0.1, rad, seg=6)


def container_detail(r, body):
    x0, x1 = part(r, body)[0]
    y0, y1 = part(r, body)[1]
    z0, z1 = part(r, body)[2]
    zt = z1
    k = x0 + 1.4
    i = 0
    while k < x1 - 1.0:
        for s, y in ((-1, y0), (1, y1)):
            cb(r, "zz_cor%d_%d" % (i, s > 0), "BK_Frame", k, k + 0.3, y - 0.07 if s < 0 else y, y if s < 0 else y + 0.07,
               z0 + 0.5, zt - 0.5, ch=0.0)
        k += 2.9
        i += 1
    for sx, x in ((0, x0), (1, x1)):
        for sy, y in ((0, y0), (1, y1)):
            xa = x - 0.1 if sx == 0 else x - 0.5
            ya = y - 0.1 if sy == 0 else y - 0.5
            cb(r, "zz_cast%d%d_b" % (sx, sy), "BK_Frame", xa, xa + 0.6, ya, ya + 0.6, z0, z0 + 0.55, ch=0.05)
            cb(r, "zz_cast%d%d_t" % (sx, sy), "BK_Frame", xa, xa + 0.6, ya, ya + 0.6, zt - 0.55, zt, ch=0.05)
    # roof corrugation
    j = 0
    k = x0 + 1.0
    while k < x1 - 1.0:
        cb(r, "zz_roof%d" % j, "BK_Frame", k, k + 0.35, y0 + 0.6, y1 - 0.6, zt, zt + 0.07, ch=0.0)
        k += 4.0
        j += 1
    # fork pockets
    for q, x in enumerate((-4.0, 4.0)):
        for s, y in ((-1, y0), (1, y1)):
            cb(r, "zz_fork%d_%d" % (q, s > 0), "BK_Soil", x - 1.0, x + 1.0, y - 0.05 if s < 0 else y, y if s < 0 else y + 0.05,
               z0 + 0.1, z0 + 0.4, ch=0.0)


@fin("Container")
def _(r):
    container_detail(r, "ct_body")


@fin("Container_Damaged")
def _(r):
    container_detail(r, "cd_body")


@fin("Container_Open")
def _(r):
    container_detail(r, "co_body")


@fin("Fuel_Tank")
def _(r):
    for i, x in enumerate((-3.9, 0.0, 3.9)):
        cy(r, "zz_band%d" % i, "BK_Frame", 0, 5.0, x - 0.12, x + 0.12, 2.66, axis="x", seg=14)
    cb(r, "zz_hatch", "BK_Frame", -2.1, -0.9, -0.6, 0.6, 7.5, 7.78, ch=0.06)
    cy(r, "zz_hatchlid", "BK_Navy", -1.5, 0, 7.78, 7.92, 0.42, seg=8)
    cy(r, "zz_fill", "BK_Frame", 0, 5.0, 4.2, 4.78, 0.42, axis="x", seg=8)
    cy(r, "zz_fillcap", "BK_Hazard", 0, 5.0, 4.78, 4.92, 0.3, axis="x", seg=8)
    for i, x in enumerate((-4.0, -2.0, 0.0, 2.0, 4.0)):
        cb(r, "zz_gpost%d" % i, "BK_Frame", x - 0.07, x + 0.07, 2.95, 3.05, 7.35, 8.4, ch=0.0)
    cb(r, "zz_grail", "BK_Frame", -4.07, 4.07, 2.95, 3.05, 8.25, 8.4, ch=0.0)
    cb(r, "zz_gmid", "BK_Frame", -4.07, 4.07, 2.95, 3.05, 7.8, 7.9, ch=0.0)
    base_bolts(r, 4, 0.1)


@fin("Transformer")
def _(r):
    for s, y in ((-1, -1.5), (1, 1.5)):
        ya, yb = (y - 0.06, y) if s < 0 else (y, y + 0.06)
        cb(r, "zz_plate%d" % s, "BK_Frame", -0.7, 0.7, ya, yb, 2.0, 3.0, ch=0.03)
        cb(r, "zz_warn%d" % s, "BK_Hazard", -0.5, 0.5, ya - (0.01 if s < 0 else -0.01), yb + (0.0), 3.3, 3.8, ch=0.0)
        for i, x in enumerate((-1.2, 1.2)):
            cy(r, "zz_lug%d_%d" % (s > 0, i), "BK_Frame", x, y + 0.06 * s, 0.4, 1.5, 0.08, seg=6)
    base_bolts(r, 4, 0.12)


@fin("Light_Mast")
def _(r):
    for i in range(7):
        z = 1.5 + i * 1.9
        if any(abs(z - c) < 0.5 for c in (3.0, 6.6, 10.2, 13.8)):
            z += 0.6
        cy(r, "zz_ring%d" % i, "BK_Frame", 0, 0, z, z + 0.12, 0.38, seg=8)
    for i in range(14):
        z = 1.3 + i * 0.95
        cb(r, "zz_rung%d" % i, "BK_Frame", -0.18, 0.18, -0.46, -0.34, z, z + 0.07, ch=0.0)
    cb(r, "zz_railL", "BK_Frame", -0.2, -0.16, -0.46, -0.34, 1.0, 14.6, ch=0.0)
    cb(r, "zz_railR", "BK_Frame", 0.16, 0.2, -0.46, -0.34, 1.0, 14.6, ch=0.0)
    cb(r, "zz_ctl", "BK_Frame", -0.35, 0.35, 0.3, 0.62, 1.4, 2.5, ch=0.04)
    for i, x in enumerate((-1.6, -0.55, 0.55, 1.6)):
        cb(r, "zz_visor%d" % i, "BK_Frame", x - 0.5, x + 0.5, -0.72, -0.5, 18.22, 18.3, ch=0.0)
    cb(r, "zz_headback", "BK_Frame", -2.3, 2.3, 0.6, 0.85, 17.7, 18.3, ch=0.05)
    base_bolts(r, 4, 0.12)


@fin("Searchlight")
def _(r):
    cy(r, "zz_bezel", "BK_Frame", 0, 4.9, 0.78, 0.92, 0.95, axis="x", seg=14)
    for i, z in enumerate((1.4, 2.6)):
        cy(r, "zz_pring%d" % i, "BK_Frame", 0, 0, z, z + 0.14, 0.68, seg=8)
    for i in range(3):
        cb(r, "zz_fin%d" % i, "BK_Frame", -1.05, -0.78, -0.5, 0.5, 4.5 + i * 0.35, 4.62 + i * 0.35, ch=0.0)
    cb(r, "zz_ctl", "BK_Frame", -0.35, 0.35, 0.5, 0.75, 1.0, 1.9, ch=0.03)
    base_bolts(r, 4, 0.1)


@fin("Fence_Post")
def _(r):
    for i, z in enumerate((1.6, 3.2, 4.8)):
        cy(r, "zz_collar%d" % i, "BK_Frame", 0, 0, z, z + 0.14, 0.38, seg=8)
    for i, z in enumerate((1.0, 2.5, 4.0, 5.4)):
        cb(r, "zz_clamp%d" % i, "BK_Frame", -0.42, 0.42, -0.1, 0.1, z, z + 0.14, ch=0.0)
    base_bolts(r, 4, 0.08)
    cb(r, "zz_ins", "BK_Hazard", -0.2, 0.2, 0.3, 0.4, 5.9, 6.3, ch=0.0)


@fin("Boom_Gate")
def _(r):
    cb(r, "zz_stub", "BK_Frame", -4.94, -2.1, -0.28, 0.28, 4.7, 5.1, ch=0.05)
    cy(r, "zz_hub", "BK_Navy", -4.94, 4.9, -0.52, 0.52, 0.5, axis="y", seg=10)
    for i in range(5):
        cb(r, "zz_slat%d" % i, "BK_Frame", -6.7, -5.3, -1.21, -1.15, 4.45 + i * 0.28, 4.55 + i * 0.28, ch=0.0)
    cb(r, "zz_kpd", "BK_Frame", -6.2, -5.8, -1.1, -0.85, 3.0, 3.6, ch=0.03)
    cb(r, "zz_tip", "BK_Hazard", 8.9, 9.1, -0.45, 0.45, 4.65, 5.15, ch=0.0)
    for i in range(3):
        cb(r, "zz_lamp%d" % i, "BK_Frame", 1.5 + i * 3.0, 1.9 + i * 3.0, -0.15, 0.15, 5.11, 5.25, ch=0.0)
    base_bolts(r, 4, 0.1)


def apply(names):
    done = {}
    for n in names:
        r = bpy.data.objects[n]
        _clear(r)
        f = FIN.get(n)
        if f:
            f(r)
        done[n] = sum(len(c.data.polygons) for c in r.children if c.type == "MESH")
    return done


def apply_all():
    return apply(list(FIN))
