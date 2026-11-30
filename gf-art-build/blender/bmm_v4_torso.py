"""BMM v4 stage 2: stacked angular chest w/ central ridge, sunk cockpit head, layered pauldrons, 2x5 missile racks."""
import sys
sys.path.insert(0, r"C:\Users\tnguy\galactic-force\gf-art-build\blender")
import importlib, math, bpy
import bmm_lib as L
import bmm_lib2 as K
importlib.reload(K)
from bmm_lib2 import *
from bmm_lib import box, cyl, tube_path, rivets

FRONT = basis_zx((0, -1, 0), (1, 0, 0))
SIDE = basis_zx((1, 0, 0), (0, 1, 0))
I3 = Matrix.Identity(3)

# ---------------- abdomen + chest ----------------
ab = Bar("Abdomen", (0, 0, 3.15), (0, -0.04, 3.7), 0.98, 0.82, "BMM_ArmorB", bot=(0.74, 0.8), bevel=0.05)
ab.tile("AbdFront", "-y", 2, 3, ["BMM_ArmorA", "BMM_ArmorC"], margin=0.07, seed=31, vents=0.3, lights=0.2)
chest = obox("ChestCore", (0, 0.02, 4.0), (1.5, 1.1, 1.05), I3, "BMM_ArmorB", top=(1.0, 0.92), bot=(0.78, 0.95), bevel=0.05)
# angled pec plates forming a forward V ridge
for s, nm in ((1, "L"), (-1, "R")):
    M = euler_basis(-0.14, 0, s * 0.34)
    obox("Pec_" + nm, (s * 0.42, -0.6, 4.0), (0.8, 0.2, 0.9), M, "BMM_ArmorA", top=(0.92, 1), bevel=0.04)
    M2 = euler_basis(-0.55, 0, s * 0.34)
    obox("PecShelf_" + nm, (s * 0.44, -0.62, 4.4), (0.74, 0.16, 0.26), M2, "BMM_ArmorC", top=(0.9, 1), bevel=0.03)
    obox("PecLower_" + nm, (s * 0.5, -0.72, 3.82), (0.58, 0.1, 0.5), M, "BMM_ArmorC", bot=(0.8, 1), bevel=0.03)
    for k in range(4):
        obox("PecSlit_%s_%d" % (nm, k), (s * (0.34 + k * 0.1), -0.78, 3.82), (0.03, 0.02, 0.34 - k * 0.04), M, "BMM_Dark", bevel=0.003)
    obox("PecLight_" + nm, (s * 0.78, -0.62, 4.3), (0.12, 0.02, 0.04), M, "BMM_Orange", bevel=0.004)
    obox("PecSeamH_" + nm, (s * 0.46, -0.735, 4.08), (0.7, 0.014, 0.014), M, "BMM_Dark", bevel=0.002)
    # side intake/louvre stack on chest flank
    obox("FlankBox_" + nm, (s * 0.84, 0.0, 3.95), (0.14, 0.7, 0.62), I3, "BMM_ArmorC", bevel=0.02)
    for i in range(5):
        obox("Louver_%s_%d" % (nm, i), (s * 0.925, 0.0, 3.72 + i * 0.12), (0.03, 0.6, 0.045), I3, "BMM_Dark", bevel=0.005)
prism("ChestRidge", [(-0.16, 0.02), (0.16, 0.02), (0, -0.24)], 1.0, I3, (0, -0.72, 4.05), "BMM_ArmorC", bevel=0.015, scale_top=0.75)
# stacked lower chest / vent band
box("ChestVentBand", (0, -0.5, 3.52), (0.9, 0.22, 0.3), "BMM_ArmorA", bot=(0.8, 1), bevel=0.03)
for i in range(6):
    box("ChestVent_%d" % i, (-0.3 + i * 0.12, -0.625, 3.52), (0.07, 0.03, 0.2), "BMM_Dark", bevel=0.004)
    box("ChestVentGlow_%d" % i, (-0.3 + i * 0.12, -0.64, 3.45), (0.05, 0.012, 0.03), "BMM_Orange", bevel=0.002)
prism("ChestChevron", [(-0.5, 0.08), (0, -0.14), (0.5, 0.08), (0.44, 0.14), (0, -0.04), (-0.44, 0.14)], 0.06, FRONT, (0, -0.64, 3.26), "BMM_ArmorC", bevel=0.01)
# upper deck collar + shoulder yoke
box("UpperDeck", (0, 0.05, 4.56), (1.2, 0.8, 0.14), "BMM_ArmorA", top=(0.8, 0.9), bevel=0.04)
for s, nm in ((1, "L"), (-1, "R")):
    M = euler_basis(0, s * 0.3, s * 0.1)
    obox("Collar_" + nm, (s * 0.52, -0.1, 4.78), (0.28, 0.8, 0.6), M, "BMM_ArmorC", top=(0.7, 0.8), bevel=0.035)
    obox("CollarSeam_" + nm, (s * 0.44, -0.4, 4.74), (0.012, 0.02, 0.3), M, "BMM_Dark", bevel=0.002)

# ---------------- sunk cockpit head ----------------
hd = Bar("Head", (0, -0.34, 4.55), (0, -0.4, 5.12), 0.62, 0.7, "BMM_ArmorA", top=(0.82, 0.75), bot=(1, 1), bevel=0.04)
obox("HeadBrow", (0, -0.7, 4.96), (0.62, 0.22, 0.12), euler_basis(0.28, 0, 0), "BMM_ArmorC", bevel=0.02)
obox("HeadVisor", (0, -0.74, 4.86), (0.5, 0.03, 0.12), euler_basis(0.12, 0, 0), "BMM_Dark", bevel=0.01)
obox("HeadGlow", (0, -0.755, 4.82), (0.44, 0.015, 0.035), euler_basis(0.12, 0, 0), "BMM_Amber", bevel=0.004)
obox("HeadChin", (0, -0.64, 4.64), (0.38, 0.28, 0.14), euler_basis(-0.3, 0, 0), "BMM_ArmorB", bot=(0.7, 0.8), bevel=0.02)
for s, nm in ((1, "L"), (-1, "R")):
    obox("HeadCheek_" + nm, (s * 0.35, -0.55, 4.86), (0.07, 0.36, 0.32), euler_basis(0, 0, s * 0.4), "BMM_ArmorC", bevel=0.015)
prism("HeadCrest", [(-0.28, 0), (0.3, 0), (0.18, 0.22), (-0.22, 0.14)], 0.07, SIDE, (0, -0.4, 5.22), "BMM_ArmorC", bevel=0.01)
cylv("AntennaBase", (0.4, -0.05, 5.0), (0.4, -0.05, 5.2), 0.04, 0.03, "BMM_Gunmetal", 8)
cylv("Antenna", (0.4, -0.05, 5.2), (0.46, 0.0, 6.1), 0.014, 0.008, "BMM_Silver", 6)
cylv("Antenna2", (-0.3, 0.04, 4.95), (-0.34, 0.08, 5.5), 0.01, 0.006, "BMM_Silver", 6)

# ---------------- backpack + reactor ----------------
box("BackPack", (0, 0.68, 3.95), (1.2, 0.42, 1.0), "BMM_ArmorB", top=(0.95, 1), bevel=0.04)
bp = Bar("BackPlate", (0, 0.89, 3.5), (0, 0.9, 4.4), 1.0, 0.04, "BMM_ArmorA", bevel=0.01)
box("ReactorCore", (0, 0.93, 3.95), (0.5, 0.04, 0.5), "BMM_Orange", bevel=0.01)
for i in range(4):
    box("ReactorFin_%d" % i, (0, 0.96, 3.75 + i * 0.13), (0.56, 0.05, 0.03), "BMM_Gunmetal", bevel=0.005)
for s in (-1, 1):
    cylv("Exhaust_%d" % s, (s * 0.46, 0.85, 4.3), (s * 0.46, 1.15, 4.3), 0.1, 0.13, "BMM_Gunmetal", 12)
    cylv("ExhaustGlow_%d" % s, (s * 0.46, 1.14, 4.3), (s * 0.46, 1.16, 4.3), 0.08, mt="BMM_Orange", segs=12)

# ---------------- shoulder joints ----------------
n0 = len(L.collection().objects)
SJ = V((1.02, 0.0, 4.0))
cylv("ShoulderJoint_L", SJ + V((-0.1, 0, 0)), SJ + V((0.5, 0, 0)), 0.36, mt="BMM_Gunmetal", segs=20)
cylv("ShoulderRing_L", SJ + V((0.42, 0, 0)), SJ + V((0.54, 0, 0)), 0.32, mt="BMM_Silver", segs=20)
box("ShoulderYoke_L", (0.85, 0.0, 4.2), (0.36, 0.8, 0.3), "BMM_ArmorC", bevel=0.04)

# ---------------- pauldron (huge layered) ----------------
ROT = euler_basis(0, 0.30, 0)
PMF = ROT @ FRONT            # plate plane tilted outward-down, thickness along world Y
P0 = V((1.62, -0.05, 4.32))


def PW(u, v, w):
    return P0 + ROT @ V((u, v, w))


def pl(name, pts, thick, mt, off=(0, 0, 0), bevel=0.03, st=1.0):
    """Wedge plate: outline in (out, up) plane, thickness along Y; scale_top tapers the front."""
    return prism(name, pts, thick, PMF, PW(off[0], off[1], off[2]), mt, bevel, st)


pl("PaulBase_L", [(-0.52, 0.28), (-0.12, 0.5), (0.42, 0.52), (0.82, 0.16), (0.8, -0.3), (0.32, -0.48), (-0.52, -0.4)], 1.4, "BMM_ArmorA", bevel=0.05, st=0.78)
pl("PaulCap1_L", [(-0.44, 0.1), (-0.08, 0.26), (0.4, 0.28), (0.72, 0.02), (0.7, -0.1), (-0.44, -0.08)], 1.22, "BMM_ArmorC", off=(0.02, 0, 0.46), bevel=0.03, st=0.8)
pl("PaulCap2_L", [(-0.32, 0.06), (0.0, 0.18), (0.34, 0.18), (0.56, 0.0), (-0.32, -0.04)], 1.0, "BMM_ArmorB", off=(0.0, 0, 0.62), bevel=0.025, st=0.8)
pl("PaulSkirt_L", [(0.0, 0.0), (0.46, 0.0), (0.5, -0.5), (0.1, -0.64), (-0.1, -0.4)], 1.25, "BMM_ArmorB", off=(0.58, 0, -0.34), bevel=0.04, st=0.85)
pl("PaulSkirt2_L", [(0.0, 0.0), (0.3, 0.0), (0.32, -0.34), (0.06, -0.42)], 0.95, "BMM_ArmorC", off=(0.9, 0, -0.5), bevel=0.03, st=0.9)
prism("PaulFrontGusset_L", [(-0.45, 0.2), (0.45, 0.2), (0.6, -0.1), (0.2, -0.38), (-0.4, -0.3)], 0.14, PMF, PW(0.1, -0.74, 0.1), "BMM_ArmorC", 0.03, 0.8)
prism("PaulFrontLip_L", [(-0.3, 0.06), (0.4, 0.06), (0.5, -0.04), (-0.3, -0.06)], 0.1, PMF, PW(0.06, -0.8, 0.5), "BMM_ArmorA", 0.02, 0.8)
for k in range(3):
    obox("PaulSeam_L_%d" % k, PW(-0.15 + k * 0.28, -0.1, 0.545), (0.014, 1.0 - 0.1 * k, 0.012), ROT, "BMM_Dark", bevel=0.002)
    obox("PaulSeamF_L_%d" % k, PW(-0.1 + k * 0.32, -0.83, 0.1), (0.014, 0.014, 0.4), ROT, "BMM_Dark", bevel=0.002)
for k in range(7):
    for (uu, vv, ww) in ((-0.3 + k * 0.14, -0.52, 0.665), (0.28, -0.4 + k * 0.16, 0.51)):
        p = PW(uu, vv, ww)
        cylv("PaulRivet_L_%d_%d" % (k, int(vv * 100)), p, p + ROT @ V((0, 0, 0.03)), 0.022, mt="BMM_Silver", segs=6)
obox("PaulLight_L", PW(0.32, -0.82, 0.12), (0.16, 0.02, 0.04), ROT, "BMM_Orange", bevel=0.004)
obox("PaulVentBox_L", PW(-0.1, 0.3, 0.68), (0.36, 0.34, 0.06), ROT, "BMM_Gunmetal", bevel=0.015)
for k in range(4):
    obox("PaulVent_L_%d" % k, PW(-0.1, 0.17 + k * 0.08, 0.715), (0.3, 0.02, 0.01), ROT, "BMM_Dark", bevel=0.002)

# ---------------- missile rack (2 cols x 5 rows of recessed cells) ----------------
RM = euler_basis(0.14, 0.3, 0)
R0 = V((0.86, 0.5, 5.12))


def R(name, u, v, w, size, mt, bevel=0.015, top=(1, 1), bot=(1, 1)):
    return obox(name, R0 + RM @ V((u, v, w)), size, RM, mt, top, bot, (0, 0), bevel)


R("RackBody_L", 0, 0, 0, (0.7, 0.44, 1.12), "BMM_ArmorB", 0.04)
R("RackFrame_L", 0, -0.225, 0, (0.66, 0.04, 1.06), "BMM_ArmorC", 0.015)
R("RackTop_L", 0, 0.02, 0.6, (0.62, 0.4, 0.08), "BMM_ArmorA", 0.02, top=(0.9, 0.9))
R("RackBot_L", 0, 0.0, -0.6, (0.6, 0.38, 0.1), "BMM_Gunmetal", 0.02)
R("RackSideA_L", 0.37, 0.0, 0, (0.05, 0.4, 0.96), "BMM_ArmorA", 0.012)
R("RackSideB_L", -0.37, 0.0, 0, (0.05, 0.4, 0.96), "BMM_ArmorA", 0.012)
for r in range(5):
    for c in range(2):
        cu = (c - 0.5) * 0.3
        cw = -0.46 + r * 0.23 + 0.0
        R("RackCell_L_%d%d" % (r, c), cu, -0.248, cw + 0.07, (0.24, 0.045, 0.17), "BMM_Dark", 0.01)
        p = R0 + RM @ V((cu, -0.262, cw + 0.07))
        cylv("RackWarhead_L_%d%d" % (r, c), p, p + RM @ V((0, -0.04, 0)), 0.075, 0.03, "BMM_Brass", 8)
        R("RackLip_L_%d%d" % (r, c), cu, -0.26, cw + 0.17, (0.26, 0.02, 0.025), "BMM_ArmorC", 0.004)
for k in range(5):
    R("RackRowLine_L_%d" % k, 0, -0.248, -0.46 + k * 0.23 - 0.045, (0.62, 0.01, 0.012), "BMM_Dark", 0.002)
R("RackLight_L", 0.0, -0.25, 0.575, (0.12, 0.012, 0.025), "BMM_Orange", 0.003)
R("RackHatch_L", 0.0, 0.0, 0.66, (0.4, 0.26, 0.03), "BMM_ArmorC", 0.01)
for k in range(4):
    R("RackBackFin_L_%d" % k, 0.0, 0.22, -0.32 + k * 0.22, (0.5, 0.03, 0.1), "BMM_Gunmetal", 0.008)
Bar("RackStrut_L", V((0.5, 0.62, 4.28)), V((0.68, 0.6, 4.6)), 0.26, 0.28, "BMM_ArmorA", bevel=0.03)
cylv("RackPiston_L", V((0.3, 0.78, 4.2)), V((0.66, 0.7, 4.7)), 0.035, mt="BMM_Silver", segs=8)

mirror(new_objs_since(n0))

# ---- v4b: chest side profile slopes, bigger cockpit head, nose wedge ----
for s, nm in ((1, "L"), (-1, "R")):
    SM = basis_zx((s, 0, 0), (0, 1, 0))
    prism("ChestSidePlate_" + nm, [(-0.55, -0.45), (0.5, -0.5), (0.58, 0.3), (0.2, 0.5), (-0.5, 0.45), (-0.62, 0.0)], 0.1, SM, (s * 0.8, 0.0, 4.0), "BMM_ArmorA", 0.02, 0.9)
    prism("ChestSideLow_" + nm, [(-0.4, -0.2), (0.4, -0.2), (0.3, 0.2), (-0.4, 0.2)], 0.08, SM, (s * 0.7, 0.05, 3.5), "BMM_ArmorC", 0.015, 0.9)
SIDEP = basis_zx((1, 0, 0), (0, 1, 0))
prism("HeadRoof", [(-0.3, 0), (0.3, 0), (0.2, 0.12), (-0.18, 0.16)], 0.46, SIDEP, (0, -0.38, 5.13), "BMM_ArmorB", 0.02, 0.85)
box("NeckShroud", (0, 0.1, 4.66), (0.9, 0.5, 0.12), "BMM_ArmorB", bevel=0.02)
print("BMM v4 torso: parts/polys", count())
