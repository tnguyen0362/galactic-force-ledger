"""BMM v4 stage 3: right arm = long cannon forearm w/ ring muzzle; left arm = blocky forearm + 2x2 four-tube missile pod."""
import sys
sys.path.insert(0, r"C:\Users\tnguy\galactic-force\gf-art-build\blender")
import importlib, math, bpy
import bmm_lib as L
import bmm_lib2 as K
importlib.reload(K)
from bmm_lib2 import *

# =========================== RIGHT ARM (mech R, -X): cannon ===========================
S = V((-1.5, 0.0, 3.9)); E = V((-1.84, -0.14, 3.22))
ua = Bar("UpperArm_R", E, S, 0.52, 0.54, "BMM_ArmorB", top=(1.0, 1.0), bot=(0.85, 0.9), bevel=0.04)
ua.tile("UpperArmOut_R", "-x", 2, 2, ["BMM_ArmorA", "BMM_ArmorC"], margin=0.08, seed=41, vents=0.0)
cylv("ElbowJoint_R", E + V((-0.42, 0, 0)), E + V((0.42, 0, 0)), 0.28, mt="BMM_Silver", segs=18)
cylv("ElbowCap_R", E + V((-0.44, 0, 0)), E + V((-0.5, 0, 0)), 0.15, mt="BMM_Orange", segs=10)
D = V((-0.5, -0.5, -0.72)).normalized()
F0 = E + D * 0.12; F1 = E + D * 1.35
fa = Bar("Forearm_R", F0, F1, 0.8, 0.72, "BMM_ArmorB", top=(0.88, 0.88), bot=(1, 1), bevel=0.05)
fa.tile("ForearmA_R", "-y", 3, 2, ["BMM_ArmorA", "BMM_ArmorC"], margin=0.08, seed=42, vents=0.2, lights=0.1)
fa.tile("ForearmB_R", "+y", 3, 2, ["BMM_ArmorB", "BMM_ArmorA"], margin=0.08, seed=43, vents=0.3)
fa.tile("ForearmC_R", "+x", 3, 2, ["BMM_ArmorA", "BMM_ArmorB"], margin=0.08, seed=44, vents=0.15)
fa.tile("ForearmD_R", "-x", 3, 2, ["BMM_ArmorC", "BMM_ArmorA"], margin=0.08, seed=45, vents=0.15, lights=0.1)
# ammo feed box on top + cooling
fa.add("AmmoBox_R", 0, 0.46, 0.0, (0.5, 0.2, 0.7), "BMM_Gunmetal", 0.03)
for k in range(4):
    fa.add("AmmoSlat_R_%d" % k, 0, 0.58, -0.25 + k * 0.17, (0.4, 0.03, 0.05), "BMM_Dark", 0.004)
cylv("AmmoFeed_R", fa.pt(0, 0.5, 0.35), E + D * 0.45 + V((-0.1, 0.5, 0.45)), 0.05, mt="BMM_Ribbed", segs=8)
# breech collar -> shroud -> barrel -> muzzle ring
cylv("BreechCollar_R", E + D * 1.3, E + D * 1.5, 0.34, 0.3, "BMM_ArmorC", 16, 0.01)
cylv("Shroud_R", E + D * 1.5, E + D * 2.05, 0.26, 0.23, "BMM_ArmorB", 14, 0.008)
for k in range(5):
    cylv("ShroudRib_R_%d" % k, E + D * (1.55 + k * 0.1), E + D * (1.59 + k * 0.1), 0.285, mt="BMM_ArmorC", segs=14)
for k in range(8):
    a = k * math.pi / 4
    M, _ = basis(E + D * 1.6, E + D * 2.0)
    off = M @ V((math.cos(a) * 0.235, math.sin(a) * 0.235, 0))
    cylv("ShroudVent_R_%d" % k, E + D * 1.62 + off, E + D * 1.98 + off, 0.014, mt="BMM_Dark", segs=5)
cylv("Barrel_R", E + D * 2.0, E + D * 2.66, 0.125, 0.115, "BMM_Gunmetal", 14, 0.004)
cylv("BarrelSleeve_R", E + D * 2.05, E + D * 2.3, 0.16, mt="BMM_Silver", segs=14)
cylv("MuzzleRing_R", E + D * 2.58, E + D * 2.72, 0.2, mt="BMM_Silver", segs=18)
cylv("MuzzleRing2_R", E + D * 2.52, E + D * 2.56, 0.17, mt="BMM_ArmorC", segs=16)
cylv("MuzzleBore_R", E + D * 2.715, E + D * 2.73, 0.115, mt="BMM_Dark", segs=14)
for k in range(4):
    a = k * math.pi / 2 + math.pi / 4
    M, _ = basis(E + D * 2.6, E + D * 2.7)
    off = M @ V((math.cos(a) * 0.155, math.sin(a) * 0.155, 0))
    cylv("MuzzleBolt_R_%d" % k, E + D * 2.715 + off, E + D * 2.735 + off, 0.018, mt="BMM_Brass", segs=6)
# top rail + sight
cylv("BarrelPiston_R", fa.pt(0.28, 0.0, 0.2) + V((0, 0.05, 0.2)), E + D * 2.1 + V((-0.02, 0.2, 0.27)), 0.035, mt="BMM_Silver", segs=8)
# fist/hand block tucked behind upper forearm
# (hand block removed)

# =========================== LEFT ARM (mech L, +X): 4-tube pod ===========================
S2 = V((1.5, 0.0, 3.9)); E2 = V((1.9, -0.12, 3.15))
ua2 = Bar("UpperArm_L", E2, S2, 0.54, 0.56, "BMM_ArmorB", bot=(0.85, 0.9), bevel=0.04)
ua2.tile("UpperArmOut_L", "+x", 2, 2, ["BMM_ArmorA", "BMM_ArmorC"], margin=0.08, seed=51, vents=0.0)
cylv("ElbowJoint_L", E2 + V((-0.44, 0, 0)), E2 + V((0.44, 0, 0)), 0.28, mt="BMM_Silver", segs=18)
cylv("ElbowCap_L", E2 + V((0.44, 0, 0)), E2 + V((0.5, 0, 0)), 0.15, mt="BMM_Orange", segs=10)
D2 = V((0.1, -0.5, -0.86)).normalized()
G0 = E2 + D2 * 0.1; G1 = E2 + D2 * 1.0
pod = Bar("PodForearm_L", G0, G1, 0.74, 0.7, "BMM_ArmorB", top=(0.95, 0.95), bevel=0.05)
pod.tile("PodA_L", "-y", 3, 2, ["BMM_ArmorA", "BMM_ArmorC"], margin=0.08, seed=52, vents=0.2, lights=0.1)
pod.tile("PodB_L", "+y", 3, 2, ["BMM_ArmorB", "BMM_ArmorA"], margin=0.08, seed=53, vents=0.3)
pod.tile("PodC_L", "+x", 3, 2, ["BMM_ArmorA", "BMM_ArmorB"], margin=0.08, seed=54, vents=0.15)
pod.tile("PodD_L", "-x", 3, 2, ["BMM_ArmorC", "BMM_ArmorA"], margin=0.08, seed=55, vents=0.15, lights=0.1)
# launcher face: housing + 2x2 tubes
FM = basis_zx(D2, V((1, 0, 0)))
FC = E2 + D2 * 1.0
obox("PodFaceBlock_L", FC + D2 * 0.04, (0.92, 0.9, 0.08), FM, "BMM_ArmorC", bevel=0.025)
for r in range(2):
    for c in range(2):
        loc = FM @ V((c * 0.4 - 0.2, r * 0.4 - 0.2, 0))
        base = FC + D2 * 0.08 + loc
        cylv("PodTube_L_%d%d" % (r, c), base, base + D2 * 0.28, 0.18, 0.18, "BMM_ArmorB", 16, 0.0)
        cylv("PodTubeLip_L_%d%d" % (r, c), base + D2 * 0.26, base + D2 * 0.33, 0.205, mt="BMM_Silver", segs=16)
        cylv("PodTubeBore_L_%d%d" % (r, c), base + D2 * 0.325, base + D2 * 0.335, 0.15, mt="BMM_Dark", segs=16)
        cylv("PodWarhead_L_%d%d" % (r, c), base + D2 * 0.29, base + D2 * 0.34, 0.1, 0.035, "BMM_Orange", 10)
        for k in range(4):
            a = k * math.pi / 2
            o2 = FM @ V((math.cos(a) * 0.19, math.sin(a) * 0.19, 0))
            cylv("PodTubeBolt_L_%d%d%d" % (r, c, k), base + D2 * 0.33 + o2, base + D2 * 0.35 + o2, 0.012, mt="BMM_Brass", segs=5)
# wrist cuff + fist
cylv("PodCuff_L", E2 + D2 * 0.0, E2 + D2 * 0.2, 0.36, 0.4, "BMM_ArmorC", 14, 0.008)
Bar("PodHand_L", E2 + D2 * 0.1 + V((-0.2, 0.46, 0.0)), E2 + D2 * 0.55 + V((-0.2, 0.5, 0.05)), 0.42, 0.32, "BMM_ArmorC", bevel=0.04)
pod.add("PodTopBox_L", 0, 0.5, 0.0, (0.5, 0.2, 0.7), "BMM_Gunmetal", 0.03)
for k in range(4):
    pod.add("PodTopSlat_L_%d" % k, 0, 0.62, -0.25 + k * 0.17, (0.4, 0.03, 0.05), "BMM_Dark", 0.004)

print("BMM v4 arms: parts/polys", count())
