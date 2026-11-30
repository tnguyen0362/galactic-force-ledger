"""BMM v4 stage 1: splayed digitigrade-ish legs, big knee caps, clawed feet, pelvis, waist. Resets collection."""
import sys
sys.path.insert(0, r"C:\Users\tnguy\galactic-force\gf-art-build\blender")
import importlib, math, bpy
import bmm_lib as L
importlib.reload(L)
import bmm_lib2 as K
importlib.reload(K)
from bmm_lib2 import *
from bmm_lib import box, cyl, tube_path, rivets

for m in [m for m in bpy.data.materials if m.name.startswith("BMM_")]:
    bpy.data.materials.remove(m)
L.collection(reset=True)
FRONT = basis_zx((0, -1, 0), (1, 0, 0))   # plate plane = world XZ, normal -Y (front)
SIDE = basis_zx((1, 0, 0), (0, 1, 0))     # plate plane = world YZ, normal +X

n0 = len(L.collection().objects)
H = V((0.68, 0.0, 2.6)); KN = V((1.06, -0.16, 1.55)); AN = V((1.42, 0.06, 0.52))

# ---------------- foot ----------------
fx = AN.x
box("Foot_Sole_L", (fx, -0.14, 0.09), (0.96, 1.6, 0.18), "BMM_ArmorB", bevel=0.03)
obox("Foot_Top_L", (fx, 0.05, 0.27), (0.76, 0.9, 0.2), Matrix.Identity(3), "BMM_ArmorA", top=(0.86, 0.9), bevel=0.04)
obox("Foot_Heel_L", (fx, 0.52, 0.2), (0.6, 0.3, 0.3), Matrix.Identity(3), "BMM_ArmorB", top=(0.9, 0.7), bevel=0.035)
obox("Foot_HeelSpur_L", (fx, 0.7, 0.14), (0.34, 0.16, 0.18), Matrix.Identity(3), "BMM_ArmorC", top=(0.8, 0.8), bevel=0.02)
for i, (dx, yaw) in enumerate(((-0.32, 0.26), (0.0, 0.0), (0.32, -0.26))):
    M = euler_basis(0, 0, yaw)
    base = V((fx + dx * 1.0, -0.84, 0.12))
    obox("Foot_Toe_L_%d" % i, base, (0.28, 0.72, 0.17), M, "BMM_ArmorB", top=(0.9, 0.85), bevel=0.025)
    obox("Foot_ToePlate_L_%d" % i, base + V((0, -0.02, 0.1)), (0.2, 0.5, 0.05), M, "BMM_ArmorC", top=(0.9, 0.9), bevel=0.012)
    tip = base + M @ V((0, -0.38, -0.02))
    prism("Foot_Claw_L_%d" % i, [(-0.1, 0), (0.1, 0), (0, -0.2)], 0.1, M, tip, "BMM_Silver", bevel=0.008)
    for k in range(3):
        obox("Foot_ToeSeam_L_%d_%d" % (i, k), base + M @ V((0, -0.18 + k * 0.17, 0.133)), (0.2, 0.012, 0.012), M, "BMM_Dark", bevel=0.002)
obox("Foot_Instep_L", (fx, -0.28, 0.4), (0.5, 0.34, 0.16), euler_basis(-0.45, 0, 0), "BMM_ArmorC", top=(0.9, 0.8), bevel=0.025)
for i in range(4):
    box("Foot_Tread_L_%d" % i, (fx, -0.62 + i * 0.34, 0.012), (0.8, 0.07, 0.03), "BMM_Ribbed", bevel=0.008)

# ankle
cylv("Ankle_L", AN + V((-0.4, 0, 0)), AN + V((0.4, 0, 0)), 0.17, mt="BMM_Silver", segs=14)
cylv("AnkleCap_L", AN + V((0.38, 0, 0)), AN + V((0.46, 0, 0)), 0.1, mt="BMM_Orange", segs=10)

# ---------------- shin ----------------
shin = Bar("Shin_L", AN + V((0, -0.02, 0.1)), KN + V((0, 0.0, -0.18)), 0.66, 0.62, "BMM_ArmorB", bot=(0.78, 0.85), bevel=0.04)
shin.tile("ShinFront_L", "-y", 4, 2, ["BMM_ArmorA", "BMM_ArmorC"], margin=0.07, seed=11, vents=0.25, lights=0.1)
shin.tile("ShinOut_L", "+x", 3, 2, ["BMM_ArmorA", "BMM_ArmorB"], margin=0.08, seed=12, vents=0.2)
shin.tile("ShinIn_L", "-x", 3, 2, ["BMM_ArmorB", "BMM_ArmorA"], margin=0.08, seed=13, vents=0.0)
calf = Bar("Calf_L", AN + V((0, 0.34, 0.2)), KN + V((0, 0.38, -0.2)), 0.5, 0.3, "BMM_ArmorA", top=(1.0, 1.0), bot=(0.8, 0.8), bevel=0.03)
calf.tile("CalfPlate_L", "+y", 3, 2, ["BMM_ArmorB", "BMM_ArmorC"], margin=0.05, seed=14, vents=0.3)
# flared ankle skirt (wider at bottom)
Bar("ShinSkirt_L", AN + V((0, -0.05, 0.03)), AN + V((0, -0.05, 0.3)), 0.8, 0.74, "BMM_ArmorC", top=(0.82, 0.86), bevel=0.04)
# shin side guards + pistons
for sgn, nm in ((1, "a"), (-1, "b")):
    cylv("ShinPiston_L_" + nm, AN + V((sgn * 0.2, 0.48, 0.5)), KN + V((sgn * 0.2, 0.5, -0.3)), 0.045, mt="BMM_Silver", segs=8)
    cylv("ShinSleeve_L_" + nm, AN + V((sgn * 0.2, 0.48, 0.5)), AN + V((sgn * 0.2 + 0.03, 0.48, 0.88)), 0.075, mt="BMM_Gunmetal", segs=8)

# ---------------- knee ----------------
cylv("KneeJoint_L", KN + V((-0.52, 0.04, 0)), KN + V((0.52, 0.04, 0)), 0.24, mt="BMM_Silver", segs=18)
cylv("KneeCore_L", KN + V((-0.58, 0.04, 0)), KN + V((0.58, 0.04, 0)), 0.14, mt="BMM_Gunmetal", segs=12)
kc = KN + V((0, -0.36, 0.06))
prism("KneeCap_L", [(-0.5, -0.05), (-0.32, -0.42), (0.32, -0.42), (0.5, -0.05), (0.26, 0.26), (0, 0.5), (-0.26, 0.26)], 0.34, FRONT, kc, "BMM_ArmorA", bevel=0.03, scale_top=0.78)
prism("KneeCapInner_L", [(-0.2, -0.1), (-0.12, -0.22), (0.12, -0.22), (0.2, -0.1), (0, 0.22)], 0.12, FRONT, kc + V((0, -0.16, 0)), "BMM_ArmorC", bevel=0.015, scale_top=0.7)
cylv("KneeBolt_L", kc + V((0, -0.2, -0.04)), kc + V((0, -0.26, -0.04)), 0.07, mt="BMM_Silver", segs=8)
prism("KneeBrow_L", [(-0.32, 0), (0.32, 0), (0.26, 0.14), (-0.26, 0.14)], 0.18, FRONT, KN + V((0, -0.34, 0.5)), "BMM_ArmorB", bevel=0.02, scale_top=0.85)
for s in (-1, 1):
    prism("KneeSide_L_%d" % (s > 0), [(-0.2, -0.14), (0.2, -0.14), (0.14, 0.2), (-0.14, 0.2)], 0.1, SIDE, KN + V((s * 0.56, -0.02, 0)), "BMM_ArmorC", bevel=0.012)

# ---------------- thigh ----------------
thigh = Bar("Thigh_L", KN + V((0, -0.0, 0.18)), H + V((0.0, 0.0, -0.08)), 0.78, 0.72, "BMM_ArmorB", top=(1.04, 1.0), bot=(0.82, 0.85), bevel=0.045)
thigh.tile("ThighFront_L", "-y", 3, 3, ["BMM_ArmorA", "BMM_ArmorC", "BMM_ArmorB"], margin=0.07, seed=21, vents=0.18, lights=0.1)
thigh.tile("ThighOut_L", "+x", 2, 3, ["BMM_ArmorA", "BMM_ArmorB"], margin=0.08, seed=22, vents=0.3)
thigh.tile("ThighIn_L", "-x", 2, 2, ["BMM_ArmorB", "BMM_ArmorA"], margin=0.08, seed=23, vents=0.0)
Bar("ThighHood_L", H + V((0, -0.06, -0.12)), H + V((0, -0.1, 0.18)), 0.74, 0.66, "BMM_ArmorC", bot=(0.95, 0.95), top=(0.8, 0.7), bevel=0.04)
for i, px in enumerate((-0.24, 0.24)):
    cylv("ThighPiston_L_%d" % i, H + V((px, 0.38, -0.08)), KN + V((px, 0.4, 0.2)), 0.045, mt="BMM_Silver", segs=8)

# ---------------- hip joint + skirt ----------------
cylv("HipJoint_L", H + V((-0.1, 0, 0)), H + V((0.45, 0, 0)), 0.33, mt="BMM_Gunmetal", segs=20)
cylv("HipRing_L", H + V((0.38, 0, 0)), H + V((0.5, 0, 0)), 0.29, mt="BMM_Silver", segs=20)
cylv("HipCap_L", H + V((0.5, 0, 0)), H + V((0.54, 0, 0)), 0.13, mt="BMM_Orange", segs=12)
prism("HipSkirtOut_L", [(-0.38, 0.1), (0.38, 0.1), (0.3, -0.4), (0.0, -0.5), (-0.3, -0.4)], 0.1, SIDE, H + V((0.54, 0.0, 0.1)), "BMM_ArmorA", bevel=0.02)
prism("HipSkirtFront_L", [(-0.22, 0.2), (0.22, 0.2), (0.28, -0.12), (0.0, -0.24), (-0.28, -0.12)], 0.12, FRONT, H + V((0.04, -0.5, 0.18)), "BMM_ArmorC", bevel=0.02, scale_top=0.85)
prism("HipSkirtRear_L", [(-0.28, 0.2), (0.28, 0.2), (0.22, -0.3), (-0.22, -0.3)], 0.1, FRONT, H + V((0.1, 0.46, -0.04)), "BMM_ArmorB", bevel=0.02)

legobjs = new_objs_since(n0)
mirror(legobjs)

# ---------------- pelvis + waist ----------------
box("Pelvis", (0, 0.0, 2.65), (1.1, 0.86, 0.55), "BMM_ArmorB", bot=(0.84, 0.9), bevel=0.045)
prism("Codpiece", [(-0.3, 0.26), (0.3, 0.26), (0.24, -0.16), (0.0, -0.34), (-0.24, -0.16)], 0.16, FRONT, (0, -0.48, 2.58), "BMM_ArmorC", bevel=0.025, scale_top=0.82)
box("CodpieceLight", (0, -0.6, 2.7), (0.14, 0.02, 0.07), "BMM_Red", bevel=0.004)
box("PelvisRear", (0, 0.45, 2.62), (0.84, 0.14, 0.44), "BMM_ArmorA", bevel=0.025)
for i in range(5):
    box("PelvisVent_%d" % i, (-0.2 + i * 0.1, -0.44, 2.88), (0.05, 0.03, 0.1), "BMM_Orange", bevel=0.004)
cyl("WaistSleeve", (0, 0.0, 2.98), 0.34, 0.36, "Z", "BMM_Frame", 20, bevel=0.01)
cyl("WaistRing", (0, 0.0, 2.84), 0.46, 0.05, "Z", "BMM_Silver", 20)
cyl("WaistRing2", (0, 0.0, 3.14), 0.44, 0.05, "Z", "BMM_Silver", 20)
for sx in (-1, 1):
    for yy in (-0.22, 0.22):
        cyl("WaistPiston_%d_%d" % (sx, yy > 0), (sx * 0.42, yy, 3.0), 0.04, 0.4, "Z", "BMM_Silver", 8)

print("BMM v4 legs: parts/polys", count())
