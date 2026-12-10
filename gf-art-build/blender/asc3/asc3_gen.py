"""asc3_gen: Ascendancy v3 (ivory ceramic + Ascendancy red, reference-sheet direction 2026-12-09).
Derived from asc2_gen (see make_asc3.py). exec(open(path).read(), ns) with ns["ARCH"] in
{Synth, Assault, Infiltrator, Support, Shield, Exo, Officer, Prime} or ns["UNIT"] in {Hound, Drone, Walker}.
Builds collection ASC3_<arch>. Metres, Z up, faces +Y, RIGHT = +X. Human R15 = 1.70 m (5.458 studs) -> K=3.2106.
Part names + joints == RigBuilder contract (HumanoidRootPart.. FootR, Rifle, Glow_*); EnemyAnimClient unchanged.
Machine builders (Hound/Drone/Walker) append part-separated rigid assemblies + build_rig() armature helpers.
"""
import bpy, bmesh, math, sys, importlib
from mathutils import Vector, Matrix

B = r"C:\Users\tnguy\gf-art-build\blender"
if B not in sys.path:
    sys.path.insert(0, B)
import hero_lib as H
importlib.reload(H)
from hero_lib import loft, arcshell, rbox, cyl, sphere, new_bm, to_object, tri_count

V = Vector
K = 5.458 / 1.70          # studs per metre (matches measured default R15)
ARCH = globals().get("ARCH", "Rifleman")

# archetype dimension multipliers vs human (target table) - only Rifleman built in pass 1
_SP = {
    "Rifleman":  dict(hs=1.100/1.125, tw=1.10, td=0.78, PR=1.00, PL=1.22, leg=1.00, wpn="Service",    g2=(.345, -.04)),
    "Vanguard":  dict(hs=1.100/1.125, tw=1.11, td=0.74, PR=0.80, PL=0.92, leg=0.95, wpn="Carbine",    g2=(.250, -.03)),
    "Marksman":  dict(hs=1.120/1.125, tw=1.09, td=0.74, PR=0.88, PL=1.05, leg=0.95, wpn="Lance",      g2=(.420, -.04)),
    "Heavy":     dict(hs=1.150/1.125, tw=1.12, td=0.88, PR=1.42, PL=1.50, leg=1.20, wpn="Suppressor", g2=(.375, -.05)),
    "Commander": dict(hs=1.150/1.125, tw=1.10, td=0.80, PR=1.08, PL=1.32, leg=1.05, wpn="Command",    g2=(.345, -.04)),
    "Archon":    dict(hs=1.215/1.125, tw=1.20, td=0.84, PR=1.45, PL=1.45, leg=1.08, wpn="Command",    g2=(.345, -.04)),
    # asc3 roster (v3 sheet): Synth/Assault/Infiltrator/Support/Shield/Exo/Officer/Prime
    "Synth":      dict(hs=1.100/1.125, tw=1.10, td=0.78, PR=1.00, PL=1.22, leg=1.00, wpn="Service",    g2=(.345, -.04)),
    "Assault":    dict(hs=1.120/1.125, tw=1.18, td=0.84, PR=1.32, PL=1.38, leg=1.02, lift=.08, legw=1.12, wpn="Carbine",    g2=(.300, -.04)),
    "Infiltrator":dict(hs=1.060/1.125, tw=0.94, td=0.68, PR=0.64, PL=0.74, leg=0.98, wpn="Carbine",    g2=(.260, -.03)),
    "Support":    dict(hs=1.110/1.125, tw=1.09, td=0.80, PR=0.98, PL=1.08, leg=1.00, wpn="Service",    g2=(.345, -.04)),
    "Shield":     dict(hs=1.120/1.125, tw=1.16, td=0.86, PR=1.24, PL=0.92, leg=1.03, lift=.03, wpn="Carbine",    g2=(.300, -.04)),
    "Exo":        dict(hs=1.240/1.125, tw=1.38, td=1.02, PR=1.62, PL=1.70, leg=1.26, lift=.60, legw=1.30, wpn="Suppressor", g2=(.380, -.05)),
    "Officer":    dict(hs=1.150/1.125, tw=1.08, td=0.78, PR=1.02, PL=1.10, leg=1.04, lift=.04, wpn="Command",    g2=(.345, -.04)),
    "Prime":      dict(hs=1.380/1.125, tw=1.32, td=0.98, PR=1.55, PL=1.60, leg=1.22, lift=1.05, legw=1.50, wpn="Command",    g2=(.380, -.05)),
}
SP = _SP[ARCH]
TORSO_DEPTH = SP["td"]
PAULDRON_K = globals().get('PAULDRON_K', 0.80)   # v7: pauldrons ~12% smaller
HEAD_K = globals().get('HEAD_K', 1.10)           # v7: helmet ~10% larger so the face reads
TABARD_W = globals().get('TABARD_W', 0.80)       # v7: narrower front drape
DIM = {"Archon": dict(h=1.2, w=1.28, d=1.2), "Rifleman": dict(h=1.10, w=1.18, d=1.15), "Vanguard": dict(h=1.10, w=1.12, d=1.10),
       "Marksman": dict(h=1.12, w=1.14, d=1.12), "Heavy": dict(h=1.15, w=1.30, d=1.25),
       "Commander": dict(h=1.15, w=1.23, d=1.20),
       "Synth": dict(h=1.10, w=1.18, d=1.15), "Assault": dict(h=1.12, w=1.24, d=1.18),
       "Infiltrator": dict(h=1.06, w=1.02, d=1.05), "Support": dict(h=1.11, w=1.18, d=1.22),
       "Shield": dict(h=1.12, w=1.26, d=1.20), "Exo": dict(h=1.30, w=1.48, d=1.35),
       "Officer": dict(h=1.15, w=1.20, d=1.18), "Prime": dict(h=1.35, w=1.42, d=1.32)}[ARCH]


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


PAL = {   # asc3 slots (order fixed, MI): suit=undersuit, plate=ivory ceramic, trim=Ascendancy red paint, strap=gunmetal, skin=pale gray, dark=graphite
    "suit": srgb("#17181A"), "plate": srgb("#CFC6BA"), "trim": srgb("#7C3333"),
    "strap": srgb("#4A4A4E"), "skin": srgb("#9A968E"), "dark": srgb("#232426"),
}
ROUGH = {"suit": 0.85, "plate": 0.48, "trim": 0.55, "strap": 0.42, "skin": 0.52, "dark": 0.50}
METAL = {"suit": 0.0, "plate": 0.05, "trim": 0.15, "strap": 0.75, "skin": 0.35, "dark": 0.60}


def get_mats():
    out = []
    for k in ("suit", "plate", "trim", "strap", "skin", "dark"):
        nm = "ASC3_" + k
        m = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*PAL[k], 1)
        b.inputs["Roughness"].default_value = ROUGH[k]
        b.inputs["Metallic"].default_value = METAL[k]
        out.append(m)
    gm = bpy.data.materials.get("ASC3_glow") or bpy.data.materials.new("ASC3_glow")
    gm.use_nodes = True
    gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = (0.30, 0.012, 0.008, 1)
    gb.inputs["Emission Color"].default_value = (1.0, 0.020, 0.012, 1)
    gb.inputs["Emission Strength"].default_value = 2.2
    gb.inputs["Roughness"].default_value = 0.35
    return out


MI = {"suit": 0, "plate": 1, "trim": 2, "strap": 3, "skin": 4, "dark": 5}

# ------------------------------------------------------------------ geometry helpers
def hull(bm, pts, mat="plate", dis=2.0, bev=0.0105):
    old = set(bm.faces)
    P = [V(p) for p in pts]
    vs = [bm.verts.new(p) for p in P]
    r = bmesh.ops.convex_hull(bm, input=vs, use_existing_faces=False)
    dead = [g for g in r["geom_interior"] if isinstance(g, bmesh.types.BMVert)]
    if dead:
        bmesh.ops.delete(bm, geom=dead, context="VERTS")
    fs = [f for f in bm.faces if f not in old and f.is_valid]
    vv = list({v for f in fs for v in f.verts})
    ee = list({e for f in fs for e in f.edges})
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(dis), verts=vv, edges=ee)
    ext = min(max(p[i] for p in P) - min(p[i] for p in P) for i in range(3))
    b = min(bev, 0.16 * ext)
    if b >= 0.0016:
        fs = [f for f in bm.faces if f not in old and f.is_valid]
        es = list({e for f in fs for e in f.edges if len(e.link_faces) == 2})
        try:
            bmesh.ops.bevel(bm, geom=es, offset=b, segments=1, profile=0.5, affect="EDGES")
        except Exception:
            pass
    mi = MI[mat] if isinstance(mat, str) else mat
    for f in bm.faces:
        if f not in old:
            f.material_index = mi


def sym(pts):
    """expand (x,y,z) list so x>0 points are mirrored to -x (for centre-symmetric hulls)."""
    out = []
    for p in pts:
        out.append(V(p))
        if abs(p[0]) > 1e-6:
            out.append(V((-p[0], p[1], p[2])))
    return out


def mirrored(bm):
    b2 = bm.copy()
    bmesh.ops.scale(b2, vec=(-1, 1, 1), verts=b2.verts[:])
    bmesh.ops.reverse_faces(b2, faces=b2.faces[:])
    return b2


def frame(p0, p1, hint):
    z = (p1 - p0).normalized()
    y = hint - z * hint.dot(z)
    if y.length < 1e-4:
        y = V((0, 1, 0)) - z * z.y
    y.normalize()
    x = y.cross(z)

    def F(a, b, c, o=p0):
        return o + x * a + y * b + z * c
    return F


def prof(p0, p1, rows):
    p0, p1 = V(p0), V(p1)
    return [dict(c=p0.lerp(p1, t), rx=rx, ry=ry, ox=ox, oy=oy, n=n) for (t, rx, ry, ox, oy, n) in
            [(r + (0, 0, 2.0)[len(r) - 3:] if len(r) < 6 else r) if False else (list(r) + [0, 0, 2.2][len(r) - 3:]) for r in rows]]


# ------------------------------------------------------------------ skeleton (metres)
J = {}
HIP_X, KNEE_X, ANK_X = 0.155 * DIM["w"] / 1.18, 0.165 * DIM["w"] / 1.18, 0.168 * DIM["w"] / 1.18
J["HumanoidRootPart"] = V((0, 0, 1.00))
J["LowerTorso"] = V((0, 0, 1.06))
J["UpperTorso"] = V((0, 0, 1.17))
J["Head"] = V((0, 0.0, 1.60))
J["TabardF"] = V((0, 0.21, 1.10)); J["TabardB"] = V((0, -0.19, 1.10)); J["Cape"] = V((0, -0.15, 1.56))
for s, nm in ((1, "Right"), (-1, "Left")):
    J[nm + "UpperLeg"] = V((s * HIP_X, 0.0, 1.03))
    J[nm + "LowerLeg"] = V((s * KNEE_X, 0.055, 0.57))
    J[nm + "Foot"] = V((s * ANK_X, 0.0, 0.115))
LIFT = SP.get("lift", 0.0)
for _k in ("HumanoidRootPart", "LowerTorso", "UpperTorso", "Head", "TabardF", "TabardB", "Cape", "RightUpperLeg", "LeftUpperLeg"):
    J[_k] = J[_k] + V((0, 0, LIFT))
SH = 0.445 * SP['tw']
SH_R, SH_L = V((SH, 0.0, 1.50 + LIFT)), V((-SH, 0.0, 1.50 + LIFT))
HI = ARCH in ("Heavy", "Commander", "Archon", "Exo", "Officer", "Prime", "Shield", "Support")      # high-tier figures get the larger triangle budget (12k vs 8-9k)


def lerp(a, b, t):
    return a + (b - a) * t


def band(bm, F, c, half, rx, ry, mat="strap", n=8):
    """closed armour ring around a limb segment: convex hull of two n-gon rings (cheap, reads as a lame)"""
    pts = []
    for z in (c - half, c + half):
        for k in range(n):
            a_ = 2 * math.pi * k / n + math.pi / n
            pts.append(F(rx * math.cos(a_), ry * math.sin(a_), z))
    hull(bm, pts, mat, bev=0)


def rxu(z):
    """upper-torso half-width at height z (matches the loft rings)"""
    if z < 1.28:
        return lerp(.225, .27, (z - 1.13) / .15)
    if z < 1.43:
        return lerp(.27, .305, (z - 1.28) / .15)
    return lerp(.305, .255, min((z - 1.43) / .13, 1))

L1, L2, HAND = 0.37, 0.355, 0.095

# weapon-hold reference (service rifle; grip centre, forward direction)
RIFLE_D = V((-0.10, 1, -0.03)).normalized()
RIFLE_UP = (V((0, 0, 1)) - RIFLE_D * RIFLE_D.z).normalized()
RIFLE_X = RIFLE_D.cross(RIFLE_UP)
GRIP_A = V((0.165, 0.275, 1.285 + LIFT))            # pistol grip centre = right hand
WOFF = 0.055                                  # weapon origin sits this far above the hand grip centre (local up)
FORE_A = GRIP_A + RIFLE_UP * WOFF + RIFLE_D * SP['g2'][0] + RIFLE_UP * SP['g2'][1]


def two_bone(S0, target, pole, l1=L1, l2=L2):
    d = target - S0
    dist = min(d.length, l1 + l2 - 1e-4)
    dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0))
    pp = pole - dn * pole.dot(dn)
    pp.normalize()
    return S0 + dn * a + pp * h


def solve_arm(shoulder, hand_c, pole):
    f = (hand_c - shoulder).normalized()
    wrist = hand_c - f * HAND
    for _ in range(3):
        elbow = two_bone(shoulder, wrist, pole)
        f = (hand_c - elbow).normalized()
        wrist = hand_c - f * HAND
    elbow = two_bone(shoulder, wrist, pole)
    f = (wrist - elbow).normalized()
    return elbow, wrist, f


ARMS = globals().get("ARMS", "aim")          # "aim" = weapon-ready rest (look/QA); "down" = R15-style arms-down bind pose for the rig
if ARMS == "down":
    _reach = L1 + L2 + HAND - .012
    EL_R, WR_R, F_R = solve_arm(SH_R, SH_R + V((0.045, 0.02, -_reach)), V((0.0, -0.30, -1)))
    EL_L, WR_L, F_L = solve_arm(SH_L, SH_L + V((-0.045, 0.02, -_reach)), V((0.0, -0.30, -1)))
    if ARCH == "Shield":  # left hand grips the shield housing (B4)
        EL_L, WR_L, F_L = solve_arm(SH_L, V((0.06, 0.295, 1.05 + LIFT)), V((-0.3, -0.2, -1)))
else:
    EL_R, WR_R, F_R = solve_arm(SH_R, GRIP_A, V((0.18, -0.30, -1)))
    EL_L, WR_L, F_L = solve_arm(SH_L, FORE_A, V((-0.25, -0.20, -1)))
J["RightUpperArm"], J["RightLowerArm"], J["RightHand"] = SH_R, EL_R, WR_R
J["LeftUpperArm"], J["LeftLowerArm"], J["LeftHand"] = SH_L, EL_L, WR_L
if ARMS == "down":      # weapon rides in the right hand, muzzle forward/down (low carry) instead of floating at chest height
    GRIP_A = WR_R + V((0.0, 0.03, -0.045))
    RIFLE_D = V((0, 1, -0.35)).normalized()
    RIFLE_UP = (V((0, 0, 1)) - RIFLE_D * RIFLE_D.z).normalized()
    RIFLE_X = RIFLE_D.cross(RIFLE_UP)
J["Rifle"] = GRIP_A

PARENT = {
    "HumanoidRootPart": None, "LowerTorso": "HumanoidRootPart", "UpperTorso": "LowerTorso", "Head": "UpperTorso",
    "RightUpperArm": "UpperTorso", "RightLowerArm": "RightUpperArm", "RightHand": "RightLowerArm",
    "LeftUpperArm": "UpperTorso", "LeftLowerArm": "LeftUpperArm", "LeftHand": "LeftLowerArm",
    "Rifle": "RightHand",
    "RightUpperLeg": "LowerTorso", "RightLowerLeg": "RightUpperLeg", "RightFoot": "RightLowerLeg",
    "LeftUpperLeg": "LowerTorso", "LeftLowerLeg": "LeftUpperLeg", "LeftFoot": "LeftLowerLeg",
}


def rings_along(p0, p1, rows, n=2.2):
    p0, p1 = V(p0), V(p1)
    out = []
    for r in rows:
        t, rx, ry = r[0], r[1], r[2]
        ox = r[3] if len(r) > 3 else 0.0
        oy = r[4] if len(r) > 4 else 0.0
        nn = r[5] if len(r) > 5 else n
        out.append(dict(c=p0.lerp(p1, t), rx=rx, ry=ry, ox=ox, oy=oy, n=nn))
    return out


def ball(bm, c, r, mat="suit", sq=1.0):
    """rotation-invariant joint ball (flex-suit) so limbs never open a gap when they bend"""
    c = V(c)
    rings = []
    for t in (-.92, -.55, 0.0, .55, .92):
        rr = r * math.sqrt(1 - t * t)
        rings.append(dict(c=c + V((0, 0, t * r * sq)), rx=rr, ry=rr, n=2.0))
    loft(bm, rings, segs=8, mat=MI[mat])


# ------------------------------------------------------------------ torso
def part_torso():
    parts = {}
    # ---------- upper torso
    bm = new_bm()
    loft(bm, [dict(c=V((0, 0.0, z)), rx=rx, ry=ry, oy=oy, n=2.6) for (z, rx, ry, oy) in
              [(1.13, .225, .150, 0.0), (1.28, .270, .185, 0.01), (1.43, .305, .205, 0.01), (1.56, .255, .170, 0.0), (1.64, .130, .120, 0.0)]],
         segs=8, mat=MI["suit"])
    # V chest plate (obsidian) with raised keel
    for s_ in (1, -1):
        hull(bm, [(s_ * .31, .125, 1.585), (s_ * .275, .205, 1.565), (s_ * .335, .165, 1.45), (s_ * .225, .195, 1.34),
                  (s_ * .020, .222, 1.34), (s_ * .020, .282, 1.47), (s_ * .020, .252, 1.585)], "plate", bev=.012)
    for z0, w in ((1.262, .185), (1.292, .205), (1.322, .222)):
        hull(bm, sym([(w, .130, z0), (w, .185, z0), (0, .215, z0), (w - .012, .135, z0 + .026), (w - .012, .192, z0 + .026), (0, .222, z0 + .026)]), "strap", bev=.004)
    hull(bm, [(-.022, .205, 1.27), (.022, .205, 1.27), (-.022, .212, 1.60), (.022, .212, 1.60)], "dark", bev=0)  # centre channel
    # lower sternum plate
    hull(bm, sym([(.17, .180, 1.265), (.13, .205, 1.215), (0, .215, 1.20), (0, .225, 1.28)]), "strap")
    # bronze keel strip + ivory ceramic collar-bone plaques
    hull(bm, [(-.012, .282, 1.30), (.012, .282, 1.30), (-.012, .292, 1.47), (.012, .292, 1.47), (0, .256, 1.24), (0, .30, 1.49)], "trim")
    for s in (1, -1):
        hull(bm, [(s * .075, .223, 1.545), (s * .205, .190, 1.545), (s * .215, .208, 1.50), (s * .095, .245, 1.48), (s * .08, .235, 1.51)], "skin")
        # shoulder-line plate bridging into pauldron
        hull(bm, [(s * .16, .08, 1.62), (s * .34, .06, 1.585), (s * .35, -.07, 1.575), (s * .16, -.09, 1.62), (s * .14, .10, 1.585)], "plate")
    # back plate + spine ridge
    hull(bm, sym([(.30, -.115, 1.575), (.325, -.18, 1.46), (.20, -.17, 1.26), (0, -.215, 1.40), (0, -.20, 1.58)]), "plate")
    hull(bm, [(-.02, -.20, 1.28), (.02, -.20, 1.28), (-.02, -.235, 1.55), (.02, -.235, 1.55), (0, -.225, 1.20)], "dark")
    # gorget / collar (tall armoured neck)
    loft(bm, [dict(c=V((0, 0.0, z)), rx=rx, ry=ry, oy=oy, n=2.6) for (z, rx, ry, oy) in
              [(1.57, .155, .140, 0), (1.64, .150, .135, 0), (1.70, .125, .115, 0)]], segs=8, mat=MI["plate"], cap0=False, cap1=True)
    hull(bm, sym([(.10, .12, 1.62), (.14, .08, 1.66), (.07, .17, 1.665), (0, .165, 1.60), (.0, .15, 1.70)]), "strap")
    # abdomen lames (flex plates)
    for z, w in ((1.215, .205), (1.255, .215)):
        hull(bm, sym([(w, .125, z), (w - .01, .165, z), (w, .12, z + .035), (w - .01, .16, z + .035), (0, .17, z), (0, .17, z + .035)]), "strap")
    # comms / equipment module on the back + ammo cell pouch
    hull(bm, sym([(.11, -.225, 1.50), (.11, -.31, 1.47), (.095, -.31, 1.30), (.11, -.22, 1.28)]), "plate")
    hull(bm, sym([(.05, -.31, 1.60), (.05, -.33, 1.47), (.045, -.30, 1.45)]), "trim")
    # --- detail pass: side rib lames, raised back lames, bronze edge lines on the chest V
    for s_ in (1, -1):
        for z in ((1.19, 1.25, 1.31, 1.37, 1.43) if HI else (1.20, 1.28, 1.36)):
            r = rxu(z)
            hull(bm, [(s_ * (r * .92 + .004), .10, z), (s_ * (r + .016), .0, z + .004), (s_ * (r * .92 + .004), -.10, z),
                      (s_ * (r * .92 + .004), .10, z + .034), (s_ * (r + .016), .0, z + .038), (s_ * (r * .92 + .004), -.10, z + .034)], "strap", bev=.004)
        for (a_, b_) in (((.31, .128, 1.58), (.335, .168, 1.45)), ((.335, .168, 1.45), (.19, .188, 1.255))):
            A_, B_ = V((s_ * a_[0], a_[1], a_[2])), V((s_ * b_[0], b_[1], b_[2]))
            hull(bm, [A_, B_, A_ + V((0, .010, 0)), B_ + V((0, .010, 0)), A_ + V((s_ * -.008, .004, 0)), B_ + V((s_ * -.008, .004, 0))], "trim", bev=0)
    for z in ((1.30, 1.36, 1.42, 1.48, 1.54) if HI else (1.32, 1.42, 1.52)):
        hull(bm, sym([(.20, -.165, z), (0, -.218, z), (.20, -.192, z), (0, -.238, z), (.20, -.165, z + .03), (0, -.218, z + .03), (.20, -.192, z + .03), (0, -.238, z + .03)]), "plate", bev=0)
    parts["UpperTorso"] = bm
    # glow gem + back sensor
    g = new_bm()
    hull(g, [(-.035, -.33, 1.55), (.035, -.33, 1.55), (-.035, -.335, 1.56), (.035, -.335, 1.56), (0, -.30, 1.555)], 0)
    parts["Glow_UpperTorso"] = g
    # ---------- lower torso (pelvis)
    bm = new_bm()
    loft(bm, [dict(c=V((0, 0.0, z)), rx=rx, ry=ry, n=2.6) for (z, rx, ry) in
              [(0.93, .205, .150), (1.00, .275, .190), (1.10, .285, .190), (1.18, .240, .165)]], segs=8, mat=MI["suit"])
    # belt
    loft(bm, [dict(c=V((0, 0.0, z)), rx=rx, ry=ry, n=2.8) for (z, rx, ry) in
              [(1.115, .300, .205), (1.175, .300, .205)]], segs=8, mat=MI["strap"], cap0=True, cap1=True)
    hull(bm, sym([(.045, .205, 1.112), (.045, .225, 1.175), (0, .23, 1.175), (0, .23, 1.112)]), "strap")      # buckle
    # hip plates
    for s in (1, -1):
        hull(bm, [(s * .27, .10, 1.10), (s * .335, .02, 1.07), (s * .335, -.08, 1.07), (s * .27, -.12, 1.10), (s * .26, .10, .95), (s * .30, 0.0, .92), (s * .26, -.11, .95)], "plate")
        hull(bm, [(s * .20, .18, 1.10), (s * .27, .13, 1.10), (s * .24, .17, .985), (s * .19, .19, .99)], "dark")  # pouch front
    # groin / tabard (short, rigid cloth in violet-gray)
    tf, tb = new_bm(), new_bm()     # separate hinged parts: front tabard (belt hinge) and rear skirt
    hull(tf, sym([(.095, .205, 1.10), (.07, .215, .80), (0, .225, .78), (0, .22, 1.10)]), "strap")
    hull(tf, sym([(.075, .215, 0.80), (.0, .232, 0.77), (.0, .226, 0.73)]), "trim")
    hull(tb, sym([(.15, -.17, 1.10), (.12, -.20, .88), (0, -.22, .86), (0, -.20, 1.10)]), "plate")
    # --- detail pass: belt studs, hip lames, tabard side panels
    for x in (-.21, -.12, .12, .21):
        yb = .205 * (1 - (abs(x) / .3) ** 2.8) ** (1 / 2.8) + .004
        hull(bm, [(x - .010, yb - .004, 1.133), (x + .010, yb - .004, 1.133), (x - .010, yb + .010, 1.133), (x + .010, yb + .010, 1.133),
                  (x - .010, yb - .004, 1.157), (x + .010, yb - .004, 1.157), (x - .010, yb + .010, 1.157), (x + .010, yb + .010, 1.157)], "trim", bev=0)
    for s_ in (1, -1):
        for k, z in enumerate((1.075, 1.035, .995) if HI else (1.06, 1.015)):
            hull(bm, [(s_ * .27, .10, z), (s_ * .315, .02, z), (s_ * .315, -.08, z), (s_ * .27, -.12, z),
                      (s_ * .26, .10, z - .05), (s_ * .295, .0, z - .052), (s_ * .26, -.11, z - .05)], "strap" if k % 2 else "plate", bev=.004)
        hull(tf, [(s_ * .10, .210, 1.08), (s_ * .19, .190, 1.07), (s_ * .17, .205, .99), (s_ * .10, .218, .98),
                  (s_ * .10, .226, 1.08), (s_ * .19, .206, 1.07), (s_ * .17, .219, .99), (s_ * .10, .232, .98)], "plate", bev=.005)
    parts["LowerTorso"] = bm
    parts["TabardF"], parts["TabardB"] = tf, tb
    return parts


# ------------------------------------------------------------------ head / helmet
def part_head():
    bm = new_bm()
    # skull shell
    loft(bm, [dict(c=V((0, oy, z)), rx=rx, ry=ry, n=2.5) for (z, rx, ry, oy) in
              [(1.585, .085, .095, .02), (1.625, .118, .135, .025), (1.70, .138, .168, .015), (1.79, .130, .162, 0.0),
               (1.855, .098, .125, -.015), (1.885, .045, .060, -.03)]], segs=8, mat=MI["plate"])
    # faceplate: angular beak wedge (violet-gray), forward of the skull
    hull(bm, sym([(.108, .120, 1.800), (.088, .205, 1.762), (.040, .235, 1.735), (.075, .185, 1.652), (.032, .22, 1.628), (.10, .12, 1.64)]), "plate")
    # brow
    hull(bm, sym([(.125, .095, 1.805), (.105, .215, 1.775), (.0, .24, 1.768), (.125, .09, 1.77), (.0, .235, 1.80)]), "plate")
    # cheek guards (obsidian) + bronze edge strip
    for s in (1, -1):
        hull(bm, [(s * .135, .02, 1.74), (s * .145, .10, 1.72), (s * .118, .18, 1.66), (s * .125, .03, 1.60), (s * .105, .11, 1.60)], "plate")
        hull(bm, [(s * .146, .03, 1.745), (s * .150, .10, 1.725), (s * .147, .10, 1.715), (s * .143, .03, 1.735)], "trim")
        # (v8: floating side sensor pod removed)
    # (v7: occipital fin + horns removed - owner: no spikes)
    # --- detail pass: rear vent slats, cheek vent slits, brow lame
    for z in (1.70, 1.73, 1.76):
        hull(bm, sym([(.055, -.150, z), (0, -.168, z), (.055, -.146, z + .014), (0, -.164, z + .014), (.055, -.168, z), (0, -.176, z), (0, -.176, z + .014)]), "dark", bev=0)
    for s_ in (1, -1):
        for k in range(3):
            hull(bm, [(s_ * .132, .115 - .028 * k, 1.718 - .018 * k), (s_ * .146, .110 - .028 * k, 1.718 - .018 * k), (s_ * .132, .118 - .028 * k, 1.700 - .018 * k), (s_ * .146, .113 - .028 * k, 1.700 - .018 * k)], "dark", bev=0)
    hull(bm, sym([(.118, .098, 1.826), (.10, .205, 1.795), (0, .232, 1.790), (.12, .095, 1.812), (.10, .202, 1.781), (0, .229, 1.776)]), "trim" if HI else "strap", bev=0)
    # chin / jaw
    hull(bm, sym([(.07, .17, 1.655), (.05, .195, 1.625), (0, .21, 1.60), (.06, .09, 1.585), (0, .12, 1.57)]), "dark")
    g = new_bm()
    # violet visor: narrow V slit across the faceplate
    hull(g, [(-.095, .200, 1.770), (.095, .200, 1.770), (-.095, .200, 1.738), (.095, .200, 1.738), (-.05, .230, 1.770), (.05, .230, 1.770), (-.05, .230, 1.738), (.05, .230, 1.738), (0, .242, 1.766), (0, .242, 1.742)], 0)
    return {"Head": bm, "Glow_Head": g}


# ------------------------------------------------------------------ limbs
def part_arm(side, el, wr, hnd_dir):
    s = 1 if side == "Right" else -1
    sh = SH_R if s > 0 else SH_L
    parts = {}
    # upper arm
    bm = new_bm()
    loft(bm, rings_along(sh, el, [(-.12, .088, .092), (0, .095, .098), (.35, .092, .095), (.75, .078, .080), (1.0, .068, .070), (1.08, .062, .064)]),
         segs=8, mat=MI["suit"])
    F = frame(sh, el, V((s * 1.0, 0.25, 0.1)))
    LU = (el - sh).length
    # bicep plate (outer face)
    hull(bm, [F(-.07, .105, .12 * LU), F(.07, .105, .12 * LU), F(-.06, .115, .62 * LU), F(.06, .115, .62 * LU), F(0, .12, .8 * LU), F(-.08, .09, .12 * LU), F(.08, .09, .12 * LU)], "plate") if False else None
    hull(bm, [F(-.085, .0, .18 * LU), F(.085, .0, .18 * LU), F(-.07, .0, .70 * LU), F(.07, .0, .70 * LU),
              F(-.06, .118, .22 * LU), F(.06, .118, .22 * LU), F(-.05, .112, .66 * LU), F(.05, .112, .66 * LU)], "plate")
    # elbow cup (big, angular)
    FE = frame(el, wr, V((s * 0.3, -0.3, 1.0)))
    hull(bm, [FE(-.075, -.085, -.07), FE(.075, -.085, -.07), FE(-.065, -.125, .02), FE(.065, -.125, .02), FE(0, -.145, .0),
              FE(-.07, -.06, .10), FE(.07, -.06, .10), FE(0, -.03, -.10)], "strap")
    hull(bm, [FE(-.012, -.14, -.045), FE(.012, -.14, -.045), FE(-.012, -.152, .0), FE(.012, -.152, .0), FE(0, -.12, .03)], "trim")
    # PAULDRON: 3 nested domed lames that drape down over the arm. R compact, L (support side) larger (board: leading pauldron biggest)
    big = (SP['PR'] if s > 0 else SP['PL']) * PAULDRON_K
    def cap(cz, rx, ry, drop, apex, mat, inset=0.0):
        """half-ellipsoid dome over the shoulder joint: 2 rim rings x 8 angles + apex, torso side shortened"""
        c0 = sh + V((s * inset, 0, cz))
        pts = []
        for k in range(8):                      # rim, chamfered octagon
            a_ = k * math.pi / 4 + math.pi / 8
            ca, sa = math.cos(a_), math.sin(a_)
            inner = ca < 0
            pts.append(c0 + V((s * ca * rx * (0.35 if inner else 1.0), sa * ry, -drop * (0.45 if inner else 1.0))))
        for k in range(8):                      # shoulder line, 78%
            a_ = k * math.pi / 4 + math.pi / 8
            ca, sa = math.cos(a_), math.sin(a_)
            inner = ca < 0
            pts.append(c0 + V((s * ca * rx * .78 * (0.35 if inner else 1.0), sa * ry * .78, -drop * .15)))
        for k in range(6):                      # flat top plateau
            a_ = k * math.pi / 3
            pts.append(c0 + V((s * math.cos(a_) * rx * .42, math.sin(a_) * ry * .42, apex)))
        hull(bm, pts, mat, bev=0.013)
    cap(0.105 * big ** 0.3, .150 * big, .150 * big, .120 * big, .032 * big, "plate")
    cap(0.050, .185 * big, .160 * big, .200 * big, .040, "strap", 0.008)
    cap(-0.005, .215 * big, .155 * big, .290 * big, .020, "plate", 0.016)
    if HI:
        cap(-0.062, .235 * big, .165 * big, .360 * big, .010, "strap", 0.024)
    # bronze rim band hugging the lower edge of the middle lame (follows the dome, no protruding bar)
    _c0 = sh + V((s * 0.008, 0, 0.050)); _rx, _ry, _z0 = .185 * big, .160 * big, -.200 * big
    _pts = []
    for _d in (-70, -35, 0, 35, 70):
        _a = math.radians(_d)
        for _k, _zz in ((1.03, 0.0), (1.03, 0.016), (0.95, 0.0), (0.95, 0.016)):
            _pts.append(_c0 + V((s * math.cos(_a) * _rx * _k, math.sin(_a) * _ry * _k, _z0 + _zz)))
    hull(bm, _pts, "trim", bev=0)
    for t in (.36, .48, .60) if HI else (.42, .56):
        band(bm, F, t * LU, .013, .108 - .03 * t, .112 - .03 * t, "strap")
    parts[side + "UpperArm"] = bm
    # forearm
    bm = new_bm()
    loft(bm, rings_along(el, wr, [(-.10, .068, .070), (0, .074, .076), (.30, .074, .076), (.8, .060, .062), (1.0, .056, .058), (1.05, .054, .056)]),
         segs=8, mat=MI["suit"])
    F = frame(el, wr, V((s * 0.25, 0.0, 1.0)))
    LF = (wr - el).length
    # vambrace: big angular guard on the upper/outer face
    hull(bm, [F(-.092, -.035, .08 * LF), F(.092, -.035, .08 * LF), F(-.075, -.045, .92 * LF), F(.075, -.045, .92 * LF),
              F(-.07, .100, .22 * LF), F(.07, .100, .22 * LF), F(-.055, .085, .88 * LF), F(.055, .085, .88 * LF), F(0, .120, .50 * LF)], "plate")
    hull(bm, [F(-.045, .115, .30 * LF), F(.045, .115, .30 * LF), F(-.04, .098, .78 * LF), F(.04, .098, .78 * LF), F(0, .13, .5 * LF), F(0, .12, .2 * LF)], "strap")
    hull(bm, [F(-.012, .128, .18 * LF), F(.012, .128, .18 * LF), F(-.012, .13, .85 * LF), F(.012, .13, .85 * LF), F(0, .14, .5 * LF)], "trim")
    # wrist cuff
    hull(bm, [F(-.075, -.075, .88 * LF), F(.075, -.075, .88 * LF), F(-.075, .075, .88 * LF), F(.075, .075, .88 * LF), F(-.06, -.06, 1.04 * LF), F(.06, -.06, 1.04 * LF), F(-.06, .06, 1.04 * LF), F(.06, .06, 1.04 * LF)], "dark")
    for t in (.38, .49, .60, .71) if HI else (.42, .56, .70):
        band(bm, F, t * LF, .012, .090 - .02 * t, .092 - .02 * t, "plate" if HI else "strap")
    ball(bm, el, .074)
    ball(bm, wr, .056)
    parts[side + "LowerArm"] = bm
    return parts


def part_hand(side, wr, fdir, grip):
    """Large mechanical glove gripping a rifle: palm slab, curled finger block, thumb, back-of-hand plate."""
    s = 1 if side == "Right" else -1
    bm = new_bm()
    F = frame(wr, wr + fdir * HAND * 2, grip)   # z = along forearm, y = toward 'knuckle side'
    hull(bm, [F(-.058, -.052, 0), F(.058, -.052, 0), F(-.062, -.052, .095), F(.062, -.052, .095), F(-.062, .052, .095), F(.062, .052, .095), F(-.055, .056, 0), F(.055, .056, 0)], "dark")
    # knuckle plate
    hull(bm, [F(-.06, .056, .01), F(.06, .056, .01), F(-.064, .060, .10), F(.064, .060, .10), F(-.05, .075, .05), F(.05, .075, .05)], "plate")
    # curled fingers
    for k, x in enumerate((-.045, -.015, .015, .045)):
        hull(bm, [F(x - .0125, .05, .09), F(x + .0125, .05, .09), F(x - .0125, .075, .135), F(x + .0125, .075, .135),
                  F(x - .0125, .02, .150), F(x + .0125, .02, .150), F(x - .0125, -.02, .125), F(x + .0125, -.02, .125)], "dark")
    # thumb
    hull(bm, [F(s * -.062, -.01, .02), F(s * -.085, -.02, .06), F(s * -.075, -.04, .11), F(s * -.058, -.03, .08), F(s * -.06, .02, .05)], "dark")
    for k, x in enumerate((-.045, -.015, .015, .045)):   # knuckle studs
        hull(bm, [F(x - .009, .066, .105), F(x + .009, .066, .105), F(x - .009, .082, .115), F(x + .009, .082, .115), F(x, .076, .090)], "trim" if HI else "plate", bev=0)
    hull(bm, [F(-.066, -.054, -.012), F(.066, -.054, -.012), F(-.066, .058, -.012), F(.066, .058, -.012), F(-.062, -.052, .018), F(.062, -.052, .018), F(-.062, .056, .018), F(.062, .056, .018)], "plate", bev=0)
    return {side + "Hand": bm}


def part_legs(s_=1):
    nm = "Right"
    hip, knee, ank = J["RightUpperLeg"], J["RightLowerLeg"], J["RightFoot"]
    parts = {}
    LU = (knee - hip).length
    # ---- thigh
    bm = new_bm()
    loft(bm, rings_along(hip, knee, [(-.04, .094, .106), (0, .108, .118), (.30, .120, .132), (.70, .102, .112), (1.0, .082, .088), (1.025, .078, .084)]),
         segs=8, mat=MI["suit"])
    F = frame(hip, knee, V((0, 1, 0)))
    # front thigh plate with centre ridge
    hull(bm, [F(-.100, .115, .10 * LU), F(.100, .115, .10 * LU), F(-.088, .122, .86 * LU), F(.088, .122, .86 * LU),
              F(0, .156, .45 * LU), F(0, .150, .12 * LU), F(-.11, .05, .16 * LU), F(.11, .05, .16 * LU), F(-.098, .06, .80 * LU), F(.098, .06, .80 * LU)], "plate")
    hull(bm, [F(-.010, .158, .20 * LU), F(.010, .158, .20 * LU), F(0, .162, .45 * LU), F(0, .126, .84 * LU)], "trim")
    # outer thigh armour + equipment pocket
    hull(bm, [F(.118, .07, .12 * LU), F(.135, .02, .12 * LU), F(.135, -.04, .12 * LU), F(.12, -.08, .12 * LU), F(.118, .07, .62 * LU), F(.135, .02, .62 * LU), F(.135, -.04, .62 * LU)], "strap")
    # rear hamstring guard
    hull(bm, [F(-.09, -.12, .12 * LU), F(.09, -.12, .12 * LU), F(-.07, -.11, .60 * LU), F(.07, -.11, .60 * LU), F(0, -.138, .38 * LU)], "plate")
    for t in (.36, .48, .60) if HI else (.42, .56):
        band(bm, F, t * LU, .014, lerp(.120, .102, (t - .3) / .4) + .012, lerp(.132, .112, (t - .3) / .4) + .012, "strap")
    for k, t in enumerate((.20, .31, .42, .53)):      # outer thigh armour lames (kept clear of the knee)
        hull(bm, [F(.118, .08, t * LU), F(.150, .02, t * LU), F(.150, -.05, t * LU), F(.118, -.09, t * LU),
                  F(.118, .08, (t + .08) * LU), F(.150, .02, (t + .08) * LU), F(.150, -.05, (t + .08) * LU)], "plate" if k % 2 else "strap", bev=0)
    parts["RightUpperLeg"] = bm
    # ---- lower leg
    bm = new_bm()
    LL = (ank - knee).length
    loft(bm, rings_along(knee, ank, [(-.025, .080, .086), (0, .084, .090), (.20, .092, .104, 0, -.012), (.55, .076, .090, 0, -.008), (.90, .058, .066), (1.0, .056, .064)]),
         segs=8, mat=MI["suit"])
    F = frame(knee, ank, V((0, 1, 0)))
    # big knee cup + side discs
    hull(bm, [F(-.085, .085, .0), F(.085, .085, .0), F(-.088, .125, .08 * LL), F(.088, .125, .08 * LL), F(0, .162, .02 * LL), F(0, .15, .13 * LL),
              F(-.07, .08, -.075 * LL), F(.07, .08, -.075 * LL), F(0, .125, -.085 * LL)], "plate")
    hull(bm, [F(-.012, .165, .0), F(.012, .165, .0), F(-.012, .17, .05 * LL), F(.012, .17, .05 * LL), F(0, .15, -.045 * LL)], "trim")
    for sx in (1, -1):
        hull(bm, [F(sx * .09, .02, -.03 * LL), F(sx * .115, .02, -.0), F(sx * .115, -.02, -.0), F(sx * .09, -.02, -.03 * LL), F(sx * .115, .0, .09 * LL), F(sx * .09, .0, .10 * LL)], "dark")
    # shin guard (greave) flaring at the ankle
    hull(bm, [F(-.082, .090, .18 * LL), F(.082, .090, .18 * LL), F(-.075, .084, .86 * LL), F(.075, .084, .86 * LL),
              F(0, .138, .30 * LL), F(0, .118, .80 * LL), F(-.098, .03, .22 * LL), F(.098, .03, .22 * LL), F(-.088, .035, .84 * LL), F(.088, .035, .84 * LL)], "plate")
    hull(bm, [F(-.045, .136, .34 * LL), F(.045, .136, .34 * LL), F(0, .146, .5 * LL), F(0, .125, .75 * LL), F(-.035, .12, .72 * LL), F(.035, .12, .72 * LL)], "strap")
    # calf guard
    hull(bm, [F(-.07, -.075, .26 * LL), F(.07, -.075, .26 * LL), F(0, -.11, .36 * LL), F(-.055, -.065, .62 * LL), F(.055, -.065, .62 * LL), F(0, -.092, .48 * LL)], "plate")
    for t in (.36, .47, .58, .69, .80):                 # greave ribs
        yy = lerp(.128, .104, (t - .3) / .5)
        yz = lerp(.146, .122, (t - .3) / .5)
        hull(bm, [F(-.060, yy, t * LL), F(.060, yy, t * LL), F(0, yz, t * LL),
                  F(-.058, yy - .002, (t + .05) * LL), F(.058, yy - .002, (t + .05) * LL), F(0, yz - .002, (t + .05) * LL)], "dark" if HI else "trim", bev=0)
    band(bm, F, .90 * LL, .020, .076, .082, "plate")
    if HI:
        spike(bm, F(0, .160, .02 * LL), F(0, .215, -.01 * LL), .016, "trim")
    ball(bm, knee, .092)
    parts["RightLowerLeg"] = bm
    # ---- boot
    bm = new_bm()
    g0 = ank - V((0, 0, 0.115))   # ground point under ankle
    cx, cy = g0.x, g0.y
    prof_b = [(-0.115, .105, .052), (-0.060, .150, .062), (0.020, .135, .068), (0.110, .105, .072), (0.200, .075, .068), (0.275, .052, .052), (0.300, .040, .036)]
    loft(bm, [dict(c=V((cx, cy + dy, 0.0 + h / 2 + 0.02)), rx=rx, ry=h / 2, n=2.8) for (dy, h, rx) in prof_b], segs=8, fwd=V((0, 0, 1)), mat=MI["dark"])
    # ankle shaft + cuff
    loft(bm, [dict(c=V((cx, cy - 0.012, z)), rx=rx, ry=ry, n=2.4) for (z, rx, ry) in [(0.10, .068, .075), (0.17, .066, .074), (0.225, .070, .078)]], segs=8, mat=MI["dark"])
    # toe cap + heel block
    hull(bm, [(cx - .056, cy + .19, .02), (cx + .056, cy + .19, .02), (cx - .05, cy + .29, .02), (cx + .05, cy + .29, .02), (cx - .05, cy + .17, .105), (cx + .05, cy + .17, .105), (cx, cy + .26, .075)], "plate")
    hull(bm, [(cx - .066, cy - .115, .0), (cx + .066, cy - .115, .0), (cx - .066, cy - .115, .09), (cx + .066, cy - .115, .09), (cx - .06, cy - .04, .0), (cx + .06, cy - .04, .0)], "strap")
    # sole
    hull(bm, [(cx - .074, cy - .125, 0.0), (cx + .074, cy - .125, 0.0), (cx - .074, cy + .12, 0), (cx + .074, cy + .12, 0), (cx - .056, cy + .30, 0), (cx + .056, cy + .30, 0),
              (cx - .076, cy - .125, .03), (cx + .076, cy - .125, .03), (cx - .076, cy + .12, .03), (cx + .076, cy + .12, .03), (cx - .058, cy + .30, .03), (cx + .058, cy + .30, .03)], "strap")
    # ankle armour wings
    for sx in (1, -1):
        hull(bm, [(cx + sx * .07, cy - .02, .09), (cx + sx * .105, cy - .02, .13), (cx + sx * .105, cy + .05, .13), (cx + sx * .07, cy + .06, .09), (cx + sx * .10, cy + .015, .19)], "plate")
    for k in range(3):                                  # toe lames + heel spur
        hull(bm, [(cx - .052 + .004 * k, cy + .165 + .028 * k, .095 - .012 * k), (cx + .052 - .004 * k, cy + .165 + .028 * k, .095 - .012 * k),
                  (cx - .050 + .004 * k, cy + .190 + .028 * k, .085 - .012 * k), (cx + .050 - .004 * k, cy + .190 + .028 * k, .085 - .012 * k),
                  (cx - .052 + .004 * k, cy + .165 + .028 * k, .112 - .012 * k), (cx + .052 - .004 * k, cy + .165 + .028 * k, .112 - .012 * k)], "strap", bev=0)
    ball(bm, ank, .064)
    parts["RightFoot"] = bm
    return parts


# ------------------------------------------------------------------ placeholder rifle (real service rifle is its own asset, next pass)
def part_rifle():
    """v3 standardized energy rifle (sheet: long black rifle, red energy strip along the barrel side)."""
    bm = new_bm()
    F = frame(GRIP_A, GRIP_A + RIFLE_D, RIFLE_UP)
    def BX(a0, a1, b0, b1, c0, c1, mat):
        hull(bm, [F(a0, b0, c0), F(a1, b0, c0), F(a0, b1, c0), F(a1, b1, c0),
                  F(a0, b0, c1), F(a1, b0, c1), F(a0, b1, c1), F(a1, b1, c1)], mat, bev=0.004)
    BX(-.032, .032, -.045, .055, -.16, .30, "dark")      # receiver
    BX(-.026, .026, -.01, .075, -.02, .10, "strap")     # upper rail housing
    BX(-.034, .034, .055, .095, .06, .16, "plate")      # carry block / sight base
    BX(-.008, .008, .095, .13, .08, .14, "dark")        # rear sight post
    hull(bm, [F(-.020, .0, .28), F(.020, .0, .28), F(-.020, .055, .28), F(.020, .055, .28),
              F(-.016, .012, .72), F(.016, .012, .72), F(-.016, .045, .72), F(.016, .045, .72)], "dark", bev=0.003)  # barrel taper
    BX(-.030, .030, -.015, .065, .30, .52, "strap")     # barrel shroud
    BX(-.024, .024, .0, .05, .52, .66, "dark")          # muzzle extension
    BX(-.024, .024, -.055, -.045, -.30, -.14, "dark")   # stock (below/behind receiver line)
    BX(-.020, .020, -.10, -.02, .06, .17, "dark")       # energy cell magazine
    BX(-.018, .018, -.07, .03, -.10, -.045, "strap")    # pistol grip
    BX(-.042, -.020, .0, .05, .18, .26, "plate")        # side armour cheek (left)
    BX(.020, .042, .0, .05, .18, .26, "plate")         # side armour cheek (right)
    g = new_bm()
    hull(g, [F(.043, .012, .08), F(.045, .012, .08), F(.043, .040, .08), F(.045, .040, .08),
             F(.043, .012, .58), F(.045, .012, .58), F(.043, .040, .58), F(.045, .040, .58)], 0, bev=0)  # energy strip, barrel side
    hull(g, [F(-.010, .096, .10), F(.010, .096, .10), F(-.010, .096, .20), F(.010, .096, .20),
             F(-.010, .052, .10), F(.010, .052, .10), F(-.010, .052, .20), F(.010, .052, .20)], 0, bev=0)  # rail status tick
    return {"Rifle": bm, "Glow_Rifle": g}


def scale_about(bm, cx, cy, fx, fy):
    bmesh.ops.translate(bm, vec=(-cx, -cy, 0), verts=bm.verts[:])
    bmesh.ops.scale(bm, vec=(fx, fy, 1), verts=bm.verts[:])
    bmesh.ops.translate(bm, vec=(cx, cy, 0), verts=bm.verts[:])


def scale_about3(bm, cx, cy, cz, f):
    bmesh.ops.translate(bm, vec=(-cx, -cy, -cz), verts=bm.verts[:])
    bmesh.ops.scale(bm, vec=(f, f, f), verts=bm.verts[:])
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts[:])


def weapon_bms():
    """copy the separately-built weapon (ASC2_W_<name>) into character space at the right hand"""
    nm = SP["wpn"]
    a, g = bpy.data.objects.get(nm), bpy.data.objects.get(nm + "_Glow")
    if a is None:
        return part_rifle()
    from mathutils import Matrix
    M = Matrix(((RIFLE_X.x, RIFLE_D.x, RIFLE_UP.x, 0), (RIFLE_X.y, RIFLE_D.y, RIFLE_UP.y, 0), (RIFLE_X.z, RIFLE_D.z, RIFLE_UP.z, 0), (0, 0, 0, 1)))
    M.translation = GRIP_A + RIFLE_UP * WOFF
    out = {}
    for key, ob in (("Rifle", a), ("Glow_Rifle", g)):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts[:])
        out[key] = bm
    return out


def cape(bm, z0, z1, hw0, hw1, y0, y1, mat, x_off=0.0, trim=True, panels=3):
    """rigid draped cape: back panel split into `panels` slats flaring outward"""
    for k in range(panels):
        a0, a1 = -1 + 2 * k / panels, -1 + 2 * (k + 1) / panels
        xs = lambda a, hw: x_off + a * hw
        yk = y1 - .02 * (k % 2)
        hull(bm, [(xs(a0, hw0), y0, z0), (xs(a1, hw0), y0, z0), (xs(a0, hw1), y1, z1), (xs(a1, hw1), y1, z1),
                  (xs(a0, hw0), y0 - .012, z0), (xs(a1, hw0), y0 - .012, z0), (xs(a0, hw1), yk - .012, z1), (xs(a1, hw1), yk - .012, z1)], mat, bev=0.002)
    if trim:
        hull(bm, [(x_off - hw1, y1 - .004, z1), (x_off + hw1, y1 - .004, z1), (x_off - hw1, y1 - .026, z1), (x_off + hw1, y1 - .026, z1),
                  (x_off - hw1, y1 - .004, z1 + .02), (x_off + hw1, y1 - .004, z1 + .02), (x_off - hw1, y1 - .026, z1 + .02), (x_off + hw1, y1 - .026, z1 + .02)], "trim", bev=0)


def emblem(bm, c, sc=1.0, mat="trim"):
    """Ascendancy emblem: vertical pronged lyre with ring at centre (raised bronze), centred at c facing +Y"""
    cx, cy, cz = c
    for s in (1, -1):
        pts = [(cx + s * .012 * sc, cz - .05 * sc), (cx + s * .042 * sc, cz + .02 * sc), (cx + s * .052 * sc, cz + .06 * sc), (cx + s * .006 * sc, cz + .06 * sc), (cx + s * .028 * sc, cz + .02 * sc)]
        hull(bm, [(x, cy, z) for (x, z) in pts] + [(x, cy + .006, z) for (x, z) in pts], mat, bev=0)
    hull(bm, [(cx - .008 * sc, cy, cz + .035 * sc), (cx + .008 * sc, cy, cz + .035 * sc), (cx, cy, cz + .06 * sc), (cx, cy, cz + .01 * sc),
              (cx - .008 * sc, cy + .006, cz + .035 * sc), (cx + .008 * sc, cy + .006, cz + .035 * sc), (cx, cy + .006, cz + .06 * sc), (cx, cy + .006, cz + .01 * sc)], mat, bev=0)


def spike(bm, base, tip, w, mat="trim"):
    if globals().get("NO_SPIKES", True):
        return          # v7: owner asked for no spikes on any trooper
    base, tip = V(base), V(tip)
    d = (tip - base).normalized()
    side = d.cross(V((0, 1, 0)))
    side = side.normalized() if side.length > 1e-4 else V((1, 0, 0))
    fb = d.cross(side).normalized()
    hull(bm, [base + side * w + fb * w * .6, base - side * w + fb * w * .6, base + side * w - fb * w * .6, base - side * w - fb * w * .6, tip], mat, bev=0)


def extras(P, glow_h, glow_t):
    A = ARCH
    H_, U_, L_ = P["Head"], P["UpperTorso"], P["LowerTorso"]
    C_ = P.setdefault("Cape", new_bm())
    TF_ = P["TabardF"]
    if A == "Vanguard":
        for s in (1, -1):
            spike(H_, (s * .045, -.07, 1.86), (s * .075, -.26, 2.02), .008, "strap")
        spike(H_, (0, -.03, 1.87), (0, -.34, 1.80), .012, "plate")
        cape(C_, 1.52, .84, .07, .26, -.15, -.22, "strap", x_off=-.15, panels=3)
        hull(U_, [(.32, -.10, 1.56), (.34, -.10, 1.40), (.34, .02, 1.40), (.32, .02, 1.56), (.37, -.04, 1.50)], "trim", bev=0)
    elif A == "Marksman":
        hull(H_, [(.138, .04, 1.775), (.17, .06, 1.775), (.17, .20, 1.785), (.138, .18, 1.775), (.138, .04, 1.74), (.17, .06, 1.745), (.17, .20, 1.75), (.138, .18, 1.745)], "dark", bev=.003)
        hull(glow_h, [(.172, .20, 1.78), (.176, .20, 1.78), (.176, .22, 1.78), (.172, .22, 1.78), (.172, .20, 1.756), (.176, .20, 1.756), (.176, .22, 1.756), (.172, .22, 1.756)], 0, bev=0)
        spike(H_, (-.02, -.05, 1.87), (-.02, -.28, 1.90), .010, "plate")
        cape(C_, 1.54, .64, .10, .22, -.17, -.25, "suit", panels=3)
        hull(U_, [(.10, .17, 1.535), (.18, .15, 1.53), (.18, .21, 1.50), (.10, .23, 1.50), (.14, .2, 1.56)], "skin", bev=0)
    elif A == "Heavy":
        for k in range(12):
            t = k / 11
            x = -.20 + .40 * t
            z = 1.50 - .22 * t
            hull(U_, [(x - .014, .185, z - .010), (x + .014, .185, z - .010), (x - .014, .185, z + .010), (x + .014, .185, z + .010),
                      (x - .014, .215, z - .010), (x + .014, .215, z - .010), (x - .014, .215, z + .010), (x + .014, .215, z + .010)], "trim", bev=.001)
        hull(U_, [(-.22, -.19, 1.58), (.22, -.19, 1.58), (-.24, -.40, 1.55), (.24, -.40, 1.55), (-.22, -.19, 1.22), (.22, -.19, 1.22), (-.24, -.40, 1.25), (.24, -.40, 1.25)], "plate", bev=.006)
        for xx in (-.12, 0, .12):
            hull(U_, [(xx - .045, -.40, 1.50), (xx + .045, -.40, 1.50), (xx - .045, -.40, 1.28), (xx + .045, -.40, 1.28), (xx - .04, -.43, 1.47), (xx + .04, -.43, 1.47), (xx - .04, -.43, 1.31), (xx + .04, -.43, 1.31)], "strap", bev=.003)
            hull(glow_t, [(xx - .015, -.431, 1.46), (xx + .015, -.431, 1.46), (xx - .015, -.431, 1.33), (xx + .015, -.431, 1.33), (xx - .015, -.436, 1.45), (xx + .015, -.436, 1.45), (xx - .015, -.436, 1.34), (xx + .015, -.436, 1.34)], 0, bev=0)
        hull(U_, [(-.25, .17, 1.57), (.25, .17, 1.57), (-.28, .21, 1.44), (.28, .21, 1.44), (-.18, .20, 1.30), (.18, .20, 1.30), (0, .25, 1.50)], "strap", bev=.004)
        for s in (1, -1):
            hull(H_, [(s * .08, -.02, 1.87), (s * .13, -.04, 1.88), (s * .12, -.11, 1.85), (s * .06, -.09, 1.85)], "strap", bev=0)
    elif A in ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer"):
        # ---- asc3 sheet-direction branches (v0) ----
        if A == "Synth":
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.40), 1.5)
        elif A == "Assault":
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.44), 1.25)
            hull(glow_t, [(-.018, .205 * TORSO_DEPTH + .030, 1.315), (.018, .205 * TORSO_DEPTH + .030, 1.315),
                          (-.018, .205 * TORSO_DEPTH + .030, 1.345), (.018, .205 * TORSO_DEPTH + .030, 1.345),
                          (-.015, .205 * TORSO_DEPTH + .052, 1.315), (.015, .205 * TORSO_DEPTH + .052, 1.315),
                          (-.015, .205 * TORSO_DEPTH + .052, 1.345), (.015, .205 * TORSO_DEPTH + .052, 1.345)], 0, bev=0)
            for s_ in (1, -1):  # red identification panels on front thighs (sheet tell)
                x0 = s_ * .155 * DIM["w"] / 1.18
                hull(P["RightUpperLeg"] if s_ > 0 else P["LeftUpperLeg"],
                     [(x0 - .052, .098, .99), (x0 + .052, .098, .99), (x0 - .048, .108, .79), (x0 + .048, .108, .79),
                      (x0 - .052, .118, .99), (x0 + .052, .118, .99), (x0 - .048, .128, .79), (x0 + .048, .128, .79)], "trim", bev=0.002)
        elif A == "Infiltrator":
            cape(C_, 1.54, .70, .06, .25, -.16, -.27, "trim", x_off=-.07, panels=2)   # red mantle (sheet: trailing cape)
            hull(U_, [(-.09, -.17, 1.62), (.09, -.17, 1.62), (-.09, -.24, 1.62), (.09, -.24, 1.62),
                      (-.09, -.17, 1.40), (.09, -.17, 1.40), (-.09, -.24, 1.40), (.09, -.24, 1.40)], "dark", bev=0.004)  # recon backpack
            hull(glow_t, [(-.012, -.245, 1.50), (.012, -.245, 1.50), (-.012, -.245, 1.56), (.012, -.245, 1.56),
                          (-.010, -.262, 1.50), (.010, -.262, 1.50), (-.010, -.262, 1.56), (.010, -.262, 1.56)], 0, bev=0)
        elif A == "Support":
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.42), 1.0)
            hull(U_, [(.08, -.19, 1.04), (.34, -.19, 1.04), (.08, -.335, 1.04), (.34, -.335, 1.04),
                      (.08, -.19, 1.72), (.34, -.19, 1.72), (.08, -.335, 1.72), (.34, -.335, 1.72)], "strap", bev=0.008)  # tower pack
            hull(U_, [(.08, -.19, 1.72), (.34, -.19, 1.72), (.08, -.335, 1.72), (.34, -.335, 1.72),
                      (.10, -.21, 1.80), (.32, -.21, 1.80), (.10, -.315, 1.80), (.32, -.315, 1.80)], "dark", bev=0.004)  # pack cap
            for zz in (1.24, 1.44):  # segmented vertical status slit on outer (+X) face
                hull(glow_t, [(.342, -.295, zz), (.342, -.295, zz + .13), (.342, -.240, zz), (.342, -.240, zz + .13),
                              (.356, -.295, zz), (.356, -.295, zz + .13), (.356, -.240, zz), (.356, -.240, zz + .13)], 0, bev=0)
            cyl(U_, V((.14, -.26, 1.78)), V((.14, -.26, 2.00)), .006, .004, 6, MI["dark"], caps=False)   # aerials
            cyl(U_, V((.29, -.26, 1.78)), V((.29, -.26, 1.94)), .006, .004, 6, MI["dark"], caps=False)
            cyl(U_, V((.08, -.20, 1.10)), V((.08, -.20, 1.66)), .020, .020, 8, MI["dark"])               # conduit on pack inboard edge
        elif A == "Shield":
            P.pop("Rifle", None); P.pop("Glow_Rifle", None)
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.46), 1.1)
            SG, SGg = new_bm(), new_bm()
            hull(SG, [(-.27, .330, .50), (.39, .330, .50), (-.27, .400, .50), (.39, .400, .50),
                      (-.27, .330, 1.54), (.39, .330, 1.54), (-.27, .400, 1.54), (.39, .400, 1.54)], "strap", bev=0.010)   # frame/edge mass
            hull(SG, [(-.20, .402, .62), (.32, .402, .62), (-.20, .432, .62), (.32, .432, .62),
                      (-.20, .402, 1.42), (.32, .402, 1.42), (-.20, .432, 1.42), (.32, .432, 1.42)], "trim", bev=0.006)    # red centre field
            hull(SG, [(-.06, .300, .92), (.18, .300, .92), (-.06, .332, .92), (.18, .332, .92),
                      (-.06, .300, 1.18), (.18, .300, 1.18), (-.06, .332, 1.18), (.18, .332, 1.18)], "dark", bev=0.004)    # rear grip housing
            hull(SG, [(-.24, .300, .62), (.36, .300, .62), (-.24, .332, .62), (.36, .332, .62),
                      (-.24, .300, 1.50), (.36, .300, 1.50), (-.24, .332, 1.50), (.36, .332, 1.50)], "dark", bev=0.004)   # rear brace plate
            emblem(SG, (.06, .434, 1.02), 2.1, mat="skin")
            hull(SGg, [(-.20, .424, 1.465), (.32, .424, 1.465), (-.20, .424, 1.495), (.32, .424, 1.495),
                       (-.20, .438, 1.465), (.32, .438, 1.465), (-.20, .438, 1.495), (.32, .438, 1.495)], 0, bev=0)          # top status strip
            P["Shield"], P["Glow_Shield"] = SG, SGg
        elif A == "Exo":
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.44), 1.3)
            hull(U_, [(-.27, -.20, 1.12), (.27, -.20, 1.12), (-.27, -.44, 1.12), (.27, -.44, 1.12),
                      (-.27, -.20, 1.66), (.27, -.20, 1.66), (-.27, -.44, 1.66), (.27, -.44, 1.66)], "plate", bev=0.008)  # rear power block
            for xx in (-.14, 0, .14):
                hull(U_, [(xx - .04, -.44, 1.24), (xx + .04, -.44, 1.24), (xx - .04, -.48, 1.24), (xx + .04, -.48, 1.24),
                          (xx - .04, -.44, 1.54), (xx + .04, -.44, 1.54), (xx - .04, -.48, 1.54), (xx + .04, -.48, 1.54)], "strap", bev=0.003)
                hull(glow_t, [(xx - .013, -.482, 1.30), (xx + .013, -.482, 1.30), (xx - .013, -.482, 1.48), (xx + .013, -.482, 1.48),
                              (xx - .011, -.50, 1.30), (xx + .011, -.50, 1.30), (xx - .011, -.50, 1.48), (xx + .011, -.50, 1.48)], 0, bev=0)
            for s_ in (1, -1):  # raised shoulder-top blocks (sheet epaulettes)
                hull(U_, [(s_ * .30, -.10, 1.60), (s_ * .52, -.10, 1.60), (s_ * .30, .06, 1.60), (s_ * .52, .06, 1.60),
                          (s_ * .33, -.08, 1.78), (s_ * .50, -.08, 1.78), (s_ * .33, .03, 1.78), (s_ * .50, .03, 1.78)], "plate", bev=0.006)
                hull(U_, [(s_ * .34, -.085, 1.68), (s_ * .49, -.085, 1.68), (s_ * .34, -.085, 1.74), (s_ * .49, -.085, 1.74),
                          (s_ * .34, -.055, 1.68), (s_ * .49, -.055, 1.68), (s_ * .34, -.055, 1.74), (s_ * .49, -.055, 1.74)], "trim", bev=0)
        elif A == "Officer":
            hull(H_, [(-.165, -.02, 1.905), (.165, -.02, 1.905), (-.175, -.13, 1.78), (.175, -.13, 1.78),
                      (-.10, -.05, 1.95), (.10, -.05, 1.95), (-.155, -.19, 1.60), (.155, -.19, 1.60),
                      (0, -.19, 1.58), (0, -.06, 1.955)], "trim", bev=0.006)  # hood shell (red), faceplate stays proud in +Y
            hull(glow_h, [(-.014, .235, 1.655), (.014, .235, 1.655), (-.014, .235, 1.755), (.014, .235, 1.755),
                          (-.012, .262, 1.655), (.012, .262, 1.655), (-.012, .262, 1.755), (.012, .262, 1.755)], 0, bev=0)  # T-visor vertical
            cape(C_, 1.56, .34, .12, .36, -.17, -.31, "trim", panels=4)  # command mantle cape
            for sx_, sy_ in ((1, 1), (-1, 1), (1, -1), (-1, -1)):  # scarf collar blocks (pale)
                hull(U_, [(sx_ * .10, sy_ * .10, 1.50), (sx_ * .205, sy_ * .10, 1.50), (sx_ * .10, sy_ * .20, 1.50), (sx_ * .205, sy_ * .20, 1.50),
                          (sx_ * .10, sy_ * .10, 1.60), (sx_ * .205, sy_ * .10, 1.60), (sx_ * .10, sy_ * .20, 1.60), (sx_ * .205, sy_ * .20, 1.60)], "skin", bev=0.005)
            hull(U_, [(-.045, .205 * TORSO_DEPTH + .02, 1.26), (.045, .205 * TORSO_DEPTH + .02, 1.26),
                      (-.045, .205 * TORSO_DEPTH + .065, 1.26), (.045, .205 * TORSO_DEPTH + .065, 1.26),
                      (-.045, .205 * TORSO_DEPTH + .02, 1.40), (.045, .205 * TORSO_DEPTH + .02, 1.40),
                      (-.045, .205 * TORSO_DEPTH + .065, 1.40), (.045, .205 * TORSO_DEPTH + .065, 1.40)], "dark", bev=0.003)  # chest command device
            hull(glow_t, [(-.026, .205 * TORSO_DEPTH + .067, 1.30), (.026, .205 * TORSO_DEPTH + .067, 1.30),
                          (-.026, .205 * TORSO_DEPTH + .067, 1.36), (.026, .205 * TORSO_DEPTH + .067, 1.36),
                          (-.022, .205 * TORSO_DEPTH + .080, 1.30), (.022, .205 * TORSO_DEPTH + .080, 1.30),
                          (-.022, .205 * TORSO_DEPTH + .080, 1.36), (.022, .205 * TORSO_DEPTH + .080, 1.36)], 0, bev=0)
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.48), 1.2)
    elif A in ("Commander", "Archon", "Prime"):
        arch = A in ("Archon", "Prime")
        nsp = 5 if arch else 3
        for k in range(nsp):
            t = (k - (nsp - 1) / 2) / ((nsp - 1) / 2)
            h = (.20 if arch else .14) * (1.0 - .35 * abs(t))
            spike(H_, (t * .085, .0, 1.865 - .015 * abs(t)), (t * .115, -.04 - .02 * abs(t), 1.865 + h), .0105 if arch else .009, "trim")
        hull(H_, [(-.10, .0, 1.855), (.10, .0, 1.855), (-.10, -.07, 1.85), (.10, -.07, 1.85), (-.098, .0, 1.885), (.098, .0, 1.885), (-.09, -.07, 1.875), (.09, -.07, 1.875)], "trim", bev=.005)
        spike(H_, (.14, -.02, 1.72), (.15, -.04, 1.98), .005, "dark")
        hull(H_, [(.138, -.02, 1.72), (.165, -.01, 1.72), (.165, -.07, 1.70), (.138, -.07, 1.70), (.15, -.04, 1.76)], "trim", bev=0)
        emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.40), 1.7 if arch else 1.4)
        cape(C_, 1.56, .40 if arch else .52, .10, .34 if arch else .28, -.15, -.27, "suit", panels=5 if arch else 4)
        for s in (1, -1):
            hull(U_, [(s * .12, -.14, 1.60), (s * .38, -.12, 1.58), (s * .40, -.18, 1.52), (s * .12, -.22, 1.54)], "trim", bev=0)
        if A == "Prime":
            for s_ in (1, -1):
                cyl(H_, V((s_ * .135, -.02, 1.73)), V((s_ * .31, -.02, 1.73)), .028, .028, 8, MI["dark"])      # side pivot hub
                cyl(H_, V((s_ * .31, -.02, 1.73)), V((s_ * .31, -.02, 2.06)), .007, .005, 6, MI["dark"], caps=False)  # mast
                hull(glow_h, [(s_ * .045 - .011, .235, 1.762), (s_ * .045 + .011, .235, 1.762), (s_ * .045 - .011, .235, 1.785), (s_ * .045 + .011, .235, 1.785),
                              (s_ * .045 - .009, .258, 1.762), (s_ * .045 + .009, .258, 1.762), (s_ * .045 - .009, .258, 1.785), (s_ * .045 + .009, .258, 1.785)], 0, bev=0)  # twin dot eyes
            hull(glow_h, [(-.013, .238, 1.645), (.013, .238, 1.645), (-.013, .238, 1.762), (.013, .238, 1.762),
                          (-.011, .262, 1.645), (.011, .262, 1.645), (-.011, .262, 1.762), (.011, .262, 1.762)], 0, bev=0)  # central vertical slit
            hull(U_, [(-.30, -.22, 1.10), (.30, -.22, 1.10), (-.30, -.52, 1.10), (.30, -.52, 1.10),
                      (-.30, -.22, 1.68), (.30, -.22, 1.68), (-.30, -.52, 1.68), (.30, -.52, 1.68)], "plate", bev=0.010)  # flagship rear power block (ceramic, D8)
            hull(U_, [(-.24, -.52, 1.585), (.24, -.52, 1.585), (-.24, -.548, 1.585), (.24, -.548, 1.585),
                      (-.24, -.52, 1.665), (.24, -.52, 1.665), (-.24, -.548, 1.665), (.24, -.548, 1.665)], "skin", bev=0.005)  # rear top cap plate
            hull(U_, [(-.24, -.52, 1.10), (.24, -.52, 1.10), (-.24, -.548, 1.10), (.24, -.548, 1.10),
                      (-.24, -.52, 1.185), (.24, -.52, 1.185), (-.24, -.548, 1.185), (.24, -.548, 1.185)], "skin", bev=0.005)  # rear bottom skirt plate
            for _fx in (-0.02, 0.17):  # proud cooling fins (clear of the glow strip at x -.20..-.17)
                hull(U_, [(_fx - .04, -.52, 1.24), (_fx + .04, -.52, 1.24), (_fx - .04, -.575, 1.24), (_fx + .04, -.575, 1.24),
                          (_fx - .04, -.52, 1.56), (_fx + .04, -.52, 1.56), (_fx - .04, -.575, 1.56), (_fx + .04, -.575, 1.56)], "strap", bev=0.004)
            hull(glow_t, [(-.20, -.525, 1.24), (-.17, -.525, 1.24), (-.20, -.525, 1.54), (-.17, -.525, 1.54),
                          (-.198, -.545, 1.24), (-.172, -.545, 1.24), (-.198, -.545, 1.54), (-.172, -.545, 1.54)], 0, bev=0)
        if arch:
            cape(TF_, 1.02, .55 if A == "Prime" else .22, .16, .20, .22, .26, "strap", panels=3)
            cape(C_, 1.56, .22, .20, .30, -.34, -.40, "strap", panels=3, trim=False)
            for s in (1, -1):
                spike(U_, (s * SH * 1.0, 0.0, 1.66), (s * SH * 1.06, 0.0, 1.92), .02, "trim")


def build(coll_name=None):
    coll_name = coll_name or ("ASC3_" + ARCH)
    if coll_name in bpy.data.collections:
        c = bpy.data.collections[coll_name]
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        c = bpy.data.collections.new(coll_name)
        bpy.context.scene.collection.children.link(c)
    mats = get_mats()
    allp = {}
    allp.update(part_torso())
    for _k in ('UpperTorso', 'LowerTorso', 'Glow_UpperTorso', 'TabardF', 'TabardB'):
        bmesh.ops.scale(allp[_k], vec=(SP["tw"], TORSO_DEPTH, 1), verts=allp[_k].verts[:])
    allp.update(part_head())
    rl = part_legs()
    if SP["leg"] != 1.0:
        for _k in ("RightUpperLeg", "RightLowerLeg", "RightFoot"):
            scale_about(rl[_k], J[_k].x, J[_k].y, SP["leg"], SP["leg"])
    _legw = SP.get("legw", 1.0)
    if _legw != 1.0:
        for _k in ("RightUpperLeg", "RightLowerLeg", "RightFoot"):
            scale_about(rl[_k], J[_k].x, J[_k].y, _legw, _legw)
    allp["RightUpperLeg"], allp["RightLowerLeg"], allp["RightFoot"] = rl["RightUpperLeg"], rl["RightLowerLeg"], rl["RightFoot"]
    allp["LeftUpperLeg"], allp["LeftLowerLeg"], allp["LeftFoot"] = mirrored(rl["RightUpperLeg"]), mirrored(rl["RightLowerLeg"]), mirrored(rl["RightFoot"])
    allp.update(part_arm("Right", EL_R, WR_R, F_R))
    allp.update(part_arm("Left", EL_L, WR_L, F_L))
    allp.update(part_hand("Right", WR_R, F_R, V((1, 0, 0))))
    allp.update(part_hand("Left", WR_L, F_L, V((-0.5, 0, -1))))
    allp.update(weapon_bms())
    extras(allp, allp["Glow_Head"], allp["Glow_UpperTorso"])
    if "Cape" in allp and not allp["Cape"].verts:
        del allp["Cape"]
    for _k in ('Head', 'Glow_Head'):
        scale_about3(allp[_k], 0.0, 0.0, 1.58, HEAD_K)
    bmesh.ops.scale(allp['TabardF'], vec=(TABARD_W, 1, 1), verts=allp['TabardF'].verts[:])
    if LIFT:
        for _k in ('UpperTorso', 'LowerTorso', 'Glow_UpperTorso', 'TabardF', 'TabardB', 'Head', 'Glow_Head', 'Cape',
                   'Shield', 'Glow_Shield'):  # arms/rifle built from lifted joints already - do NOT translate
            if _k in allp:
                bmesh.ops.translate(allp[_k], vec=(0, 0, LIFT), verts=allp[_k].verts[:])
    hs = SP["hs"]
    for bm in allp.values():
        bmesh.ops.scale(bm, vec=(1, 1, hs), verts=bm.verts[:])
    objs = {}
    for name, bm in allp.items():
        ob = to_object(name, bm, c, mats, smooth=True, edge_split_deg=28)
        ob["part"] = name
        ob.name = ARCH + "|" + name
        if name.startswith("Glow_"):
            ob.data.materials.clear()
            ob.data.materials.append(bpy.data.materials["ASC3_glow"])
        objs[name] = ob
    return objs


def _asc3_main():
    if globals().get("UNIT", ARCH) in ("Hound", "Drone", "Walker"):
        OBJS = build_machine(globals().get("UNIT", ARCH))
    else:
        OBJS = build()
    if globals().get("RIG") and globals().get("UNIT", ARCH) not in ("Hound", "Drone", "Walker"):
        RIG_OBJS = build_rig(OBJS, JF, PARENT, ARCH)
    _tot = 0
    for _n, _o in OBJS.items():
        _t = tri_count(_o)
        if not _n.startswith("Glow_") and _n != "Rifle":
            _tot += _t
        print(f"{_n:18s} {_t}")
    print("BODY TOTAL tris (no weapon):", _tot)
    print("elbowR", EL_R, "wristR", WR_R, "elbowL", EL_L, "wristL", WR_L)

# final-space joints (what the rig / pose test must use): z scaled by hs; tabard hinges follow the torso depth scale
JF = {}
for _k, _v in J.items():
    _y = _v.y * (TORSO_DEPTH if _k in ("TabardF", "TabardB") else 1.0)
    JF[_k] = V((_v.x, _y, _v.z * SP["hs"]))


# ------------------------------------------------------------------ machines (asc3)
def _finish(parts, coll_name):
    if coll_name in bpy.data.collections:
        c = bpy.data.collections[coll_name]
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        c = bpy.data.collections.new(coll_name)
        bpy.context.scene.collection.children.link(c)
    mats = get_mats()
    objs = {}
    for name, bm in parts.items():
        if not bm.verts:
            continue
        ob = to_object(name, bm, c, mats, smooth=True, edge_split_deg=28)
        ob["part"] = name
        if name.startswith("Glow_"):
            ob.data.materials.clear()
            ob.data.materials.append(bpy.data.materials["ASC3_glow"])
        objs[name] = ob
    return objs


def _box(bm, c, s, mat, rot=(0, 0, 0), bev=0.01):
    rbox(bm, V(c), V(s), rot, bev, MI[mat])


def _leg(parts, pref, hip, knee, ankle, foot_c, ur=.075, lr=.05, guard=True, toe_fwd=1):
    sx = 1 if hip[0] > 0 else -1
    up = new_bm()
    cyl(up, V(hip), V(knee), ur, ur * .82, 10, MI["plate"])
    sphere(up, V(hip), ur * 1.25, 8, 5, mat=MI["dark"])
    mid = V(hip).lerp(V(knee), .45)
    _box(up, (mid.x + sx * ur * .55, mid.y, mid.z), (ur * 1.1, ur * 1.7, ur * 3.4), "plate", bev=ur * .18)
    lo = new_bm()
    sphere(lo, V(knee), lr * 1.5, 8, 5, mat=MI["strap"])
    cyl(lo, V(knee), V(ankle), lr, lr * .72, 8, MI["dark"])
    if guard:
        gm = V(knee).lerp(V(ankle), .4)
        _ry = math.atan2(knee[0] - ankle[0], knee[2] - ankle[2])
        _rx = -math.atan2(knee[1] - ankle[1], knee[2] - ankle[2])
        _box(lo, (gm.x + sx * lr * .5, gm.y, gm.z), (lr * 1.3, lr * 1.9, lr * 4.2), "skin", rot=(_rx, _ry, 0), bev=lr * .2)
    ft = new_bm()
    _box(ft, foot_c, (.15, .24, .09), "strap", bev=0.02)
    fx, fy, fz = foot_c
    hull(ft, [(fx - .05, fy + toe_fwd * .10, fz - .02), (fx + .05, fy + toe_fwd * .10, fz - .02),
              (fx - .05, fy + toe_fwd * .22, fz - .045), (fx + .05, fy + toe_fwd * .22, fz - .045),
              (fx - .035, fy + toe_fwd * .10, fz + .045), (fx + .035, fy + toe_fwd * .10, fz + .045)], "dark", bev=0.004)
    parts[pref + "UpperLeg"], parts[pref + "LowerLeg"], parts[pref + "Foot"] = up, lo, ft


def build_hound():
    """Drone Hound: low quadruped pursuit machine. Facing +Y, ground z=0, chassis top ~1.06 m."""
    P = {}
    body = new_bm()
    _box(body, (0, -.02, .80), (.52, .98, .34), "plate", bev=.045)
    _box(body, (0, -.04, .60), (.44, .82, .18), "dark", bev=.03)
    _box(body, (0, -.20, .99), (.34, .42, .16), "strap", bev=.03)                 # dorsal housing
    _box(body, (0, -.52, .84), (.40, .18, .30), "dark", bev=.03)                  # rear pack
    for sx in (1, -1):
        _box(body, (sx * .27, .30, .74), (.17, .30, .34), "plate", bev=.03)       # hip housings F
        _box(body, (sx * .27, -.34, .74), (.17, .30, .34), "plate", bev=.03)      # hip housings R
    for k in range(4):  # dorsal vent slats
        _box(body, (0, -.34 + .07 * k, 1.085), (.20, .035, .02), "dark", bev=.004)
    cyl(body, V((0, -.55, .92)), V((0, -.78, 1.10)), .022, .014, 6, MI["dark"], caps=False)  # tail sensor whip
    P["Body"] = body
    head = new_bm()
    _box(head, (0, .56, .82), (.38, .36, .32), "plate", bev=.04)
    _box(head, (0, .80, .74), (.22, .24, .20), "skin", bev=.035)                  # snout
    _box(head, (0, .62, .97), (.36, .30, .09), "strap", rot=(.28, 0, 0), bev=.02)  # brow plate
    for sx in (1, -1):
        cyl(head, V((sx * .17, .48, .86)), V((sx * .24, .40, .86)), .012, .008, 6, MI["dark"], caps=False)  # cheek antennae
    P["Head"] = head
    g = new_bm()
    hull(g, [(.015, .735, .78), (.175, .735, .78), (.015, .735, .945), (.175, .735, .945),
             (.015, .765, .78), (.175, .765, .78), (.015, .765, .945), (.175, .765, .945)], 0, bev=0)   # main eye
    hull(g, [(-.165, .735, .815), (-.055, .735, .815), (-.165, .735, .855), (-.055, .735, .855),
             (-.165, .765, .815), (-.055, .765, .815), (-.165, .765, .855), (-.055, .765, .855)], 0, bev=0)  # secondary slit
    hull(g, [(-.035, .915, .71), (.035, .915, .71), (-.035, .915, .745), (.035, .915, .745),
             (-.035, .945, .71), (.035, .945, .71), (-.035, .945, .745), (.035, .945, .745)], 0, bev=0)  # snout slit
    P["Glow_Head"] = g
    for pref, hip, knee, ank, ft in (
        ("FL", (-.30, .32, .72), (-.50, .40, .38), (-.52, .34, .08), (-.52, .40, .045)),
        ("FR", (.30, .32, .72), (.50, .40, .38), (.52, .34, .08), (.52, .40, .045)),
        ("RL", (-.30, -.34, .72), (-.50, -.42, .38), (-.52, -.36, .08), (-.52, -.30, .045)),
        ("RR", (.30, -.34, .72), (.50, -.42, .38), (.52, -.36, .08), (.52, -.30, .045)),
    ):
        _leg(P, pref, hip, knee, ank, ft, ur=.078, lr=.05)
    return _finish(P, "ASC3_Hound")


def build_drone():
    """Surveillance Drone: compact aerial platform. Facing +Y, hover centre z=1.6."""
    P = {}
    body = new_bm()
    _box(body, (0, 0, 1.60), (.34, .62, .26), "plate", bev=.05)
    _box(body, (0, -.04, 1.755), (.17, .42, .10), "strap", bev=.03)               # dorsal spine
    _box(body, (0, .33, 1.58), (.27, .10, .21), "dark", bev=.03)                  # nose plate
    _box(body, (0, -.05, 1.445), (.20, .30, .07), "dark", bev=.02)                # underside sensor pack
    for sx in (1, -1):
        _box(body, (sx * .36, -.02, 1.63), (.46, .32, .045), "plate", rot=(0, 0, -sx * .10), bev=.015)  # stabilizer wings
        _box(body, (sx * .20, .18, 1.66), (.16, .18, .10), "skin", bev=.02)       # shoulder housings
    P["Body"] = body
    arms = new_bm()
    for sx in (1, -1):
        for sy in (1, -1):
            tip = (sx * .44, sy * .40, 1.70)
            cyl(arms, V((sx * .13, sy * .20, 1.66)), V(tip), .026, .020, 8, MI["strap"])
            cyl(arms, V(tip), (tip[0], tip[1], tip[2] + .045), .032, .032, 8, MI["dark"])     # motor hub
            cyl(arms, V((tip[0], tip[1], tip[2] + .05)), (tip[0], tip[1], tip[2] + .065), .115, .115, 14, MI["dark"], caps=False)  # rotor disc (thin)
            _box(arms, (sx * .44, sy * .40, 1.72), (.20, .035, .012), "dark", rot=(0, 0, sx * sy * .0), bev=.004)  # blade hint
    cyl(arms, V((0, -.30, 1.56)), V((0, -.50, 1.34)), .020, .015, 8, MI["dark"])   # tail sting base
    P["Arms"] = arms
    g = new_bm()
    hull(g, [(-.07, .375, 1.53), (.07, .375, 1.53), (-.07, .375, 1.67), (.07, .375, 1.67),
             (-.07, .405, 1.53), (.07, .405, 1.53), (-.07, .405, 1.67), (.07, .405, 1.67)], 0, bev=0)  # central eye
    for sx in (1, -1):
        hull(g, [(sx * .115, .375, 1.585), (sx * .165, .375, 1.585), (sx * .115, .375, 1.615), (sx * .165, .375, 1.615),
                 (sx * .115, .400, 1.585), (sx * .165, .400, 1.585), (sx * .115, .400, 1.615), (sx * .165, .400, 1.615)], 0, bev=0)
        hull(g, [(sx * .30, -.10, 1.595), (sx * .52, -.10, 1.595), (sx * .30, -.10, 1.615), (sx * .52, -.10, 1.615),
                 (sx * .30, -.14, 1.595), (sx * .52, -.14, 1.595), (sx * .30, -.14, 1.615), (sx * .52, -.14, 1.615)], 0, bev=0)  # wing-root glow
    cyl(g, V((0, -.47, 1.375)), V((0, -.56, 1.26)), .013, .006, 8, 0, caps=False)  # glowing sting tip
    P["Glow_Body"] = g
    return _finish(P, "ASC3_Drone")


def build_walker():
    """War Walker: heavy quadruped artillery platform. Facing +Y, hull centre z~3.55, length ~4.6 m."""
    P = {}
    body = new_bm()
    _box(body, (0, .10, 3.55), (1.90, 3.40, .95), "plate", bev=.07)               # main hull
    _box(body, (0, -.20, 4.18), (1.50, 2.20, .50), "skin", bev=.06)               # upper deck
    _box(body, (0, 1.62, 3.52), (1.50, .50, .72), "strap", rot=(-.25, 0, 0), bev=.05)  # front glacis
    _box(body, (0, .10, 3.02), (1.30, 2.40, .36), "dark", bev=.04)                # belly / undercarriage
    _box(body, (0, -1.78, 3.62), (1.25, .34, .72), "strap", bev=.05)              # rear power block
    for sx in (1, -1):
        _box(body, (sx * .97, .20, 3.52), (.46, 1.85, .62), "plate", bev=.05)     # side pods
        _box(body, (sx * .97, 1.06, 3.52), (.40, .22, .50), "dark", bev=.04)      # pod front caps
        _box(body, (sx * 1.215, .20, 3.52), (.05, 1.20, .34), "trim", bev=.012)   # red ID stripe (outer face)
        cyl(body, V((sx * .46, -1.60, 3.95)), V((sx * .46, -1.60, 4.72)), .155, .135, 12, MI["dark"])  # thermal stacks
        cyl(body, V((sx * .46, -1.60, 4.72)), V((sx * .46, -1.60, 4.80)), .17, .17, 12, MI["strap"], caps=False)
    _box(body, (0, .95, 4.05), (.34, .90, .30), "dark", bev=.04)                  # dorsal equipment spine
    P["Body"] = body
    head = new_bm()
    _box(head, (0, 1.52, 3.18), (.72, .34, .38), "dark", bev=.04)                 # optic housing under glacis
    _box(head, (0, 1.78, 3.30), (.30, .20, .16), "strap", bev=.03)                # targeting sensor bump
    P["Optics"] = head
    gun = new_bm()
    _box(gun, (0, 1.82, 3.80), (.58, .34, .46), "dark", bev=.04)                  # mantlet
    cyl(gun, V((0, 1.90, 3.84)), V((0, 2.62, 3.90)), .175, .155, 14, MI["strap"])  # shroud
    cyl(gun, V((0, 2.58, 3.90)), V((0, 3.24, 3.96)), .115, .095, 12, MI["plate"])  # barrel
    cyl(gun, V((0, 3.20, 3.96)), V((0, 3.38, 3.97)), .10, .085, 12, MI["dark"])    # muzzle
    _box(gun, (.085, 2.95, 4.045), (.05, .55, .05), "dark", bev=.01)              # top rail block
    P["Cannon"] = gun
    g = new_bm()
    hull(g, [(-.26, 1.685, 3.14), (.26, 1.685, 3.14), (-.26, 1.685, 3.215), (.26, 1.685, 3.215),
             (-.26, 1.715, 3.14), (.26, 1.715, 3.14), (-.26, 1.715, 3.215), (.26, 1.715, 3.215)], 0, bev=0)  # optic slit
    hull(g, [(.135, 2.02, 3.99), (.185, 2.02, 3.99), (.135, 2.02, 4.035), (.185, 2.02, 4.035),
             (.135, 2.70, 4.055), (.185, 2.70, 4.055), (.135, 2.70, 4.10), (.185, 2.70, 4.10)], 0, bev=0)  # barrel energy strip
    P["Glow_Body"] = g
    for pref, hip, knee, ank, ft in (
        ("FL", (-.95, 1.15, 3.30), (-1.48, 1.38, 1.90), (-1.28, 1.52, .20), (-1.28, 1.62, .14)),
        ("FR", (.95, 1.15, 3.30), (1.48, 1.38, 1.90), (1.28, 1.52, .20), (1.28, 1.62, .14)),
        ("RL", (-.95, -1.15, 3.30), (-1.48, -1.38, 1.90), (-1.28, -1.52, .20), (-1.28, -1.42, .14)),
        ("RR", (.95, -1.15, 3.30), (1.48, -1.38, 1.90), (1.28, -1.52, .20), (1.28, -1.42, .14)),
    ):
        _leg(P, pref, hip, knee, ank, ft, ur=.27, lr=.16)
        # walker shin guard is oversized plate with red ID panel (supersede generic guard visually)
        lo = P[pref + "LowerLeg"]
        sx = 1 if hip[0] > 0 else -1
        gm = V(knee).lerp(V(ank), .42)
        _ry = math.atan2(knee[0] - ank[0], knee[2] - ank[2])
        _rx = -math.atan2(knee[1] - ank[1], knee[2] - ank[2])
        _box(lo, (gm.x + sx * .10, gm.y, gm.z), (.36, .44, 1.15), "plate", rot=(_rx, _ry, 0), bev=.05)
        _box(lo, (gm.x + sx * .29, gm.y, gm.z + .18), (.04, .26, .44), "trim", rot=(_rx, _ry, 0), bev=.012)
    return _finish(P, "ASC3_Walker")


def build_machine(unit):
    return {"Hound": build_hound, "Drone": build_drone, "Walker": build_walker}[unit]()


# ------------------------------------------------------------------ rig (authoring)
def build_rig(objs, jf, parent_map, unit, actions=True):
    """Rigid-part Blender armature: bones at JF joints, whole-part vertex groups (no rubber skinning).
    Parts are authored in world space with origin at 0, so skinning is exact. Runtime route remains
    the Roblox Motor6D RigBuilder contract (same part names/joints)."""
    arm_data = bpy.data.armatures.new(unit + "_RigData")
    arm = bpy.data.objects.new(unit + "_Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    ends = {"Head": (0, .17, .02), "RightHand": F_R.to_tuple(), "LeftHand": F_L.to_tuple(),
            "RightFoot": (0, .22, 0), "LeftFoot": (0, .22, 0), "Rifle": RIFLE_D.to_tuple()}
    order = ["HumanoidRootPart", "LowerTorso", "UpperTorso", "Head", "TabardF", "TabardB", "Cape",
             "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperArm", "LeftLowerArm", "LeftHand", "Rifle",
             "RightUpperLeg", "RightLowerLeg", "RightFoot", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot"]
    par = dict(parent_map); par.setdefault("TabardF", "LowerTorso"); par.setdefault("TabardB", "LowerTorso"); par.setdefault("Cape", "UpperTorso")
    eb = {}
    for nm in order:
        if nm not in jf:
            continue
        b = arm_data.edit_bones.new(nm)
        b.head = jf[nm]
        pnm = par.get(nm)
        if pnm in eb and nm in jf and pnm in jf:
            b.tail = jf[pnm] if False else jf[nm] + (jf[nm] - jf[pnm]).normalized() * .12 if (jf[nm] - jf[pnm]).length > 1e-5 else jf[nm] + V((0, 0, .12))
        else:
            e = ends.get(nm, (0, 0, .14))
            v = V(e)
            b.tail = jf[nm] + (v.normalized() * .12 if v.length > 1e-5 else V((0, 0, .12)))
        if pnm in eb:
            b.parent = eb[pnm]
        eb[nm] = b
    if "Shield" in objs:  # independent shield bone hanging off UpperTorso
        b = arm_data.edit_bones.new("Shield"); b.head = V((.06, .34, 1.50)); b.tail = V((.06, .34, 1.62))
        if "UpperTorso" in eb: b.parent = eb["UpperTorso"]
        eb["Shield"] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    part2bone = {}
    for nm, ob in objs.items():
        bone = nm[5:] if nm.startswith("Glow_") else nm
        if bone in ("TabardF", "TabardB", "Cape", "Shield"):
            part2bone[nm] = bone
        elif bone in eb:
            part2bone[nm] = bone
        elif bone == "Rifle":
            part2bone[nm] = "Rifle"
        else:
            part2bone[nm] = "UpperTorso"
        vg = ob.vertex_groups.new(name=part2bone[nm])
        vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        md = ob.modifiers.new("Rig", "ARMATURE"); md.object = arm
    arm.hide_render = True
    if actions:
        _make_actions(arm, unit)
    return {"armature": arm, "part2bone": part2bone}


def _key_pose(pb, frame):
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    pb.keyframe_insert(data_path="location", frame=frame)


def _set(pb, rx=0.0, ry=0.0, rz=0.0, loc=(0, 0, 0)):
    pb.rotation_euler = (rx, ry, rz)
    pb.location = loc


def _make_actions(arm, unit):
    """Procedural authoring actions (24 fps): Idle 72f, Walk 24f loop, HitReact 18f, Death 48f.
    Bone local X ~ sagittal swing for downward bones (verified visually per unit)."""
    import math as _m
    bones = arm.pose.bones
    def new_action(name, fend):
        act = bpy.data.actions.new(unit + "_" + name)
        act.use_fake_user = True
        arm.animation_data_create()
        arm.animation_data.action = act
        return act
    # IDLE
    act = new_action("Idle", 72)
    for f in range(0, 73, 6):
        t = f / 24.0
        br = _m.sin(t * 1.4)
        for nm, pb in bones.items():
            pb.rotation_mode = 'XYZ'
            if nm == "UpperTorso": _set(pb, rx=.012 * br, rz=.010 * _m.sin(t * .7))
            elif nm == "Head": _set(pb, ry=.10 * _m.sin(t * .45), rx=.015 * br)
            elif nm in ("RightUpperArm", "LeftUpperArm"): _set(pb, rx=-.018 * br)
            elif nm == "HumanoidRootPart": _set(pb, loc=(0, 0, .008 * br))
            else: _set(pb)
            _key_pose(pb, f)
    # WALK (in-place, 24f loop, diagonal arm sway scaled down: weapon arm stays on rifle)
    act = new_action("Walk", 24)
    for f in range(0, 25, 3):
        p_ = 2 * _m.pi * f / 24.0
        for nm, pb in bones.items():
            pb.rotation_mode = 'XYZ'
            if nm == "RightUpperLeg": _set(pb, rx=.48 * _m.sin(p_), loc=(0, 0, 0))
            elif nm == "LeftUpperLeg": _set(pb, rx=.48 * _m.sin(p_ + _m.pi), loc=(0, 0, 0))
            elif nm == "RightLowerLeg": _set(pb, rx=-.55 * max(0.0, _m.sin(p_ - .9)), loc=(0, 0, 0))
            elif nm == "LeftLowerLeg": _set(pb, rx=-.55 * max(0.0, _m.sin(p_ + _m.pi - .9)), loc=(0, 0, 0))
            elif nm == "RightFoot": _set(pb, rx=-.18 * _m.sin(p_ - .5), loc=(0, 0, 0))
            elif nm == "LeftFoot": _set(pb, rx=-.18 * _m.sin(p_ + _m.pi - .5), loc=(0, 0, 0))
            elif nm == "UpperTorso": _set(pb, rx=.045, rz=.02 * _m.sin(p_), loc=(0, 0, .015 * abs(_m.sin(p_))))
            elif nm == "Head": _set(pb, ry=.05 * _m.sin(p_), rx=.02)
            elif nm in ("RightUpperArm", "LeftUpperArm"): _set(pb, rx=.06 * _m.sin(p_ + (0 if nm.startswith("Right") else _m.pi)))
            elif nm in ("RightLowerArm", "LeftLowerArm"): _set(pb, rx=-.10)
            elif nm == "HumanoidRootPart": _set(pb, loc=(0, 0, .02 * abs(_m.sin(p_))))
            else: _set(pb)
            _key_pose(pb, f)
    # HIT REACT (18f): torso jolt back, head snap, arms flinch, settle
    act = new_action("HitReact", 18)
    keys = [(0, 0, 0), (3, -.16, -.10), (7, -.08, -.05), (12, -.02, -.01), (18, 0, 0)]
    for f, trx, hrx in keys:
        for nm, pb in bones.items():
            pb.rotation_mode = 'XYZ'
            if nm == "UpperTorso": _set(pb, rx=trx)
            elif nm == "Head": _set(pb, rx=hrx, ry=.08 * trx * 10)
            elif nm in ("RightUpperArm", "LeftUpperArm"): _set(pb, rx=trx * 1.6)
            else: _set(pb)
            _key_pose(pb, f)
    # DEATH / SHUTDOWN (48f): collapse to ground, hold
    act = new_action("Death", 48)
    dkeys = [(0, 0, 0, 0), (10, -.35, -.2, -.15), (22, -.85, -1.15, -.5), (34, -.98, -1.35, -.6), (48, -.98, -1.35, -.6)]
    for f, dz, trx, hrx in dkeys:
        for nm, pb in bones.items():
            pb.rotation_mode = 'XYZ'
            k = f / 48.0
            if nm == "HumanoidRootPart": _set(pb, rx=trx * .35, loc=(0, -.25 * k, dz * .92))
            elif nm == "UpperTorso": _set(pb, rx=trx)
            elif nm == "Head": _set(pb, rx=hrx, ry=.3 * k)
            elif nm in ("RightUpperArm",): _set(pb, rx=trx * .8, rz=.3 * k)
            elif nm in ("LeftUpperArm",): _set(pb, rx=trx * .6, rz=-.25 * k)
            elif nm in ("RightUpperLeg", "LeftUpperLeg"): _set(pb, rx=trx * .30)
            elif nm in ("RightLowerLeg", "LeftLowerLeg"): _set(pb, rx=-.5 * k)
            else: _set(pb)
            _key_pose(pb, f)
    arm.animation_data.action = None
    for pb in arm.pose.bones:  # reset to rest pose (last keyed Death values would otherwise linger)
        pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.scene.frame_set(1)
    print("ASC3 rig actions:", [a.name for a in bpy.data.actions if a.name.startswith(unit + "_")])


def setup_studio():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    if bg: bg.inputs[0].default_value = (.16, .17, .19, 1); bg.inputs[1].default_value = .55
    import math as _m
    def _sun(nm, loc, e, rot):
        li = bpy.data.lights.new(nm, 'SUN'); li.energy = e
        o = bpy.data.objects.new(nm, li); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
    _sun('ASC3_Key', (3, 4, 6), 3.0, (_m.radians(50), 0, _m.radians(35)))
    _sun('ASC3_Rim', (-4, -3, 5), 1.6, (_m.radians(60), 0, _m.radians(-120)))
    _sun('ASC3_Fill', (-3, 5, 2), 1.0, (_m.radians(70), 0, _m.radians(-35)))
    cd = bpy.data.cameras.new('ASC3_Cam'); cd.lens = 42
    cam = bpy.data.objects.new('ASC3_Cam', cd); sc.collection.objects.link(cam)
    cam.location = (2.4, 3.4, 1.7)
    tgt = V((0, 0, 1.0)); d = tgt - V(cam.location)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    return cam


if not globals().get('NO_BUILD'):
    _asc3_main()
