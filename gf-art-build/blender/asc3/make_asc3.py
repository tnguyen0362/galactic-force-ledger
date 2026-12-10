"""make_asc3: transform asc2_gen.py -> asc3_gen.py (ivory/red Ascendancy v3).
Idempotent-ish: asserts every replacement lands exactly the expected count.
Run with any python3. Source: gf-art-build/blender/asc2/asc2_gen.py (repo copy, canonical pipeline input).
Output: gf-art-build/blender/asc3/asc3_gen.py  (overwrites; rerun after editing asc2_gen).
"""
import pathlib, sys

SRC = pathlib.Path(r"C:\Users\tnguy\galactic-force\gf-art-build\blender\asc2\asc2_gen.py")
DST = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\asc3_gen.py")
s = SRC.read_text(encoding="utf-8")
orig_len = len(s)

def rep(old, new, n=1, label=""):
    global s
    c = s.count(old)
    assert c == n, f"PATCH FAIL {label}: expected {n} found {c} for {old[:70]!r}"
    s = s.replace(old, new)

# --- header ---------------------------------------------------------------
rep('''"""asc2_gen: Ascendancy infantry v2 (reference-board faithful, authored at FINAL scale, no post-fit scaling).
exec(open(path).read(), ns) with ns["ARCH"] = "Rifleman" (others later). Builds collection ASC2_SRC.
Metres, Z up, character faces +Y, character RIGHT = +X. Human R15 reference = 1.70 m (5.458 studs) -> K = 3.21 studs/m.
Part names + joints == RigBuilder contract (HumanoidRootPart.. FootR, Rifle, Glow_*), so EnemyAnimClient is unchanged.
"""''',
'''"""asc3_gen: Ascendancy v3 (ivory ceramic + Ascendancy red, reference-sheet direction 2026-12-09).
Derived from asc2_gen (see make_asc3.py). exec(open(path).read(), ns) with ns["ARCH"] in
{Synth, Assault, Infiltrator, Support, Shield, Exo, Officer, Prime} or ns["UNIT"] in {Hound, Drone, Walker}.
Builds collection ASC3_<arch>. Metres, Z up, faces +Y, RIGHT = +X. Human R15 = 1.70 m (5.458 studs) -> K=3.2106.
Part names + joints == RigBuilder contract (HumanoidRootPart.. FootR, Rifle, Glow_*); EnemyAnimClient unchanged.
Machine builders (Hound/Drone/Walker) append part-separated rigid assemblies + build_rig() armature helpers.
"""''', 1, "header")

# --- archetype table --------------------------------------------------------
rep('''    "Archon":    dict(hs=1.215/1.125, tw=1.20, td=0.84, PR=1.45, PL=1.45, leg=1.08, wpn="Command",    g2=(.345, -.04)),
}''',
'''    "Archon":    dict(hs=1.215/1.125, tw=1.20, td=0.84, PR=1.45, PL=1.45, leg=1.08, wpn="Command",    g2=(.345, -.04)),
    # asc3 roster (v3 sheet): Synth/Assault/Infiltrator/Support/Shield/Exo/Officer/Prime
    "Synth":      dict(hs=1.100/1.125, tw=1.10, td=0.78, PR=1.00, PL=1.22, leg=1.00, wpn="Service",    g2=(.345, -.04)),
    "Assault":    dict(hs=1.120/1.125, tw=1.18, td=0.84, PR=1.32, PL=1.38, leg=1.02, lift=.08, legw=1.12, wpn="Carbine",    g2=(.300, -.04)),
    "Infiltrator":dict(hs=1.060/1.125, tw=0.94, td=0.68, PR=0.64, PL=0.74, leg=0.98, wpn="Carbine",    g2=(.260, -.03)),
    "Support":    dict(hs=1.110/1.125, tw=1.09, td=0.80, PR=0.98, PL=1.08, leg=1.00, wpn="Service",    g2=(.345, -.04)),
    "Shield":     dict(hs=1.120/1.125, tw=1.16, td=0.86, PR=1.24, PL=0.92, leg=1.03, lift=.03, wpn="Carbine",    g2=(.300, -.04)),
    "Exo":        dict(hs=1.240/1.125, tw=1.38, td=1.02, PR=1.62, PL=1.70, leg=1.26, lift=.60, legw=1.30, wpn="Suppressor", g2=(.380, -.05)),
    "Officer":    dict(hs=1.150/1.125, tw=1.08, td=0.78, PR=1.02, PL=1.10, leg=1.04, lift=.04, wpn="Command",    g2=(.345, -.04)),
    "Prime":      dict(hs=1.380/1.125, tw=1.32, td=0.98, PR=1.55, PL=1.60, leg=1.22, lift=1.05, legw=1.50, wpn="Command",    g2=(.380, -.05)),
}''', 1, "_SP")

rep('''DIM = {"Archon": dict(h=1.2, w=1.28, d=1.2), "Rifleman": dict(h=1.10, w=1.18, d=1.15), "Vanguard": dict(h=1.10, w=1.12, d=1.10),
       "Marksman": dict(h=1.12, w=1.14, d=1.12), "Heavy": dict(h=1.15, w=1.30, d=1.25),
       "Commander": dict(h=1.15, w=1.23, d=1.20)}[ARCH]''',
'''DIM = {"Archon": dict(h=1.2, w=1.28, d=1.2), "Rifleman": dict(h=1.10, w=1.18, d=1.15), "Vanguard": dict(h=1.10, w=1.12, d=1.10),
       "Marksman": dict(h=1.12, w=1.14, d=1.12), "Heavy": dict(h=1.15, w=1.30, d=1.25),
       "Commander": dict(h=1.15, w=1.23, d=1.20),
       "Synth": dict(h=1.10, w=1.18, d=1.15), "Assault": dict(h=1.12, w=1.24, d=1.18),
       "Infiltrator": dict(h=1.06, w=1.02, d=1.05), "Support": dict(h=1.11, w=1.18, d=1.22),
       "Shield": dict(h=1.12, w=1.26, d=1.20), "Exo": dict(h=1.30, w=1.48, d=1.35),
       "Officer": dict(h=1.15, w=1.20, d=1.18), "Prime": dict(h=1.35, w=1.42, d=1.32)}[ARCH]''', 1, "DIM")

# --- palette ------------------------------------------------------------------
rep('''PAL = {   # slot -> meaning: suit=flex undersuit, plate=obsidian armor, trim=bronze, strap=violet-gray armor, skin=ivory ceramic, dark=gunmetal
    "suit": srgb("#15131a"), "plate": srgb("#26232E"), "trim": srgb("#C9A24A"),
    "strap": srgb("#51465E"), "skin": srgb("#D6CBB4"), "dark": srgb("#121117"),
}
ROUGH = {"suit": 0.85, "plate": 0.42, "trim": 0.35, "strap": 0.50, "skin": 0.45, "dark": 0.55}
METAL = {"suit": 0.0, "plate": 0.30, "trim": 0.85, "strap": 0.25, "skin": 0.0, "dark": 0.45}''',
'''PAL = {   # asc3 slots (order fixed, MI): suit=undersuit, plate=ivory ceramic, trim=Ascendancy red paint, strap=gunmetal, skin=pale gray, dark=graphite
    "suit": srgb("#17181A"), "plate": srgb("#CFC6BA"), "trim": srgb("#7C3333"),
    "strap": srgb("#4A4A4E"), "skin": srgb("#9A968E"), "dark": srgb("#232426"),
}
ROUGH = {"suit": 0.85, "plate": 0.48, "trim": 0.55, "strap": 0.42, "skin": 0.52, "dark": 0.50}
METAL = {"suit": 0.0, "plate": 0.05, "trim": 0.15, "strap": 0.75, "skin": 0.35, "dark": 0.60}''', 1, "PAL")

rep('nm = "H8_" + k', 'nm = "ASC3_" + k', 1, "matname")
rep('''        out.append(m)
    return out''',
'''        out.append(m)
    gm = bpy.data.materials.get("ASC3_glow") or bpy.data.materials.new("ASC3_glow")
    gm.use_nodes = True
    gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = (0.30, 0.012, 0.008, 1)
    gb.inputs["Emission Color"].default_value = (1.0, 0.020, 0.012, 1)
    gb.inputs["Emission Strength"].default_value = 2.2
    gb.inputs["Roughness"].default_value = 0.35
    return out''', 1, "glowmat")
rep('bpy.data.materials["ASC2_glow"]', 'bpy.data.materials["ASC3_glow"]', 1, "glowref")
rep('coll_name = coll_name or ("ASC2_" + ARCH)', 'coll_name = coll_name or ("ASC3_" + ARCH)', 1, "collname")
rep('    hull(g, [(-.008, .2155, 1.285), (.008, .2155, 1.285), (-.008, .2165, 1.585), (.008, .2165, 1.585), (0, .2135, 1.285), (0, .2135, 1.585)], 0, bev=0)   # chest seam\n', '', 1, "chest-seam-off")
rep('    for _s in (1, -1):\n        hull(g, [(_s * .03, .2285, 1.338), (_s * .21, .2, 1.338), (_s * .03, .2285, 1.346), (_s * .21, .2, 1.346), (_s * .03, .2235, 1.338), (_s * .21, .195, 1.338)], 0, bev=0)  # pec under-seam\n', '', 1, "pec-seam-off")
rep('    hull(g, [(-.032, .292, 1.43), (.032, .292, 1.43), (0, .296, 1.465), (0, .296, 1.395), (0, .270, 1.43)], 0)\n', '', 1, "gem-off")
rep('hull(bm, sym([(.045, .205, 1.112), (.045, .225, 1.175), (0, .23, 1.175), (0, .23, 1.112)]), "trim")', 'hull(bm, sym([(.045, .205, 1.112), (.045, .225, 1.175), (0, .23, 1.175), (0, .23, 1.112)]), "strap")', 1, "buckle-strap")
rep('HI = ARCH in ("Heavy", "Commander", "Archon")', 'HI = ARCH in ("Heavy", "Commander", "Archon", "Exo", "Officer", "Prime", "Shield", "Support")', 1, "HI")
rep("    hs = SP[\"hs\"]",
"""    if LIFT:
        for _k in ('UpperTorso', 'LowerTorso', 'Glow_UpperTorso', 'TabardF', 'TabardB', 'Head', 'Glow_Head', 'Cape',
                   'Shield', 'Glow_Shield'):  # arms/rifle built from lifted joints already - do NOT translate
            if _k in allp:
                bmesh.ops.translate(allp[_k], vec=(0, 0, LIFT), verts=allp[_k].verts[:])
    hs = SP[\"hs\"]""", 1, "lift-translate")
rep('    if SP["leg"] != 1.0:\n        for _k in ("RightUpperLeg", "RightLowerLeg", "RightFoot"):\n            scale_about(rl[_k], J[_k].x, J[_k].y, SP["leg"], SP["leg"])',
'''    if SP["leg"] != 1.0:
        for _k in ("RightUpperLeg", "RightLowerLeg", "RightFoot"):
            scale_about(rl[_k], J[_k].x, J[_k].y, SP["leg"], SP["leg"])
    _legw = SP.get("legw", 1.0)
    if _legw != 1.0:
        for _k in ("RightUpperLeg", "RightLowerLeg", "RightFoot"):
            scale_about(rl[_k], J[_k].x, J[_k].y, _legw, _legw)''', 1, "legw-scale")
rep("hull(g, [(-.095, .205, 1.770), (.095, .205, 1.770), (-.095, .205, 1.738), (.095, .205, 1.738), (-.05, .247, 1.770), (.05, .247, 1.770), (-.05, .247, 1.738), (.05, .247, 1.738), (0, .266, 1.766), (0, .266, 1.742)], 0)",
      "hull(g, [(-.095, .200, 1.770), (.095, .200, 1.770), (-.095, .200, 1.738), (.095, .200, 1.738), (-.05, .230, 1.770), (.05, .230, 1.770), (-.05, .230, 1.738), (.05, .230, 1.738), (0, .242, 1.766), (0, .242, 1.742)], 0)", 1, "visor-recess")
rep('hull(bm, sym([(.11, -.225, 1.50), (.11, -.31, 1.47), (.095, -.31, 1.30), (.11, -.22, 1.28)]), "dark")',
    'hull(bm, sym([(.11, -.225, 1.50), (.11, -.31, 1.47), (.095, -.31, 1.30), (.11, -.22, 1.28)]), "plate")', 1, "backmod-plate")

rep("SH = 0.445 * SP['tw']",
"""LIFT = SP.get("lift", 0.0)
for _k in ("HumanoidRootPart", "LowerTorso", "UpperTorso", "Head", "TabardF", "TabardB", "Cape", "RightUpperLeg", "LeftUpperLeg"):
    J[_k] = J[_k] + V((0, 0, LIFT))
SH = 0.445 * SP['tw']""", 1, "lift-J")
rep("SH_R, SH_L = V((SH, 0.0, 1.50)), V((-SH, 0.0, 1.50))",
    "SH_R, SH_L = V((SH, 0.0, 1.50 + LIFT)), V((-SH, 0.0, 1.50 + LIFT))", 1, "lift-SH")
rep("GRIP_A = V((0.165, 0.275, 1.285))",
    "GRIP_A = V((0.165, 0.275, 1.285 + LIFT))", 1, "lift-GRIP")
rep("    EL_L, WR_L, F_L = solve_arm(SH_L, SH_L + V((-0.045, 0.02, -_reach)), V((0.0, -0.30, -1)))",
"""    EL_L, WR_L, F_L = solve_arm(SH_L, SH_L + V((-0.045, 0.02, -_reach)), V((0.0, -0.30, -1)))
    if ARCH == "Shield":  # left hand grips the shield housing (B4)
        EL_L, WR_L, F_L = solve_arm(SH_L, V((0.06, 0.295, 1.05 + LIFT)), V((-0.3, -0.2, -1)))""", 1, "shield-grip")



# --- emblem: material parameter ----------------------------------------------
i0 = s.index("def emblem("); i1 = s.index("def spike(")
seg = s[i0:i1]
seg2 = seg.replace("def emblem(bm, c, sc=1.0):", "def emblem(bm, c, sc=1.0, mat=\"trim\"):")
seg2 = seg2.replace(', "trim", bev=0)', ', mat, bev=0)')
assert seg2.count(", mat, bev=0)") == 2, seg2
s = s[:i0] + seg2 + s[i1:]

# --- improved energy rifle -----------------------------------------------------
i0 = s.index("def part_rifle():"); i1 = s.index("def scale_about(")
new_rifle = '''def part_rifle():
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


'''
s = s[:i0] + new_rifle + s[i1:]

# --- extras: new archetype branches ---------------------------------------------
rep('''    elif A in ("Commander", "Archon"):
        arch = A == "Archon"''',
'''    elif A in ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer"):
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
        arch = A in ("Archon", "Prime")''', 1, "extras-new")

# Prime additions inside Commander/Archon branch: mast antennas + I-visor after arch cape block.
rep('''        if arch:
            cape(TF_, 1.02, .22, .16, .20, .22, .26, "strap", panels=3)''',
'''        if A == "Prime":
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
            hull(glow_t, [(-.20, -.525, 1.24), (-.17, -.525, 1.24), (-.20, -.525, 1.54),6812, (-.17, -.525, 1.54),
                          (-.198, -.545, 1.24), (-.172, -.545, 1.24), (-.198, -.545, 1.54), (-.172, -.545, 1.54)], 0, bev=0) if False else None
            hull(glow_t, [(-.20, -.525, 1.24), (-.17, -.525, 1.24), (-.20, -.525, 1.54), (-.17, -.525, 1.54),
                          (-.198, -.545, 1.24), (-.172, -.545, 1.24), (-.198, -.545, 1.54), (-.172, -.545, 1.54)], 0, bev=0)
        if arch:
            cape(TF_, 1.02, .55 if A == "Prime" else .22, .16, .20, .22, .26, "strap", panels=3)''', 1, "prime-masts")

# fix the accidental dead line above (keep source clean)
rep('''            hull(glow_t, [(-.20, -.525, 1.24), (-.17, -.525, 1.24), (-.20, -.525, 1.54),6812, (-.17, -.525, 1.54),
                          (-.198, -.545, 1.24), (-.172, -.545, 1.24), (-.198, -.545, 1.54), (-.172, -.545, 1.54)], 0, bev=0) if False else None
''', '', 1, "prime-deadline")

# --- main dispatch: machines ------------------------------------------------------
rep('''if not globals().get('NO_BUILD'):
    OBJS = build()''',
'''def _asc3_main():
    if globals().get("UNIT", ARCH) in ("Hound", "Drone", "Walker"):
        OBJS = build_machine(globals().get("UNIT", ARCH))
    else:
        OBJS = build()
    if globals().get("RIG") and globals().get("UNIT", ARCH) not in ("Hound", "Drone", "Walker"):
        RIG_OBJS = build_rig(OBJS, JF, PARENT, ARCH)''', 1, "dispatch")

# shield synth: drop rifle parts (shield is the equipment; rifle would intersect it)
rep('''        elif A == "Shield":
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.46), 1.1)''',
'''        elif A == "Shield":
            P.pop("Rifle", None); P.pop("Glow_Rifle", None)
            emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.46), 1.1)''', 1, "shield-norifle")

APPEND = r'''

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
'''

s = s.rstrip() + "\n" + APPEND + "\n\nif not globals().get('NO_BUILD'):\n    _asc3_main()\n"
DST.write_text(s, encoding="utf-8")
print(f"WROTE {DST}  {orig_len} -> {len(s)} chars, lines={s.count(chr(10))}")
