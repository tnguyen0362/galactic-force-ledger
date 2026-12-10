# GF Droid Armor Kit generator (Automaton x Ascendancy mix). Run inside live Blender via exec().
# Models in Roblox rig-root space (x right, y up, z back; front = -Z, 1 unit = 1 stud).
# Blender coords = (x, -z, y). One mesh per (bone, material); name "<Bone>__<MAT>".
import bpy, bmesh, math, json, os
from mathutils import Matrix, Vector, Euler

OUT = r"C:\Users\tnguy\gf-art-build\droidkit"

# per-archetype bone data: (size xyz, centre xyz) in root space (from Studio templates, left side; right mirrored)
D = {
 "Rifleman": dict(m=1.00, UT=((4.11,3.04,2.67),(0,2.37,0.07)), LT=((3.99,1.35,1.85),(0,0.44,-0.05)), H=((1.80,1.99,2.48),(0,4.20,-0.19)),
   UA=((1.87,3.28,2.17),(2.87,1.97,0)), LA=((1.18,2.50,1.24),(2.91,-0.02,0.13)), UL=((1.48,2.73,1.64),(0.78,-0.89,-0.18)),
   LL=((1.26,2.92,1.60),(0.90,-3.15,-0.40)), F=((1.14,1.20,2.40),(0.92,-4.58,-0.46))),
 "Vanguard": dict(m=0.92, UT=((4.15,3.04,2.53),(0,2.37,0.07)), LT=((4.03,1.35,1.76),(0,0.44,-0.05)), H=((1.80,1.99,2.48),(0,4.20,-0.19)),
   UA=((1.61,3.30,2.02),(2.76,1.98,0)), LA=((1.18,2.50,1.24),(2.93,-0.02,0.13)), UL=((1.40,2.73,1.56),(0.74,-0.89,-0.17)),
   LL=((1.19,2.92,1.52),(0.86,-3.15,-0.40)), F=((1.08,1.20,2.28),(0.87,-4.58,-0.44))),
 "Marksman": dict(m=0.95, UT=((4.07,3.10,2.59),(0,2.50,0.04)), LT=((3.96,1.37,1.76),(0,0.54,-0.05)), H=((1.92,2.02,2.48),(0.06,4.37,-0.19)),
   UA=((1.72,3.35,2.09),(2.77,2.10,0)), LA=((1.18,2.55,1.24),(2.88,0.08,0.13)), UL=((1.40,2.78,1.56),(0.75,-0.81,-0.17)),
   LL=((1.19,2.97,1.52),(0.87,-3.11,-0.40)), F=((1.08,1.22,2.28),(0.89,-4.57,-0.44))),
 "Heavy": dict(m=1.25, UT=((4.19,3.18,3.77),(0,2.71,0.46)), LT=((4.07,1.41,2.09),(0,0.69,-0.06)), H=((1.80,2.08,2.48),(0,4.63,-0.19)),
   UA=((2.28,3.59,2.30),(3.12,2.22,0)), LA=((1.18,2.61,1.24),(2.96,0.22,0.13)), UL=((1.78,2.86,1.97),(0.85,-0.69,-0.22)),
   LL=((1.51,3.05,1.92),(0.99,-3.06,-0.43)), F=((1.37,1.26,2.88),(1.01,-4.56,-0.56))),
 "Commander": dict(m=1.08, UT=((4.37,3.18,2.73),(0,2.71,0.07)), LT=((3.99,1.41,1.90),(0,0.69,-0.05)), H=((1.89,2.08,2.48),(0.05,4.63,-0.19)),
   UA=((2.11,3.42,2.21),(2.99,2.29,0)), LA=((1.18,2.61,1.24),(2.91,0.22,0.13)), UL=((1.56,2.86,1.72),(0.81,-0.69,-0.19)),
   LL=((1.32,3.05,1.68),(0.94,-3.06,-0.41)), F=((1.20,1.26,2.52),(0.96,-4.56,-0.49))),
 "Archon": dict(m=1.15, UT=((4.49,3.36,2.87),(0,3.16,0.07)), LT=((4.36,1.49,1.99),(0,1.02,-0.06)), H=((1.89,2.20,2.48),(0.05,5.18,-0.19)),
   UA=((2.23,3.69,2.28),(3.29,2.68,0)), LA=((1.18,2.76,1.24),(3.15,0.52,0.13)), UL=((1.60,3.02,1.77),(0.85,-0.44,-0.19)),
   LL=((1.36,3.23,1.73),(0.98,-2.94,-0.41)), F=((1.23,1.33,2.59),(0.99,-4.52,-0.50))),
}

MATS = {  # name: (srgb colour, roblox material, metallic, rough, emission)
 "GUN":  ((0.46, 0.48, 0.52), "Metal", 0.9, 0.38, 0),
 "DARK": ((0.14, 0.15, 0.18), "Metal", 0.85, 0.5, 0),
 "AMB":  ((1.00, 0.62, 0.10), "Neon", 0.0, 0.4, 4),
}

def lin(c):  # srgb -> linear
    return tuple((x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c)

def get_mat(key):
    name = "DK_" + key
    m = bpy.data.materials.get(name)
    if m: return m
    c, rm, met, rough, em = MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(c), 1)
    b.inputs["Metallic"].default_value = met
    b.inputs["Roughness"].default_value = rough
    if em:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                try: b.inputs[k].default_value = (*lin(c), 1); break
                except Exception: pass
        if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = em
    m["rbx_material"] = rm
    return m

ACC = {}  # (bone, mat) -> bmesh (vertices stored in ROBLOX space)

def acc(bone, mat):
    k = (bone, mat)
    if k not in ACC: ACC[k] = bmesh.new()
    return ACC[k]

def _merge(dst, src, M):
    bmesh.ops.transform(src, matrix=M, verts=src.verts)
    vm = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try: dst.faces.new([vm[v] for v in f.verts])
        except ValueError: pass
    src.free()

def Rot(rx=0, ry=0, rz=0):
    return Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix().to_4x4()

def _bevel(bm, b, seg=1):
    if b > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, affect='EDGES', profile=0.5, clamp_overlap=True)

def box(bone, mat, c, s, rot=(0, 0, 0), bevel=0.06, seg=1, taper=None):
    t = bmesh.new(); bmesh.ops.create_cube(t, size=1.0)
    for v in t.verts:
        v.co.x *= s[0]; v.co.y *= s[1]; v.co.z *= s[2]
        if taper:  # (tx, tz) scale of the TOP (y>0) face
            if v.co.y > 0: v.co.x *= taper[0]; v.co.z *= taper[1]
    _bevel(t, min(bevel, min(s)*0.4), seg)
    M = Matrix.Translation(Vector(c)) @ Rot(*rot)
    _merge(acc(bone, mat), t, M)

def cyl(bone, mat, c, axis, r, L, segs=14, r2=None, bevel=0.0, rot=(0, 0, 0)):
    t = bmesh.new()
    bmesh.ops.create_cone(t, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=(r if r2 is None else r2), depth=L)
    _bevel(t, min(bevel, r*0.4, L*0.4), 1)
    A = {"z": Matrix.Identity(4), "y": Rot(90, 0, 0), "x": Rot(0, 90, 0)}[axis]
    M = Matrix.Translation(Vector(c)) @ Rot(*rot) @ A
    _merge(acc(bone, mat), t, M)

def sphere(bone, mat, c, sc, segs=12, rings=8):
    t = bmesh.new()
    try: bmesh.ops.create_uvsphere(t, u_segments=segs, v_segments=rings, radius=1.0)
    except TypeError: bmesh.ops.create_uvsphere(t, u_segments=segs, v_segments=rings, diameter=1.0)
    for v in t.verts: v.co.x *= sc[0]; v.co.y *= sc[1]; v.co.z *= sc[2]
    _merge(acc(bone, mat), t, Matrix.Translation(Vector(c)))

def tube(bone, mat, pts, r=0.07, segs=6):
    for a, b in zip(pts[:-1], pts[1:]):
        a = Vector(a); b = Vector(b); d = b - a; L = d.length
        if L < 1e-4: continue
        q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=L)
        _merge(acc(bone, mat), t, Matrix.Translation((a + b) / 2) @ q)

def bolts(bone, mat, pts, r=0.07, L=0.07, axis="z"):
    for p in pts: cyl(bone, mat, p, axis, r, L, segs=8)

def V(x, y, z): return (x, y, z)

def build(arch):
    ACC.clear()
    d = D[arch]; m = d["m"]
    (W, H_, Dp), (tx, ty, tz) = d["UT"]
    zf = tz - Dp/2   # front face (more negative = front)
    zb = tz + Dp/2
    # ---------------- UPPER TORSO ----------------
    B = "UpperTorso"
    box(B, "GUN", (0, ty+H_*0.16, zf-0.30*m), (W*1.00, H_*0.66, 0.85*m), bevel=0.11)                     # main chest plate
    for sg in (-1, 1):
        box(B, "GUN", (sg*W*0.27, ty+H_*0.30, zf-0.62*m), (W*0.40, H_*0.30, 0.34*m), rot=(-9, sg*7, 0), bevel=0.08)  # pectoral blocks
        box(B, "DARK", (sg*W*0.27, ty-H_*0.07, zf-0.60*m), (W*0.36, H_*0.18, 0.18), bevel=0.04)           # vent housing
        for i in range(4):
            box(B, "GUN", (sg*W*0.27, ty-H_*0.13+i*H_*0.045, zf-0.72*m), (W*0.33, 0.045, 0.07), bevel=0.01)  # vent slats
        box(B, "GUN", (sg*(W/2-0.28), ty+H_/2-0.28, tz), (1.25*m, 0.7*m, Dp*0.96), bevel=0.1)              # shoulder yoke
        box(B, "GUN", (sg*(W/2+0.14), ty-0.05, tz-0.1), (0.34, H_*0.62, Dp*0.72), bevel=0.08)              # flank plate
    cyl(B, "GUN", (0, ty+H_*0.12, zf-0.78*m), "y", 0.16, H_*0.58, segs=10, bevel=0.03)                   # sternum spine
    # V chevron + stripes (Ascendancy DNA)
    for sg in (-1, 1):
        box(B, "AMB", (sg*W*0.115, ty+H_*0.36, zf-0.80*m), (W*0.26, 0.17, 0.06), rot=(0, 0, -sg*30), bevel=0.01)
    for i in range(3):
        box(B, "AMB", (-W*0.42+i*0.28, ty-H_*0.36, zf-0.45*m), (0.12, 0.5, 0.05), rot=(0, 0, 28), bevel=0.01)
        box(B, "AMB", (W*0.42-i*0.28, ty-H_*0.36, zf-0.45*m), (0.12, 0.5, 0.05), rot=(0, 0, -28), bevel=0.01)
    # gorget / neck
    cyl(B, "GUN", (0, ty+H_/2-0.05, tz-0.15), "y", 1.25*m, 0.55, segs=16, r2=1.05*m, bevel=0.05)
    cyl(B, "DARK", (0, ty+H_/2+0.20, tz-0.15), "y", 0.95, 0.5, segs=14, bevel=0.03)
    bolts(B, "DARK", [(math.cos(a)*1.2*m, ty+H_/2+0.24, tz-0.15+math.sin(a)*1.2*m) for a in [i*math.pi/4 for i in range(8)]], 0.07, 0.1, "y")
    # back power pack + cooling fins + stacks + cables
    box(B, "DARK", (0, ty+0.15, zb+0.62*m), (W*0.74, H_*0.92, 1.25*m), bevel=0.1)
    for i in range(7):
        box(B, "GUN", (0, ty-H_*0.38+i*H_*0.125, zb+1.28*m), (W*0.66, 0.08, 0.18), bevel=0.02)
    box(B, "AMB", (0, ty+0.2, zb+1.36*m), (W*0.38, 0.13, 0.05), bevel=0.01)
    for sg in (-1, 1):
        cyl(B, "GUN", (sg*W*0.27, ty+H_/2+0.55, zb+0.7*m), "y", 0.30, 1.7, segs=12, bevel=0.04)
        cyl(B, "AMB", (sg*W*0.27, ty+H_/2+1.42, zb+0.7*m), "y", 0.20, 0.06, segs=10)
        cyl(B, "DARK", (sg*W*0.27, ty+H_/2-0.15, zb+0.7*m), "y", 0.38, 0.22, segs=12)
    tube(B, "DARK", [(-W*0.30, ty+H_*0.45, zb+0.2), (-W*0.34, ty+H_/2+0.25, zb-0.15), (-1.15, ty+H_/2+0.15, tz-0.55)], 0.07)
    tube(B, "DARK", [(W*0.30, ty+H_*0.45, zb+0.2), (W*0.34, ty+H_/2+0.25, zb-0.15), (1.15, ty+H_/2+0.15, tz-0.55)], 0.07)
    # ---------------- LOWER TORSO ----------------
    (LW, LH, LD), (lx, ly, lz) = d["LT"]
    B = "LowerTorso"
    box(B, "GUN", (0, ly+LH*0.28, lz), (LW*1.06, 0.52, LD*1.25), bevel=0.1)                                   # belt
    box(B, "DARK", (0, ly-LH*0.1, lz-LD/2-0.1), (LW*0.42, LH*0.7, 0.3), bevel=0.06)                         # codpiece
    for sg in (-1, 1):
        cyl(B, "DARK", (sg*(LW/2+0.08), ly, lz), "y", 0.2, LH*1.15, segs=10)                                 # hip hydraulics
        box(B, "GUN", (sg*(LW/2-0.15), ly-LH*0.25, lz-LD*0.35), (0.9, LH*0.55, 0.38), rot=(0, sg*10, 0), bevel=0.07)  # hip skirt plate
    box(B, "AMB", (0, ly+LH*0.28, lz-LD*0.62-0.02), (0.5, 0.12, 0.05), bevel=0.01)
    # ---------------- ARMS / LEGS (L = -x, R = +x) ----------------
    for sg, S in ((-1, "L"), (1, "R")):
        (AW, AH, AD), (ax, ay, az) = d["UA"]; ax *= sg
        B = "UpperArm" + S
        sphere(B, "DARK", (ax, ay+AH/2-0.15, az), (AW*0.50, AW*0.50, AW*0.50))                                # shoulder ball
        sphere(B, "GUN", (ax+sg*0.12, ay+AH*0.42, az), (AW*0.86*m, AH*0.22*m, AD*0.74*m), 14, 8)             # pauldron dome
        box(B, "GUN", (ax+sg*(AW/2+0.18), ay+AH*0.08, az), (0.34, AH*0.52, AD*0.82), bevel=0.08)             # outer plate
        box(B, "DARK", (ax+sg*(AW*0.05), ay-AH*0.28, az-AD*0.12), (AW*1.0, 0.22, AD*0.95), bevel=0.05)       # arm band
        for i in range(2):
            box(B, "AMB", (ax+sg*(AW/2+0.19), ay+AH*0.20-i*0.38, az-0.1), (0.05, 0.14, AD*0.6), rot=(sg*0, 0, 0), bevel=0.01)
        cyl(B, "GUN", (ax+sg*0.12, ay+AH*0.52, az), "y", 0.2, 0.14, segs=10)
        (LAW, LAH, LAD), (lx2, ly2, lz2) = d["LA"]; lx2 *= sg
        B = "LowerArm" + S
        cyl(B, "DARK", (lx2, ly2+LAH/2, lz2), "x", LAD*0.72, LAW+0.65, segs=14, bevel=0.03)                  # elbow joint
        cyl(B, "GUN", (lx2+sg*(LAW/2+0.34), ly2+LAH/2, lz2), "x", LAD*0.52, 0.1, segs=12)                    # elbow cap
        box(B, "GUN", (lx2, ly2-LAH*0.06, lz2), (LAW*1.5*m, LAH*0.56, LAD*1.48*m), bevel=0.1, taper=(0.85, 0.85))  # vambrace
        box(B, "AMB", (lx2, ly2-LAH*0.06, lz2-LAD*0.76*m-0.01), (LAW*0.6, 0.1, 0.04), bevel=0.01)
        cyl(B, "DARK", (lx2+sg*(LAW/2+0.22), ly2, lz2), "y", 0.1, LAH*0.8, segs=8)                           # piston
        cyl(B, "GUN", (lx2+sg*(LAW/2+0.22), ly2-LAH*0.28, lz2), "y", 0.15, LAH*0.3, segs=8)
        cyl(B, "DARK", (lx2, ly2-LAH/2+0.08, lz2), "y", LAD*0.66, 0.34, segs=14, bevel=0.02)                 # wrist cuff
        (UW, UH, UD), (ux, uy, uz) = d["UL"]; ux *= sg
        B = "UpperLeg" + S
        sphere(B, "DARK", (ux, uy+UH/2-0.05, uz), (UW*0.58, UW*0.58, UW*0.58))                              # hip ball
        box(B, "GUN", (ux, uy+UH*0.05, uz-UD/2-0.15), (UW*1.25*m, UH*0.64, 0.44), bevel=0.09, taper=(0.9, 1.0))  # thigh plate
        box(B, "GUN", (ux+sg*(UW/2+0.14), uy, uz), (0.3, UH*0.72, UD*0.92), bevel=0.08)                     # outer thigh
        cyl(B, "DARK", (ux, uy, uz+UD/2+0.14), "y", 0.14, UH*0.82, segs=8)                                  # rear piston
        box(B, "AMB", (ux, uy+UH*0.1, uz-UD/2-0.38), (UW*0.5, 0.09, 0.04), bevel=0.01)
        (KW, KH, KD), (kx, ky, kz) = d["LL"]; kx *= sg
        B = "LowerLeg" + S
        cyl(B, "DARK", (kx, ky+KH/2-0.1, kz-0.1), "x", KD*0.58, KW+0.5, segs=14, bevel=0.03)                 # knee joint
        box(B, "GUN", (kx, ky+KH/2-0.05, kz-KD/2-0.12), (KW*1.18, 0.78, 0.55), rot=(-14, 0, 0), bevel=0.1)    # kneecap
        box(B, "GUN", (kx, ky-KH*0.06, kz-KD/2-0.14), (KW*1.3*m, KH*0.72, 0.4), bevel=0.09, taper=(0.82, 1.0))  # shin guard
        for o in (-0.3, 0.3):
            cyl(B, "DARK", (kx+o, ky, kz+KD/2+0.16), "y", 0.12, KH*0.72, segs=8)                            # calf pistons
        box(B, "AMB", (kx, ky+KH*0.18, kz-KD/2-0.35), (KW*0.5, 0.08, 0.04), bevel=0.01)
        (FW, FH, FZ), (fx, fy, fz) = d["F"]; fx *= sg
        B = "Foot" + S
        cyl(B, "DARK", (fx, fy+FH/2+0.05, fz+FZ*0.12), "x", 0.46, FW+0.35, segs=12, bevel=0.02)             # ankle
        box(B, "GUN", (fx, fy+FH*0.08, fz-FZ*0.36), (FW*1.12, FH*0.58, FZ*0.34), bevel=0.09, taper=(0.9, 0.7))  # toe cap
        box(B, "DARK", (fx, fy-FH*0.1, fz+FZ*0.36), (FW*0.95, FH*0.5, FZ*0.22), bevel=0.06)                  # heel
    # ---------------- HEAD ----------------
    (HW, HH, HD), (hx, hy, hz) = d["H"]
    B = "Head"
    box(B, "GUN", (hx, hy+HH*0.46, hz-HD*0.2), (HW*1.28*m, 0.38, HD*0.58), rot=(-9, 0, 0), bevel=0.09)         # brow plate
    box(B, "GUN", (hx, hy+HH/2+0.12, hz+HD*0.02), (0.32, 0.48, HD*0.74), bevel=0.07)                           # crown ridge
    for sg in (-1, 1):
        box(B, "GUN", (hx+sg*(HW/2+0.13), hy-HH*0.02, hz-HD*0.14), (0.28, HH*0.5, HD*0.42), bevel=0.07)       # cheek plate
        cyl(B, "DARK", (hx+sg*(HW/2+0.42), hy+HH*0.14, hz+HD*0.1), "x", 0.34, 0.34, segs=12, bevel=0.02)       # sensor pod
        cyl(B, "AMB", (hx+sg*(HW/2+0.62), hy+HH*0.14, hz+HD*0.1), "x", 0.2, 0.06, segs=10)
    for i in range(4):
        box(B, "DARK", (hx, hy-HH*0.30+i*0.12, hz-HD/2-0.07), (HW*0.62, 0.05, 0.14), bevel=0.01)             # chin grille
    for i in range(4):
        box(B, "DARK", (hx, hy-HH*0.1+i*0.28, hz+HD/2+0.06), (HW*0.7, 0.1, 0.16), bevel=0.02)                # rear cooling fins
    cyl(B, "DARK", (hx+HW*0.32, hy+HH/2+0.78, hz+0.55), "y", 0.05, 1.3, segs=6)                                # antenna
    sphere(B, "AMB", (hx+HW*0.32, hy+HH/2+1.45, hz+0.55), (0.1, 0.1, 0.1), 8, 6)
    tube("Head", "DARK", [(hx-0.5, hy-0.2, hz+HD/2), (hx-0.7, hy-0.9, hz+HD/2+0.3), (-W*0.2, ty+H_/2+0.35, zb+0.1)], 0.06)
    # ---------------- archetype flavour ----------------
    if arch == "Vanguard":
        for sg in (-1, 1):
            box("Head", "GUN", (hx+sg*(HW/2+0.55), hy+HH*0.15, hz-HD*0.3), (0.1, 0.9, 1.5), rot=(0, sg*12, sg*-18), bevel=0.02)
    if arch == "Marksman":
        cyl("Head", "DARK", (hx+HW/2+0.75, hy+HH*0.42, hz-HD*0.38), "z", 0.5, 1.0, segs=14, bevel=0.03)
        cyl("Head", "AMB", (hx+HW/2+0.75, hy+HH*0.42, hz-HD*0.38-0.52), "z", 0.34, 0.05, segs=12)
        cyl("Head", "GUN", (hx+HW/2+0.75, hy+HH*0.42, hz-HD*0.38+0.1), "z", 0.58, 0.18, segs=14)
    if arch == "Heavy":
        box("UpperTorso", "GUN", (0, ty+H_*0.46, zf-0.35), (W*0.92, 0.5, 0.9*m), bevel=0.1)                    # extra upper chest slab
        for sg in (-1, 1):
            cyl("UpperTorso", "DARK", (sg*W*0.32, ty+H_*0.0, zf-0.95*m), "z", 0.5, 0.25, segs=14)             # heat lamps
            cyl("UpperTorso", "AMB", (sg*W*0.32, ty+H_*0.0, zf-1.1*m), "z", 0.34, 0.05, segs=12)
    if arch in ("Commander", "Archon"):
        box("Head", "AMB", (hx, hy+HH/2+0.65, hz), (0.16, 0.9, HD*0.7), bevel=0.02, taper=(1, 0.5))
        cyl("UpperTorso", "AMB", (0, ty+H_*0.30, zf-0.92*m), "z", 0.45, 0.08, segs=16)
        cyl("UpperTorso", "DARK", (0, ty+H_*0.30, zf-0.84*m), "z", 0.6, 0.12, segs=16)
    if arch == "Archon":
        for k, a in enumerate((-28, 0, 28)):
            box("Head", "AMB", (hx+math.sin(math.radians(a))*1.0, hy+HH/2+0.9, hz+0.5), (0.1, 1.1, 0.3), rot=(0, 0, -a), bevel=0.01)
        for i in range(18):
            a = i * 2*math.pi/18
            box("UpperTorso", "DARK", (math.cos(a)*2.2, ty+H_*0.5+math.sin(a)*2.2, zb+1.9), (0.5, 0.18, 0.18), rot=(0, 0, math.degrees(a)+90), bevel=0.02)

def finish(arch):
    """turn ACC into scene objects (Blender coords), return manifest"""
    scn = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.endswith(("__GUN", "__DARK", "__AMB")) or o.name in ("Cube", "Light", "Camera"):
            bpy.data.objects.remove(o, do_unlink=True)
    man = []; tris = 0
    for (bone, mat), bm in sorted(ACC.items()):
        # convert rbx -> blender
        for v in bm.verts:
            x, y, z = v.co; v.co = Vector((x, -z, y))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(32))
        for f in bm.faces: f.smooth = True
        me = bpy.data.meshes.new(f"{bone}__{mat}"); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(f"{bone}__{mat}", me)
        ob.data.materials.append(get_mat(mat))
        scn.collection.objects.link(ob)
        xs = [v.co for v in me.vertices]
        lo = Vector((min(c.x for c in xs), min(c.y for c in xs), min(c.z for c in xs)))
        hi = Vector((max(c.x for c in xs), max(c.y for c in xs), max(c.z for c in xs)))
        c = (lo + hi) / 2; sz = hi - lo
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        man.append(dict(name=ob.name, bone=bone, mat=mat, rbx_center=[c.x, c.z, -c.y], rbx_size=[sz.x, sz.z, sz.y], tris=sum(len(p.vertices)-2 for p in me.polygons)))
    ACC.clear()
    return scn, man, tris

def run(arch):
    build(arch)
    scn, man, tris = finish(arch)
    os.makedirs(os.path.join(OUT, "export"), exist_ok=True)
    json.dump(man, open(os.path.join(OUT, "export", f"droidkit_{arch}_manifest.json"), "w"), indent=1)
    return scn, man, tris
