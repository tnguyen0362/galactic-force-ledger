# Full custom droid BODY (replaces visible R15-ish bone meshes; originals set Transparency=1 in Studio).
# exec() droidkit_gen.py first (helpers), then this file.  ns["run_body"]("Rifleman")
import math
MATS["GUN"] = ((0.34, 0.36, 0.40), "Metal", 0.85, 0.42, 0)     # charcoal armour
MATS["DARK"] = ((0.07, 0.075, 0.09), "Metal", 0.8, 0.55, 0)     # exposed skeleton
for k in ("DK_GUN", "DK_DARK"):
    if k in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials[k])

D["Rifleman"]["HD"] = (1.0, (2.96, -1.34, -0.04))
HAND = (1.05, (2.96, -1.34, -0.04))

def build_body(arch):
    ACC.clear()
    d = D[arch]; m = d["m"]
    (W, H_, Dp), (tx, ty, tz) = d["UT"]
    zf = tz - Dp/2; zb = tz + Dp/2
    # ================= UPPER TORSO =================
    B = "UpperTorso"
    top = ty + H_/2
    box(B, "GUN", (0, ty-0.05, tz-0.05), (W*1.16, H_*0.92, Dp*1.08), bevel=0.2, seg=2, taper=(0.86, 0.9))        # chest shell
    box(B, "GUN", (0, ty+H_*0.18, zf-0.28), (W*0.96, H_*0.58, 0.62), rot=(-7, 0, 0), bevel=0.14, seg=2)           # sloped breastplate
    for sg in (-1, 1):
        box(B, "DARK", (sg*W*0.27, ty-H_*0.22, zf-0.12), (W*0.34, H_*0.26, 0.34), bevel=0.05)                    # intake housings
        for i in range(4):
            box(B, "GUN", (sg*W*0.27, ty-H_*0.31+i*0.15, zf-0.32), (W*0.3, 0.05, 0.08), bevel=0.012)               # vent slats
        box(B, "GUN", (sg*(W*0.62), top-0.8, tz), (1.7*m, 1.0, Dp*1.1), rot=(0, 0, -sg*10), bevel=0.16, seg=2)  # shoulder yoke
        box(B, "GUN", (sg*W*0.22, top+0.12, zf+0.1), (W*0.3, 0.32, Dp*0.7), rot=(0, 0, -sg*24), bevel=0.08)         # collar plate
        cyl(B, "DARK", (sg*(W*0.62), top-1.2, tz), "y", 0.35, 0.6, segs=10)                                         # lateral strut
    box(B, "DARK", (0, ty-H_*0.02, zf-0.82), (0.5, H_*0.62, 0.3), bevel=0.05)                                     # sternum spine
    for sg in (-1, 1):
        box(B, "AMB", (sg*W*0.14, ty+H_*0.30, zf-0.63), (W*0.30, 0.2, 0.07), rot=(-7, 0, -sg*28), bevel=0.015)     # V chevron
    cyl(B, "DARK", (0, top+0.3, tz-0.15), "y", 1.0, 0.9, segs=16, bevel=0.04)                                     # neck column
    cyl(B, "GUN", (0, top-0.12, tz-0.15), "y", 1.45*m, 0.35, segs=16, r2=1.2*m, bevel=0.05)                       # gorget ring
    # backpack
    box(B, "DARK", (0, ty+0.25, zb+0.55), (W*0.72, H_*0.86, 1.1*m), bevel=0.1)
    for i in range(5):
        box(B, "GUN", (0, ty-H_*0.3+i*H_*0.16, zb+1.15*m), (W*0.62, 0.1, 0.16), bevel=0.02)
    box(B, "AMB", (0, ty+0.35, zb+1.25*m), (W*0.34, 0.12, 0.05), bevel=0.01)
    for sg in (-1, 1):
        cyl(B, "GUN", (sg*W*0.34, top+0.1, zb+0.55), "y", 0.30, 1.4, segs=12, bevel=0.04)
        cyl(B, "AMB", (sg*W*0.34, top+0.8, zb+0.55), "y", 0.2, 0.06, segs=10)
    # ================= LOWER TORSO =================
    (LW, LH, LD), (lx, ly, lz) = d["LT"]
    B = "LowerTorso"
    cyl(B, "DARK", (0, ly+LH*0.55, lz), "y", min(LW, LD*1.5)*0.40, 0.95, segs=16)                                  # waist joint
    for i in range(3):
        cyl(B, "GUN", (0, ly+LH*0.55-0.28+i*0.28, lz), "y", min(LW, LD*1.5)*0.46, 0.1, segs=16)                    # waist ribs
    box(B, "GUN", (0, ly-LH*0.12, lz), (LW*1.0, LH*0.62, LD*1.35), bevel=0.14, seg=2)                              # pelvis block
    box(B, "GUN", (0, ly-LH*0.36, lz-LD*0.55), (LW*0.46, LH*0.8, 0.4), rot=(6, 0, 0), bevel=0.08)                  # codpiece
    box(B, "AMB", (0, ly+LH*0.05, lz-LD*0.72), (0.55, 0.12, 0.05), bevel=0.01)                                     # belt lamp
    for sg in (-1, 1):
        box(B, "GUN", (sg*(LW*0.5+0.05), ly-LH*0.15, lz), (0.55, LH*0.9, LD*1.15), rot=(0, 0, -sg*8), bevel=0.1)    # hip plate
    # ================= ARMS / LEGS =================
    for sg, S in ((-1, "L"), (1, "R")):
        (AW, AH, AD), (ax, ay, az) = d["UA"]; ax *= sg
        B = "UpperArm" + S
        sphere(B, "DARK", (ax, ay+AH*0.26, az), (AW*0.62, AW*0.62, AW*0.62), 14, 10)                                # shoulder joint
        cyl(B, "DARK", (ax, ay-0.2, az), "y", AW*0.44, AH*0.86, segs=12)                                            # arm tube
        box(B, "GUN", (ax+sg*0.3, ay+AH*0.33, az), (AW*1.6*m, 0.8, AD*1.3*m), rot=(0, 0, -sg*13), bevel=0.14, seg=2, taper=(0.9, 0.92))  # pauldron
        box(B, "GUN", (ax+sg*0.5, ay+AH*0.33+0.45, az), (AW*0.9, 0.34, AD*0.9), rot=(0, 0, -sg*16), bevel=0.1)       # pauldron cap
        box(B, "AMB", (ax+sg*(AW*1.0+0.18), ay+AH*0.33-0.2, az-0.12), (0.06, 0.18, AD*0.55), rot=(0, 0, -sg*13), bevel=0.01)
        box(B, "GUN", (ax+sg*0.12, ay-0.55, az), (AW*1.18, AH*0.42, AD*1.12), bevel=0.12, seg=2, taper=(0.9, 0.9))   # bicep guard
        (LAW, LAH, LAD), (lx2, ly2, lz2) = d["LA"]; lx2 *= sg
        B = "LowerArm" + S
        cyl(B, "DARK", (lx2, ly2+LAH/2, lz2), "x", LAD*0.62, LAW+0.75, segs=14, bevel=0.03)                         # elbow joint
        cyl(B, "GUN", (lx2+sg*(LAW/2+0.42), ly2+LAH/2, lz2), "x", LAD*0.46, 0.12, segs=12)
        cyl(B, "DARK", (lx2, ly2-0.1, lz2), "y", LAD*0.46, LAH*0.95, segs=10)
        box(B, "GUN", (lx2, ly2-LAH*0.08, lz2), (LAW*1.75*m, LAH*0.62, LAD*1.5*m), bevel=0.13, seg=2, taper=(0.82, 0.86))  # vambrace
        box(B, "AMB", (lx2, ly2-LAH*0.08, lz2-LAD*0.76*m-0.01), (LAW*0.55, 0.1, 0.04), bevel=0.01)
        cyl(B, "DARK", (lx2, ly2-LAH/2+0.1, lz2), "y", LAD*0.62, 0.34, segs=14, bevel=0.02)                         # wrist cuff
        hw, (hx_, hy_, hz_) = HAND
        B = "Hand" + S
        box(B, "DARK", (hx_*sg, hy_, hz_), (hw*1.25, hw*1.1, hw*1.2), bevel=0.12, seg=2)                            # fist
        box(B, "GUN", (hx_*sg, hy_+hw*0.3, hz_-0.1), (hw*1.32, 0.3, hw*1.0), bevel=0.07)                            # knuckle plate
        (UW, UH, UD), (ux, uy, uz) = d["UL"]; ux *= sg
        B = "UpperLeg" + S
        sphere(B, "DARK", (ux, uy+UH*0.42, uz), (UW*0.7, UW*0.7, UW*0.7), 14, 10)                                   # hip joint
        cyl(B, "DARK", (ux, uy, uz), "y", UW*0.46, UH*0.9, segs=12)
        box(B, "GUN", (ux, uy+0.1, uz-UD*0.42), (UW*1.35*m, UH*0.72, UD*0.62), bevel=0.13, seg=2, taper=(0.9, 1.0))   # thigh armour
        box(B, "GUN", (ux+sg*(UW*0.62), uy+0.05, uz), (0.34, UH*0.7, UD*1.0), bevel=0.09)                          # outer thigh plate
        cyl(B, "DARK", (ux, uy, uz+UD*0.55), "y", 0.15, UH*0.85, segs=8)                                           # rear piston
        box(B, "AMB", (ux, uy+UH*0.15, uz-UD*0.75), (UW*0.5, 0.09, 0.04), bevel=0.01)
        (KW, KH, KD), (kx, ky, kz) = d["LL"]; kx *= sg
        B = "LowerLeg" + S
        cyl(B, "DARK", (kx, ky+KH/2-0.05, kz-0.05), "x", KD*0.52, KW+0.55, segs=14, bevel=0.03)                     # knee joint
        box(B, "GUN", (kx, ky+KH/2-0.05, kz-KD*0.62), (KW*1.25, 0.9, 0.6), rot=(-16, 0, 0), bevel=0.12, seg=2)       # kneecap
        cyl(B, "DARK", (kx, ky-0.1, kz), "y", KD*0.4, KH*0.95, segs=10)
        box(B, "GUN", (kx, ky-KH*0.08, kz-KD*0.32), (KW*1.45*m, KH*0.78, KD*0.9), bevel=0.12, seg=2, taper=(0.78, 0.85))  # shin guard
        for o in (-0.32, 0.32):
            cyl(B, "DARK", (kx+o, ky, kz+KD*0.52), "y", 0.12, KH*0.75, segs=8)                                      # calf pistons
        box(B, "AMB", (kx, ky+KH*0.2, kz-KD*0.8), (KW*0.5, 0.08, 0.04), bevel=0.01)
        (FW, FH, FZ), (fx, fy, fz) = d["F"]; fx *= sg
        B = "Foot" + S
        cyl(B, "DARK", (fx, fy+FH/2+0.1, fz+FZ*0.12), "x", 0.5, FW+0.45, segs=12, bevel=0.02)                      # ankle
        box(B, "GUN", (fx, fy+FH*0.05, fz-FZ*0.02), (FW*1.5, FH*0.95, FZ*1.02), bevel=0.14, seg=2, taper=(0.92, 0.7))   # boot
        box(B, "DARK", (fx, fy-FH*0.38, fz), (FW*1.45, 0.3, FZ*1.0), bevel=0.05)                                    # sole
    # ================= HEAD =================
    (HW, HH, HD), (hx, hy, hz) = d["H"]
    HW *= 1.22; HH *= 1.12; HD *= 1.0; hy += 0.42
    B = "Head"
    box(B, "GUN", (hx, hy+0.02, hz), (HW*1.3*m, HH*0.92, HD*1.08), bevel=0.2, seg=2, taper=(0.86, 0.9))              # helmet shell
    box(B, "DARK", (hx, hy+0.08, hz-HD*0.52-0.04), (HW*1.08*m, HH*0.28, 0.24), bevel=0.05)                        # visor band
    box(B, "AMB", (hx, hy+0.08, hz-HD*0.52-0.17), (HW*0.86*m, 0.11, 0.05), bevel=0.01)                            # sensor slit
    box(B, "GUN", (hx, hy+HH*0.36, hz-HD*0.36), (HW*1.32*m, 0.3, HD*0.52), rot=(-16, 0, 0), bevel=0.09)            # brow guard
    box(B, "DARK", (hx, hy-HH*0.36, hz-HD*0.4), (HW*0.82, 0.55, 0.62), bevel=0.08)                                # jaw
    for i in range(3):
        box(B, "GUN", (hx, hy-HH*0.30+i*0.13, hz-HD*0.4-0.33), (HW*0.64, 0.05, 0.06), bevel=0.01)                   # jaw grille
    box(B, "GUN", (hx, hy+HH*0.5, hz+HD*0.02), (0.34, 0.5, HD*0.8), bevel=0.07)                                    # crest ridge
    for sg in (-1, 1):
        cyl(B, "DARK", (hx+sg*(HW*0.68), hy, hz+HD*0.08), "x", 0.42, 0.34, segs=12, bevel=0.02)                     # ear pods
        cyl(B, "AMB", (hx+sg*(HW*0.68+0.2), hy, hz+HD*0.08), "x", 0.22, 0.05, segs=10)
    for i in range(4):
        box(B, "DARK", (hx, hy-HH*0.1+i*0.28, hz+HD*0.55+0.04), (HW*0.8, 0.1, 0.12), bevel=0.02)                    # rear cooling fins
    cyl(B, "DARK", (hx+HW*0.4, hy+HH*0.5+0.7, hz+0.5), "y", 0.05, 1.3, segs=6)
    sphere(B, "AMB", (hx+HW*0.4, hy+HH*0.5+1.35, hz+0.5), (0.1, 0.1, 0.1), 8, 6)
    # ================= archetype flavour =================
    if arch == "Vanguard":
        for sg in (-1, 1):
            box("Head", "GUN", (hx+sg*(HW*0.78), hy+HH*0.2, hz-HD*0.3), (0.12, 1.0, 1.6), rot=(0, sg*12, -sg*18), bevel=0.02)
    if arch == "Marksman":
        cyl("Head", "DARK", (hx+HW*0.8, hy+HH*0.42, hz-HD*0.4), "z", 0.5, 1.0, segs=14, bevel=0.03)
        cyl("Head", "AMB", (hx+HW*0.8, hy+HH*0.42, hz-HD*0.4-0.52), "z", 0.34, 0.05, segs=12)
    if arch == "Heavy":
        box("UpperTorso", "GUN", (0, ty+H_*0.44, zf-0.4), (W*0.96, 0.55, 0.95*m), bevel=0.1)
        for sg in (-1, 1):
            cyl("UpperTorso", "DARK", (sg*W*0.3, ty-H_*0.05, zf-1.0*m), "z", 0.5, 0.25, segs=14)
            cyl("UpperTorso", "AMB", (sg*W*0.3, ty-H_*0.05, zf-1.15*m), "z", 0.34, 0.05, segs=12)
    if arch in ("Commander", "Archon"):
        box("Head", "AMB", (hx, hy+HH*0.5+0.75, hz), (0.16, 0.9, HD*0.7), bevel=0.02, taper=(1, 0.5))
        cyl("UpperTorso", "AMB", (0, ty+H_*0.18, zf-0.95*m), "z", 0.45, 0.08, segs=16)
        cyl("UpperTorso", "DARK", (0, ty+H_*0.18, zf-0.87*m), "z", 0.6, 0.12, segs=16)
    if arch == "Archon":
        for k, a in enumerate((-28, 0, 28)):
            box("Head", "AMB", (hx+math.sin(math.radians(a))*1.0, hy+HH*0.5+1.0, hz+0.5), (0.1, 1.1, 0.3), rot=(0, 0, -a), bevel=0.01)

def run_body(arch):
    build_body(arch)
    scn, man, tris = finish(arch)
    json.dump(man, open(os.path.join(OUT, "export", f"droidbody_{arch}_manifest.json"), "w"), indent=1)
    return scn, man, tris
