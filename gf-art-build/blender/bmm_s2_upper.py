"""BMM stage 2: torso, brow/cockpit, shoulder frames, missile pods, Gatling arm. Run after bmm_s1_legs (no reset)."""
import sys
sys.path.insert(0, r"C:\Users\tnguy\galactic-force\gf-art-build\blender")
import importlib, math, bmm_lib as L
importlib.reload(L)
from bmm_lib import box, cyl, sphere, tube_path, mirror_x, rivets, xbrace

# ---------------- torso ----------------
box("ChestCore", (0, 0.02, 3.6), (1.5, 1.1, 1.3), "BMM_Navy", top=(1.2, 1.0), bot=(0.78, 0.85), bevel=0.05, seg=2)
box("ChestFront", (0, -0.6, 3.64), (1.3, 0.08, 1.0), "BMM_Frame", top=(1.12, 1), bot=(0.8, 1), bevel=0.03, seg=2)
box("ChestLower", (0, -0.52, 3.08), (0.8, 0.2, 0.2), "BMM_Gunmetal", bevel=0.03)
box("ChestBack", (0, 0.62, 3.66), (1.4, 0.14, 1.06), "BMM_Gunmetal", top=(1.1, 1), bot=(0.8, 1), bevel=0.03)
# sensor eye
cyl("EyeGimbal", (0, -0.66, 3.62), 0.2, 0.07, "Y", "BMM_Silver", 20)
cyl("EyeSocket", (0, -0.69, 3.62), 0.15, 0.06, "Y", "BMM_BoreBlack", 18)
sphere("SensorEye", (0, -0.72, 3.62), 0.095, "BMM_Red", 12, sy=0.8)
# chevrons
for i, z in enumerate((3.92, 4.04)):
    for s in (-1, 1):
        box("Chevron_%d_%s" % (i, "LR"[s < 0]), (s * 0.2, -0.655, z), (0.42, 0.015, 0.04), "BMM_Hazard", bevel=0.004,
            rot=(s * 0.45, 'Y'))
# brow + cockpit
box("BrowPlate", (0, -0.5, 4.38), (1.08, 0.56, 0.3), "BMM_Navy", top=(0.92, 0.85), bot=(1.0, 1.0), shear=(0, 0.04), bevel=0.04, seg=2)
box("BrowVisor", (0, -0.79, 4.36), (0.9, 0.04, 0.16), "BMM_BoreBlack", bevel=0.01)
for i, x in enumerate((-0.3, 0, 0.3)):
    box("Canopy_%d" % i, (x, -0.815, 4.36), (0.22, 0.02, 0.09), "BMM_Amber", bevel=0.005)
box("BrowCrest", (0, -0.45, 4.56), (0.3, 0.3, 0.1), "BMM_Frame", top=(0.7, 0.7), bevel=0.02)
cyl("Antenna_0", (0.28, 0.1, 4.55), 0.02, 0.5, "Z", "BMM_Silver", 6)
cyl("Antenna_1", (-0.28, 0.1, 4.5), 0.015, 0.4, "Z", "BMM_Silver", 6)
# side louvers + vents
for s in (-1, 1):
    side = "LR"[s < 0]
    box("LouverBox_" + side, (s * 0.94, 0.1, 3.62), (0.06, 0.5, 0.66), "BMM_Gunmetal", bevel=0.015)
    for i in range(5):
        box("Louver_%s_%d" % (side, i), (s * 0.975, 0.1, 3.38 + i * 0.13), (0.03, 0.44, 0.045), "BMM_Silver", bevel=0.006)
    # shoulder frame (chest -> pod)
    box("ShoulderFrame_" + side, (s * 1.02, -0.2, 4.0), (0.3, 0.7, 0.3), "BMM_Frame", bevel=0.035, seg=2)
    cyl("ShoulderHinge_" + side, (s * 0.92, -0.2, 4.0), 0.14, 0.36, "Y", "BMM_Silver", 16)
    box("ShoulderBrace_" + side, (s * 0.9, -0.2, 3.62), (0.12, 0.5, 0.34), "BMM_Gunmetal", bevel=0.02)
# back reactor + fins
box("ReactorFrame", (0, 0.72, 3.7), (0.64, 0.06, 0.64), "BMM_Silver", bevel=0.015)
box("ReactorCore", (0, 0.755, 3.7), (0.5, 0.03, 0.5), "BMM_Orange", bevel=0.01)
for i in range(4):
    box("ReactorFin_%d" % i, (0, 0.77, 3.5 + i * 0.13), (0.54, 0.05, 0.03), "BMM_Gunmetal", bevel=0.005)
box("BackVentL", (0.5, 0.7, 3.4), (0.3, 0.05, 0.2), "BMM_Ribbed", bevel=0.01)
box("BackVentR", (-0.5, 0.7, 3.4), (0.3, 0.05, 0.2), "BMM_Ribbed", bevel=0.01)
# core exhausts
for s in (-1, 1):
    cyl("Exhaust_" + "LR"[s < 0], (s * 0.4, 0.75, 4.1), 0.1, 0.3, "Y", "BMM_Gunmetal", 12, r2=0.13)
    cyl("ExhaustGlow_" + "LR"[s < 0], (s * 0.4, 0.9, 4.1), 0.08, 0.02, "Y", "BMM_Orange", 12)

# ---------------- missile pod (L) ----------------
PX, PY, PZ = 1.1, -0.65, 3.96
pod = []
pod += [box("PodBody_L", (PX, PY, PZ), (0.72, 2.08, 0.85), "BMM_Navy", top=(0.92, 0.96), bot=(0.86, 0.95), bevel=0.055, seg=2)]
pod += [box("PodSpine_L", (PX, PY, 4.42), (0.3, 1.86, 0.08), "BMM_Frame", bevel=0.02)]
pod += [box("PodBelly_L", (PX, PY, 3.5), (0.6, 1.9, 0.1), "BMM_Gunmetal", bevel=0.025)]
pod += [box("PodSidePlate_L", (PX + 0.38, PY - 0.1, PZ), (0.05, 1.5, 0.6), "BMM_Frame", bevel=0.015)]
pod += xbrace("PodBrace_L_a", (PX + 0.41, PY - 0.45, PZ), 0.5, 0.42, plane="X")
pod += xbrace("PodBrace_L_b", (PX + 0.41, PY + 0.2, PZ), 0.5, 0.42, plane="X")
pod += rivets("PodRivet_L", [(PX + 0.415, PY - 0.95 + i * 0.32, PZ + dz) for i in range(5) for dz in (-0.27, 0.27)], axis="X")
for i in range(3):
    pod += [box("PodSeam_L_%d" % i, (PX + 0.4, PY - 0.7 + i * 0.5, PZ), (0.012, 0.012, 0.64), "BMM_BoreBlack", bevel=0.002)]
pod += [box("PodInnerPlate_L", (PX - 0.38, PY - 0.1, PZ), (0.04, 1.3, 0.52), "BMM_Gunmetal", bevel=0.012)]
pod += [box("PodSlab_L", (PX, PY + 0.55, 3.66), (0.4, 0.95, 0.07), "BMM_Silver", bevel=0.01)]
# launcher face and tubes
pod += [box("PodFace_L", (PX, -1.72, PZ), (0.64, 0.07, 0.74), "BMM_Gunmetal", bevel=0.02)]
for r in range(2):
    for c in range(3):
        cx = PX + (c - 1) * 0.2
        cz = PZ + (r - 0.5) * 0.34
        pod += [box("PodCell_L_%d%d" % (r, c), (cx, -1.765, cz), (0.172, 0.045, 0.3), "BMM_Navy", bevel=0.012)]
        pod += [box("PodCellLip_L_%d%d" % (r, c), (cx, -1.79, cz + 0.12), (0.15, 0.02, 0.035), "BMM_Frame", bevel=0.004)]
        pod += [cyl("PodLatch_L_%d%d" % (r, c), (cx, -1.795, cz - 0.02), 0.032, 0.02, "Y", "BMM_Silver", 8)]
        pod += [box("PodSlit_L_%d%d" % (r, c), (cx, -1.792, cz - 0.1), (0.1, 0.01, 0.012), "BMM_Orange", bevel=0.002)]
pod += [box("PodFaceFrame_L", (PX, -1.74, PZ), (0.7, 0.03, 0.8), "BMM_Frame", bevel=0.02)]
pod += rivets("PodFaceRivet_L", [(PX + dx, -1.76, PZ + dz) for dx in (-0.31, 0.31) for dz in (-0.34, 0, 0.34)], r=0.015, h=0.02)
# top hatches, lights, studs
pod += [box("PodHatch_L", (PX, -0.35, 4.465), (0.4, 0.55, 0.035), "BMM_Frame", bevel=0.01)]
pod += [box("PodHatchLight_L", (PX, -0.62, 4.49), (0.1, 0.05, 0.02), "BMM_Amber", bevel=0.004)]
for i, x in enumerate((PX - 0.14, PX + 0.14)):
    pod += [cyl("PodStud_L_%d" % i, (x, 0.15, 4.48), 0.04, 0.12, "Z", "BMM_Silver", 8)]
pod += [box("PodRearVent_L", (PX, 0.4, PZ), (0.5, 0.03, 0.12), "BMM_Orange", bevel=0.004)]
pod += [box("PodRearDoor_L", (PX, 0.4, PZ - 0.2), (0.56, 0.04, 0.2), "BMM_Ribbed", bevel=0.01)]
pod += [cyl("PodHose_L", (PX - 0.3, 0.1, 3.7), 0.045, 0.0 + 0.01, "Y", "BMM_Ribbed", 8)]
pod += [tube_path("PodCable_L", [(PX - 0.2, 0.38, 3.7), (0.95, 0.62, 3.5), (0.7, 0.72, 3.3), (0.5, 0.68, 3.3)], 0.035)]
mirror_x(pod)

# ---------------- Heavy minigun (War Machine style, mech R, x<0) ----------------
import bpy
GX = -1.15
GY = -0.55   # receiver centre y
GZ = 5.22    # bore axis height
# shoulder boom: swivel base, hydraulic boom, cradle yoke
box("GatMount", (GX - 0.05, 0.05, 4.47), (0.5, 0.5, 0.1), "BMM_Frame", bevel=0.02)
cyl("GatSwivel", (GX - 0.05, 0.05, 4.58), 0.2, 0.14, "Z", "BMM_Silver", 12, bevel=0.01)
cyl("GatSwivelRing", (GX - 0.05, 0.05, 4.67), 0.23, 0.04, "Z", "BMM_Gunmetal", 12)
box("GatBoomLow", (GX - 0.05, 0.08, 4.95), (0.22, 0.26, 0.56), "BMM_Navy", top=(0.8, 0.85), bevel=0.025, rot=(0.2, 'X'))
box("GatBoomPlate", (GX - 0.05, -0.03, 4.95), (0.16, 0.05, 0.4), "BMM_Frame", bevel=0.01, rot=(0.2, 'X'))
cyl("GatBoomPiston", (GX + 0.18, 0.12, 4.9), 0.04, 0.55, "Z", "BMM_Silver", 8)
cyl("GatBoomSleeve", (GX + 0.18, 0.12, 4.75), 0.065, 0.3, "Z", "BMM_Gunmetal", 8)
cyl("GatElbow", (GX - 0.05, 0.0, 5.12), 0.13, 0.62, "X", "BMM_Silver", 12, bevel=0.01)
for sx in (-1, 1):
    box("GatCheek_%s" % "LR"[sx < 0], (GX + sx * 0.27, GY, GZ - 0.05), (0.07, 0.62, 0.5), "BMM_Frame", bevel=0.02)
    cyl("GatTrunnion_%s" % "LR"[sx < 0], (GX + sx * 0.33, GY, GZ), 0.1, 0.08, "X", "BMM_Silver", 10)
# receiver + rear motor
box("GatReceiver", (GX, GY, GZ), (0.46, 0.66, 0.38), "BMM_Gunmetal", top=(0.92, 0.95), bevel=0.04)
box("GatReceiverTop", (GX, GY + 0.03, GZ + 0.21), (0.3, 0.48, 0.06), "BMM_Frame", bevel=0.01)
box("GatEjectPort", (GX + 0.235, GY + 0.05, GZ + 0.04), (0.02, 0.26, 0.12), "BMM_BoreBlack", bevel=0.004)
cyl("GatMotor", (GX, GY + 0.5, GZ), 0.17, 0.38, "Y", "BMM_Frame", 14, bevel=0.01)
for i in range(4):
    cyl("GatMotorFin_%d" % i, (GX, GY + 0.36 + i * 0.1, GZ), 0.195, 0.035, "Y", "BMM_Gunmetal", 14)
cyl("GatMotorCap", (GX, GY + 0.72, GZ), 0.12, 0.08, "Y", "BMM_Silver", 10)
box("GatLamp", (GX, GY + 0.3, GZ + 0.25), (0.06, 0.05, 0.03), "BMM_Red", bevel=0.004)
box("GatSight", (GX + 0.12, GY - 0.2, GZ + 0.26), (0.09, 0.2, 0.08), "BMM_Navy", bevel=0.015)
cyl("GatSightLens", (GX + 0.12, GY - 0.32, GZ + 0.26), 0.032, 0.03, "Y", "BMM_Amber", 8)
# ribbed cooling shroud + barrel cluster
cyl("GatShroud", (GX, GY - 0.62, GZ), 0.2, 0.62, "Y", "BMM_Gunmetal", 14, bevel=0.01)
for i in range(5):
    cyl("GatShroudRib_%d" % i, (GX, GY - 0.4 - i * 0.12, GZ), 0.222, 0.04, "Y", "BMM_Frame", 14)
for i in range(6):
    box("GatVent_%d" % i, (GX + 0.182 * math.cos(i * math.pi / 3 + 0.5), GY - 0.62, GZ + 0.182 * math.sin(i * math.pi / 3 + 0.5)), (0.04, 0.4, 0.04), "BMM_BoreBlack", bevel=0.004,
        rot=(i * math.pi / 3 + 0.5 - math.pi / 2, 'Y'))
cyl("GatSpindle", (GX, GY - 1.3, GZ), 0.055, 1.3, "Y", "BMM_Silver", 8)
for k in range(6):
    a = k * math.pi / 3
    bx, bz = GX + math.cos(a) * 0.115, GZ + math.sin(a) * 0.115
    cyl("GatBarrel_%d" % k, (bx, GY - 1.28, bz), 0.043, 1.3, "Y", "BMM_Silver", 8)
    cyl("GatBore_%d" % k, (bx, GY - 1.935, bz), 0.026, 0.02, "Y", "BMM_BoreBlack", 6)
for i, y in enumerate((-1.18, -1.5, -1.8)):
    cyl("GatClamp_%d" % i, (GX, GY + y + 0.0, GZ), 0.18, 0.06, "Y", "BMM_Gunmetal", 14, bevel=0.008)
cyl("GatMuzzle", (GX, GY - 1.7, GZ), 0.19, 0.05, "Y", "BMM_Silver", 14)
# drum magazine + belt feed
cyl("GatDrum", (GX - 0.52, GY + 0.1, GZ - 0.12), 0.33, 0.34, "X", "BMM_Navy", 16, bevel=0.012)
for i in range(8):
    aa = i * math.pi / 4
    box("GatDrumRib_%d" % i, (GX - 0.71, GY + 0.1 + math.cos(aa) * 0.24, GZ - 0.12 + math.sin(aa) * 0.24), (0.03, 0.06, 0.1), "BMM_Frame", bevel=0.006, rot=(aa, 'X'))
cyl("GatDrumHub", (GX - 0.7, GY + 0.1, GZ - 0.12), 0.16, 0.05, "X", "BMM_Silver", 10)
for i in range(3):
    cyl("GatDrumBand_%d" % i, (GX - 0.52, GY + 0.1, GZ - 0.12), 0.345, 0.03, "X", "BMM_Frame", 16)
box("GatChute", (GX - 0.32, GY - 0.05, GZ - 0.02), (0.22, 0.2, 0.2), "BMM_Gunmetal", bevel=0.02)
belt = [(GX - 0.3, GY - 0.12, GZ + 0.05), (GX - 0.12, GY - 0.12, GZ + 0.2), (GX + 0.02, GY - 0.12, GZ + 0.08)]
for i in range(9):
    t = i / 8.0
    px = GX - 0.36 + t * 0.4
    pz = GZ - 0.02 + 0.2 * math.sin(t * math.pi) 
    box("GatBeltLink_%d" % i, (px, GY - 0.12, pz), (0.04, 0.05, 0.05), "BMM_Brass", bevel=0.006)
tube_path("GatCable", [(GX + 0.3, GY + 0.45, GZ - 0.05), (GX + 0.4, GY + 0.5, GZ - 0.5), (GX + 0.3, 0.15, 4.85), (GX + 0.1, 0.1, 4.6)], 0.035, "BMM_Ribbed")
bpy.data.objects.remove(bpy.data.objects["PodHose_L"], do_unlink=True)
bpy.data.objects.remove(bpy.data.objects["PodHose_R"], do_unlink=True) if "PodHose_R" in bpy.data.objects else None


n = sum(len(o.data.polygons) for o in L.collection().objects if o.type == "MESH")
print("BMM stage2 total parts", len(L.collection().objects), "polys", n)
