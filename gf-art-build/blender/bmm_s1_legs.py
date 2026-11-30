"""BMM stage 1: legs, hips, pelvis, waist. Run after bmm_lib. Builds L leg then mirrors to R."""
import sys
sys.path.insert(0, r"C:\Users\tnguy\galactic-force\gf-art-build\blender")
import importlib, bmm_lib as L
importlib.reload(L)
from bmm_lib import box, cyl, sphere, tube_path, mirror_x

L.collection(reset=True)
X = 0.58  # leg centre line (mech L = +X)
leg = []

# ---- foot ----
leg += [box("Foot_Sole_L", (X, -0.12, 0.08), (0.64, 1.02, 0.16), "BMM_Gunmetal", bevel=0.035, seg=2)]
leg += [box("Foot_Toe_L", (X, -0.42, 0.2), (0.6, 0.42, 0.22), "BMM_Navy", top=(0.82, 0.55), shear=(0, -0.05), bevel=0.03, seg=2)]
leg += [box("Foot_Instep_L", (X, 0.0, 0.27), (0.5, 0.36, 0.14), "BMM_Frame", bevel=0.02)]
leg += [box("Foot_Heel_L", (X, 0.33, 0.17), (0.54, 0.16, 0.26), "BMM_Gunmetal", top=(0.9, 0.8), bevel=0.025)]
leg += [box("Foot_ToeCap_L", (X, -0.6, 0.12), (0.52, 0.06, 0.1), "BMM_Silver", bevel=0.015)]
for i in range(5):
    leg += [box("Foot_Tread_L_%d" % i, (X, -0.5 + i * 0.22, 0.012), (0.58, 0.07, 0.03), "BMM_Ribbed", bevel=0.008)]
for sx in (-0.2, 0.2):
    leg += [box("Foot_Claw_L_%d" % (sx > 0), (X + sx, -0.62, 0.09), (0.12, 0.08, 0.07), "BMM_Silver", bevel=0.012)]

# ---- ankle / shin ----
leg += [cyl("Ankle_L", (X, 0.08, 0.38), 0.13, 0.5, "X", "BMM_Silver", 14, bevel=0.01)]
leg += [box("Shin_L", (X, 0.06, 0.85), (0.62, 0.62, 1.0), "BMM_Navy", top=(1.0, 1.0), bot=(0.78, 0.8), bevel=0.04, seg=2)]
leg += [box("ShinPlate_L", (X, -0.27, 0.88), (0.52, 0.07, 0.82), "BMM_Frame", top=(0.95, 1), bot=(0.7, 1), bevel=0.02)]
leg += [box("ShinGuard_L", (X, -0.31, 0.62), (0.36, 0.04, 0.3), "BMM_Gunmetal", bevel=0.012)]
for i in range(4):
    leg += [box("ShinVent_L_%d" % i, (X + 0.32, 0.04, 0.55 + i * 0.13), (0.025, 0.34, 0.05), "BMM_Orange", bevel=0.005)]
for i, px in enumerate((-0.19, 0.19)):
    leg += [cyl("ShinPiston_L_%d" % i, (X + px, 0.42, 0.82), 0.05, 0.9, "Z", "BMM_Silver", 10)]
    leg += [cyl("ShinPistonSleeve_L_%d" % i, (X + px, 0.42, 0.55), 0.075, 0.42, "Z", "BMM_Gunmetal", 10)]
leg += [box("ShinSkirt_L", (X, 0.0, 0.34), (0.7, 0.7, 0.1), "BMM_Gunmetal", bevel=0.025)]
leg += [box("AnkleLight_L", (X, -0.31, 0.38), (0.12, 0.03, 0.03), "BMM_Orange", bevel=0.004)]

# ---- knee ----
leg += [cyl("KneeJoint_L", (X, 0.04, 1.48), 0.2, 0.6, "X", "BMM_Silver", 18, bevel=0.012)]
leg += [cyl("KneeCap_L", (X, 0.04, 1.48), 0.12, 0.7, "X", "BMM_Gunmetal", 12)]
leg += [box("KneeGuard_L", (X, -0.22, 1.5), (0.5, 0.26, 0.34), "BMM_Navy", top=(1, 0.8), bevel=0.05, seg=2)]
leg += [box("KneeGuardTrim_L", (X, -0.36, 1.5), (0.3, 0.04, 0.18), "BMM_Hazard", bevel=0.01)]

# ---- thigh ----
leg += [box("Thigh_L", (X - 0.04, 0.0, 1.8), (0.5, 0.5, 0.6), "BMM_Navy", top=(1.1, 1.05), bot=(0.85, 0.9), bevel=0.035, seg=2)]
leg += [box("ThighFrame_L", (X - 0.04, -0.27, 1.82), (0.4, 0.07, 0.48), "BMM_Frame", bevel=0.018)]
leg += [box("ThighHood_L", (X - 0.04, -0.12, 2.12), (0.46, 0.36, 0.14), "BMM_Gunmetal", top=(0.9, 0.8), bevel=0.03, seg=2)]
leg += [box("ThighLight_L", (X - 0.04, -0.31, 1.95), (0.1, 0.03, 0.04), "BMM_Orange", bevel=0.004)]
for i, px in enumerate((-0.17, 0.17)):
    leg += [cyl("ThighPiston_L_%d" % i, (X - 0.04 + px, 0.3, 1.78), 0.045, 0.7, "Z", "BMM_Silver", 10)]
leg += [box("ThighSide_L", (X + 0.24, 0.0, 1.8), (0.06, 0.4, 0.44), "BMM_Frame", bevel=0.015)]

# ---- hip ----
leg += [cyl("HipJoint_L", (X + 0.02, 0.0, 2.42), 0.3, 0.34, "X", "BMM_Gunmetal", 20, bevel=0.015)]
leg += [cyl("HipRing_L", (X + 0.2, 0.0, 2.42), 0.27, 0.05, "X", "BMM_Silver", 20)]
leg += [cyl("HipCap_L", (X + 0.24, 0.0, 2.42), 0.12, 0.05, "X", "BMM_Orange", 12)]
leg += [box("HipFlex_L", (X - 0.12, 0.0, 2.3), (0.3, 0.55, 0.2), "BMM_Frame", bevel=0.02)]

mir = mirror_x(leg)

# ---- pelvis & waist ----
box("Pelvis", (0, 0.0, 2.5), (0.96, 0.68, 0.56), "BMM_Navy", bot=(0.86, 0.9), bevel=0.04, seg=2)
box("PelvisRear", (0, 0.3, 2.5), (0.8, 0.14, 0.44), "BMM_Gunmetal", bevel=0.02)
box("Codpiece", (0, -0.38, 2.42), (0.42, 0.14, 0.52), "BMM_Frame", bot=(0.7, 1), bevel=0.03, seg=2)
box("CodpieceLight", (0, -0.46, 2.5), (0.12, 0.02, 0.1), "BMM_Red", bevel=0.004)
box("BellyPlate", (0, -0.28, 2.82), (0.8, 0.5, 0.14), "BMM_Gunmetal", bevel=0.03)
for i in range(5):
    box("BellyVent_%d" % i, (-0.16 + i * 0.08, -0.54, 2.82), (0.04, 0.02, 0.1), "BMM_Orange", bevel=0.003)
cyl("WaistSleeve", (0, 0.0, 2.84), 0.34, 0.2, "Z", "BMM_Frame", 20, bevel=0.01)
cyl("WaistRing", (0, 0.0, 2.93), 0.37, 0.04, "Z", "BMM_Silver", 20)
for sx in (-1, 1):
    for i, yy in enumerate((-0.2, 0.2)):
        cyl("WaistPiston_%s_%d" % ("LR"[sx < 0], i), (sx * 0.42, yy, 2.86), 0.04, 0.3, "Z", "BMM_Silver", 8)

n = sum(len(o.data.polygons) for o in L.collection().objects)
print("BMM stage1 parts", len(L.collection().objects), "polys", n)
