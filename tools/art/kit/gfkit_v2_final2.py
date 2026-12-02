"""Final polish batch 2 (roof gables rebuild + remaining under-budget pieces). Parts named zz_*.
Usage: import gfkit_v2_final2 as F2; F2.apply_all()  (also registers into gfkit_v2_final.FIN)"""
import bpy, math
import gfkit_v2_util as U
import gfkit_v2_final as F1
from gfkit_v2_final import fin, bounds, base_bolts, FIN

cb, cy, rbox = U.cbox, U.cyl, U.rbox


def pad_bolts(r, per=2, rad=0.08):
    k = 0
    for c in [c for c in r.children if c.type == "MESH" and not c.name.startswith("zz_")]:
        b = bounds(c)
        if abs(b[2][0]) < 0.02 and b[2][1] < 1.3 and (b[0][1] - b[0][0]) * (b[1][1] - b[1][0]) > 0.3:
            cxm, cym = (b[0][0] + b[0][1]) / 2, (b[1][0] + b[1][1]) / 2
            dx = (b[0][1] - b[0][0]) / 2 - 0.2
            for i in range(per):
                cy(r, "zz_pb%d" % k, "BK_Frame", cxm + (dx if i % 2 else -dx), cym, b[2][1], b[2][1] + 0.08, rad, seg=6)
                k += 1


def _rm(r, prefixes):
    for c in [c for c in r.children if c.name.startswith(prefixes)]:
        m = c.data
        bpy.data.objects.remove(c, do_unlink=True)
        if m and m.users == 0:
            bpy.data.meshes.remove(m)


def _gable(r, damaged):
    L, top, eave = 17.2, 7.0, 0.6
    a = math.degrees(math.atan2(top - eave, L))
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    ln = math.hypot(L, top - eave)

    def at(s, sg, off):
        return sg * (s * ca) - sg * sa * off, top - s * sa + ca * off

    for sg in (-1, 1):
        mid = ln / 2
        xa, xb = (-23.7, 14.0) if (damaged and sg == 1) else (-23.7, 23.7)
        y, z = at(mid, sg, 0.0)
        rbox(r, "zz_deck%d" % sg, "BK_Panel", (xa + xb) / 2, y, z, xb - xa, ln, 0.4, rx=-a * sg)
        for i in range(10):
            x = -21.3 + i * 4.73
            if x > xb - 0.3:
                continue
            ym, zm = at(mid, sg, 0.26)
            rbox(r, "zz_seam%d_%d" % (sg, i), "BK_Frame", x, ym, zm, 0.14, ln - 0.3, 0.12, rx=-a * sg)
        for i, s in enumerate((3.5, 7.0, 10.5, 14.0)):
            ym, zm = at(s, sg, 0.28)
            rbox(r, "zz_purl%d_%d" % (sg, i), "BK_Frame", (xa + xb) / 2, ym, zm, xb - xa, 0.4, 0.14, rx=-a * sg)
        for i in range(9):
            x = -23.0 + i * 5.75
            if x > xb - 0.2:
                continue
            ym, zm = at(mid, sg, -0.4)
            rbox(r, "zz_raft%d_%d" % (sg, i), "BK_Frame", x, ym, zm, 0.3, ln - 0.2, 0.4, rx=-a * sg)
        cb(r, "zz_fascia%d" % sg, "BK_Navy", xa, xb, sg * (L + 0.1) - 0.2, sg * (L + 0.1) + 0.2, 0.0, 1.0, ch=0.04)
    cb(r, "zz_ridge", "BK_Frame", -23.7, 23.7, -0.7, 0.7, top - 0.1, top + 0.56, ch=0.08)
    for sx in (-1, 1):
        xa, xb = sx * 23.5 - 0.15, sx * 23.5 + 0.15
        cb(r, "zz_tie%d" % sx, "BK_Frame", xa, xb, -L + 0.2, L - 0.2, eave, eave + 0.4, ch=0.0)
        cb(r, "zz_king%d" % sx, "BK_Frame", xa, xb, -0.2, 0.2, eave + 0.4, top - 0.2, ch=0.0)
        for sg in (-1, 1):
            ym, zm = at(ln / 2, sg, -0.62)
            rbox(r, "zz_strut%d_%d" % (sx, sg), "BK_Frame", sx * 23.5, ym, zm, 0.3, ln - 0.6, 0.35, rx=-a * sg)


@fin("Roof_Gable")
def _(r):
    _rm(r, ("rgf_",))
    _gable(r, False)


@fin("Roof_Gable_Damaged")
def _(r):
    _rm(r, ("rgd_deck", "rgd_truss"))
    _gable(r, True)
    rbox(r, "zz_fallen", "BK_Panel", 19.0, 9.0, 1.6, 8.0, 6.0, 0.35, rx=-14, ry=7)
    U.rubble(r, "zz_gr", 19.0, 6.0, n=6, spread=7.0, base=0, seed=211, big=1.0)


@fin("Roof_Slab")
def _(r):
    k = 0
    for sy in (-1, 1):
        for i in range(7):
            cy(r, "zz_riv%d" % k, "BK_Frame", -15.0 + i * 5.0, sy * 16.2, 0.42, 0.52, 0.12, seg=6)
            k += 1
    for sx in (-1, 1):
        for i in range(5):
            cy(r, "zz_rivx%d" % k, "BK_Frame", sx * 16.2, -10.0 + i * 5.0, 0.42, 0.52, 0.12, seg=6)
            k += 1


@fin("Gatehouse")
def _(r):
    for i, x in enumerate((-1.3, 1.3)):
        cy(r, "zz_vent%d" % i, "BK_Frame", x, 0.9, 6.2, 6.55, 0.3, seg=8)
        cy(r, "zz_ventc%d" % i, "BK_Navy", x, 0.9, 6.55, 6.62, 0.38, seg=8)
    base_bolts(r, 8, 0.1)


@fin("Ammo_Stack")
def _(r):
    crates = [("a", -2.7, 0.1, 0.0, 1.5), ("b", 0.2, 2.8, 0.0, 1.5), ("c", -1.2, 1.5, 1.5, 2.9)]
    for n, x0, x1, z0, z1 in crates:
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        for i, t in enumerate((0.3, 0.7)):
            xs = x0 + (x1 - x0) * t
            cb(r, "zz_%s_strap%d" % (n, i), "BK_Frame", xs - 0.12, xs + 0.12, -1.5, 1.5, z1, z1 + 0.06, ch=0.0)
        cb(r, "zz_%s_plate" % n, "BK_Panel", xm - 0.7, xm + 0.7, 1.5, 1.57, zm - 0.3, zm + 0.3, ch=0.02)
        cb(r, "zz_%s_stencil" % n, "BK_Hazard", xm - 0.5, xm + 0.5, 1.57, 1.59, zm - 0.06, zm + 0.06, ch=0.0)
        for s in (0, 1):
            xe = x0 - 0.07 if s == 0 else x1
            cb(r, "zz_%s_handle%d" % (n, s), "BK_Frame", xe, xe + 0.07, -0.4, 0.4, zm + 0.1, zm + 0.25, ch=0.0)


@fin("Barricade")
def _(r):
    for i, (x0, x1) in enumerate(((-5.0, -2.8), (-2.4, -0.2), (0.2, 2.4), (2.8, 5.0))):
        xm = (x0 + x1) / 2
        for s, y in ((0, -1.3), (1, 1.3)):
            ya, yb = (y - 0.06, y) if s == 0 else (y, y + 0.06)
            cb(r, "zz_pn%d_%d" % (i, s), "BK_Frame", x0 + 0.25, x1 - 0.25, ya, yb, 1.4, 3.0, ch=0.03)
        for j, dx in enumerate((-0.6, 0.6)):
            cb(r, "zz_lp%d_%d" % (i, j), "BK_Frame", xm + dx - 0.2, xm + dx + 0.2, -0.08, 0.08, 3.4, 3.7, ch=0.0)
    pad_bolts(r, 2)


@fin("Bunker_Module")
def _(r):
    for i, x in enumerate((-4.5, 4.0)):
        cy(r, "zz_stack%d" % i, "BK_Frame", x, -3.6, 6.8, 7.5, 0.32, seg=8)
        cy(r, "zz_stackc%d" % i, "BK_Navy", x, -3.6, 7.5, 7.58, 0.42, seg=8)
    base_bolts(r, 8, 0.1)


@fin("Catwalk_Support")
def _(r):
    pad_bolts(r, 2)
    for i, s in enumerate((-1.5, 1.5)):
        cb(r, "zz_gus%d" % i, "BK_Frame", s - 0.3, s + 0.3, -0.5, 0.5, 3.0, 3.1, ch=0.0)


@fin("Crate_Single")
def _(r):
    for s in (0, 1):
        xe = -1.6 if s == 0 else 1.6
        xa, xb = (xe - 0.08, xe) if s == 0 else (xe, xe + 0.08)
        cb(r, "zz_hd%d" % s, "BK_Frame", xa, xb, -0.5, 0.5, 1.2, 1.35, ch=0.0)
        cb(r, "zz_pl%d" % s, "BK_Panel", xa, xb, -0.7, 0.7, 0.5, 0.9, ch=0.0)


@fin("Door_Frame")
def _(r):
    for i in range(7):
        cb(r, "zz_riv%d" % i, "BK_Frame", -6.1 + i * 2.0, -5.9 + i * 2.0, -0.88, -0.8, 9.5, 9.7, ch=0.0)
    pad_bolts(r, 2)


@fin("Door_Frame_Broken")
def _(r):
    for i, (z0, z1) in enumerate(((1.6, 3.1), (4.2, 5.7), (6.8, 8.3))):
        cb(r, "zz_fl%d" % i, "BK_Panel", 5.0, 5.2, -0.7, 0.7, z0, z1, ch=0.02)
    for i, (z0, z1) in enumerate(((1.6, 3.1), (4.2, 5.3))):
        cb(r, "zz_fll%d" % i, "BK_Panel", -5.4, -5.2, -0.7, 0.7, z0, z1, ch=0.02)
    U.rubble(r, "zz_dr", 1.0, 0.5, n=5, spread=4.0, base=0, seed=223, big=0.7)
    pad_bolts(r, 2)


@fin("Blast_Door_Damaged")
def _(r):
    for i, z in enumerate((1.5, 3.0, 4.5, 6.0)):
        cb(r, "zz_stf%d" % i, "BK_Frame", -4.8, -1.4, 0.3, 0.4, z, z + 0.2, ch=0.0)
    for sx in (-1, 1):
        for i in range(6):
            xb = sx * 5.15
            cb(r, "zz_bl%d_%d" % (sx > 0, i), "BK_Frame", xb - 0.1, xb + 0.1, -0.95, -0.88, 1.2 + i * 1.5, 1.35 + i * 1.5, ch=0.0)
    U.rubble(r, "zz_br", 2.0, -1.0, n=6, spread=5.0, base=0, seed=227, big=0.8)


@fin("Corner_Column_Broken")
def _(r):
    for i, z in enumerate((2.4, 4.2)):
        cb(r, "zz_col%d" % i, "BK_Frame", -1.62, 1.62, -2.12, 2.12, z, z + 0.18, ch=0.04)
    for i, x in enumerate((-0.7, 0.7)):
        cb(r, "zz_vr%d" % i, "BK_Frame", x - 0.12, x + 0.12, -2.08, -2.0, 1.4, 5.0, ch=0.0)
        cb(r, "zz_vb%d" % i, "BK_Frame", x - 0.12, x + 0.12, 2.0, 2.08, 1.4, 5.0, ch=0.0)
    U.rubble(r, "zz_cr", 2.0, 1.5, n=6, spread=5.0, base=0, seed=229, big=0.8)


@fin("Corner_Column_Scorched")
def _(r):
    for i, z in enumerate((2.0, 4.2, 6.4, 8.6)):
        cb(r, "zz_col%d" % i, "BK_Frame", -1.62, 1.62, -2.12, 2.12, z, z + 0.2, ch=0.04)
    for i, x in enumerate((-0.8, 0.8)):
        cb(r, "zz_vr%d" % i, "BK_Frame", x - 0.12, x + 0.12, -2.08, -2.0, 1.4, 9.0, ch=0.0)
        cb(r, "zz_vb%d" % i, "BK_Frame", x - 0.12, x + 0.12, 2.0, 2.08, 1.4, 9.0, ch=0.0)
    cb(r, "zz_soot0", "BK_Soil", -1.2, 1.2, 2.0, 2.04, 3.0, 6.0, ch=0.0)
    U.rubble(r, "zz_cr", 0.0, -3.0, n=5, spread=3.0, base=0, seed=233, big=0.7)


@fin("Floor_Panel_Damaged")
def _(r):
    for i, x in enumerate((-2.45, 2.15)):
        cb(r, "zz_sx%d" % i, "BK_Frame", x - 0.08, x + 0.08, -6.9, 6.7, 1.2, 1.25, ch=0.0)
        cb(r, "zz_sy%d" % i, "BK_Frame", -6.9, 6.7, x - 0.08, x + 0.08, 1.2, 1.25, ch=0.0)
    for i, s in enumerate((-1, 1)):
        cb(r, "zz_rimx%d" % i, "BK_Frame", s * 7.1 - 0.15, s * 7.1 + 0.15, -7.1, 7.1, 1.1, 1.3, ch=0.03)
        cb(r, "zz_rimy%d" % i, "BK_Frame", -7.1, 7.1, s * 7.1 - 0.15, s * 7.1 + 0.15, 1.1, 1.3, ch=0.03)
    U.rubble(r, "zz_fr", 3.8, 0.8, n=6, spread=3.0, base=1.1, seed=239, big=0.5)


@fin("Railing_Broken")
def _(r):
    cb(r, "zz_mid", "BK_Frame", -7.0, -2.2, -0.06, 0.06, 2.0, 2.14, ch=0.0)
    cb(r, "zz_mid2", "BK_Frame", 2.4, 6.9, -0.06, 0.06, 2.0, 2.14, ch=0.0)
    for i, x in enumerate((-6.8, 6.8, -2.3, 2.3)):
        cb(r, "zz_bp%d" % i, "BK_Soil", x - 0.35, x + 0.35, -0.35, 0.35, 0.0, 0.12, ch=0.0)
    U.rubble(r, "zz_rr", 3.4, 0.5, n=5, spread=3.0, base=0, seed=241, big=0.4)


@fin("Jersey_Barrier")
def _(r):
    for i, x in enumerate((-2.5, 2.5)):
        cb(r, "zz_lg%d" % i, "BK_Frame", x - 0.3, x + 0.3, -0.07, 0.07, 3.0, 3.3, ch=0.0)
        cb(r, "zz_an%d" % i, "BK_Soil", x - 0.7, x + 0.7, -0.78, 0.78, 0.0, 0.14, ch=0.0)
    cb(r, "zz_slotl", "BK_Frame", -3.62, -3.5, -0.25, 0.25, 0.9, 1.5, ch=0.0)
    cb(r, "zz_slotr", "BK_Frame", 3.5, 3.62, -0.25, 0.25, 0.9, 1.5, ch=0.0)


@fin("Mortar_Pit")
def _(r):
    for i in range(3):
        cy(r, "zz_shell%d" % i, "BK_Frame", -1.4 + i * 0.5, -1.0, 0.2, 1.1, 0.17, seg=8)
        cy(r, "zz_shellt%d" % i, "BK_Hazard", -1.4 + i * 0.5, -1.0, 1.1, 1.2, 0.12, seg=8)
    cb(r, "zz_rack", "BK_Frame", -1.75, -0.3, -1.25, -0.75, 0.2, 0.3, ch=0.0)
    base_bolts(r, 4, 0.1)


@fin("Pipe_Support")
def _(r):
    for i, x in enumerate((-1.0, 1.0)):
        cb(r, "zz_cl%d" % i, "BK_Frame", x - 0.15, x + 0.15, -1.3, 1.3, 7.1, 7.2, ch=0.0)
    for i, x in enumerate((-4.0, 4.0)):
        for j, (py, pz, pr) in enumerate(((-0.85, 6.7, 0.32), (0.0, 6.75, 0.36), (0.85, 6.65, 0.2))):
            cy(r, "zz_fl%d_%d" % (i, j), "BK_Frame", py, pz, x - 0.07, x + 0.07, pr + 0.12, axis="x", seg=10)
    pad_bolts(r, 2)


@fin("Water_Tank")
def _(r):
    for i in range(10):
        z = 0.6 + i * 0.7
        cb(r, "zz_run%d" % i, "BK_Frame", -3.1, -2.88, -0.35, 0.35, z, z + 0.08, ch=0.0)
    cb(r, "zz_rl", "BK_Frame", -3.1, -3.04, -0.4, -0.34, 0.4, 7.4, ch=0.0)
    cb(r, "zz_rr", "BK_Frame", -3.1, -3.04, 0.34, 0.4, 0.4, 7.4, ch=0.0)
    pad_bolts(r, 2)


@fin("Fence")
def _(r):
    for i, x in enumerate((-7.0, -3.5, 0.0, 3.5, 7.0)):
        rbox(r, "zz_arm%d" % i, "BK_Frame", x, 0.3, 6.05, 0.1, 0.8, 0.1, rx=-35)
    for j, z in enumerate((6.2, 6.38)):
        cb(r, "zz_bw%d" % j, "BK_Frame", -7.0, 7.0, 0.45, 0.5, z - 0.03, z + 0.03, ch=0.0)


BATCH2 = ["Roof_Gable", "Roof_Gable_Damaged", "Roof_Slab", "Gatehouse", "Ammo_Stack", "Barricade", "Bunker_Module",
          "Catwalk_Support", "Crate_Single", "Door_Frame", "Door_Frame_Broken", "Blast_Door_Damaged",
          "Corner_Column_Broken", "Corner_Column_Scorched", "Floor_Panel_Damaged", "Railing_Broken",
          "Jersey_Barrier", "Mortar_Pit", "Pipe_Support", "Water_Tank", "Fence"]


def apply_all():
    return F1.apply(BATCH2)
