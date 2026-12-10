"""patch_v07 (teach make_asc3.py): B2 proportions lift + B4 shield grip + visor recess + back-pack recolor.
- SP gains "lift" (hip/torso/head/arm raise; legs stretch hip->knee, feet stay grounded)
- J + SH + GRIP_A lifted; build() translates upper-body bms by LIFT before hs scale
- Shield (ARMS=down): left arm solved to shield rear grip housing
- Visor glow recessed toward faceplate; back comms module dark->plate; Synth emblem larger
"""
import pathlib

p = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
s = p.read_text(encoding="utf-8")

def ins_after(anchor, addition, label):
    global s
    assert s.count(anchor) == 1, (label, s.count(anchor))
    s = s.replace(anchor, anchor + addition)

# --- 1) lift values in _SP entries (unique leg= anchors) ---
for leg_old, lift in (("leg=1.02, wpn=", ".08"),   # Assault
                      ("leg=1.03, wpn=", ".03"),   # Shield
                      ("leg=1.26, wpn=", ".60"),   # Exo
                      ("leg=1.22, wpn=", "1.05"),  # Prime
                      ("leg=1.04, wpn=", ".04")):  # Officer
    assert s.count(leg_old) == 1, leg_old
    s = s.replace(leg_old, f"leg={leg_old.split(',')[0].split('=')[1]}, lift={lift}, wpn=")
print("lift values inserted")

# --- 2) J lift + SH z + GRIP_A z (these are reps against asc2 source inside make_asc3) ---
ins_after("""rep('HI = ARCH in ("Heavy", "Commander", "Archon")', 'HI = ARCH in ("Heavy", "Commander", "Archon", "Exo", "Officer", "Prime", "Shield", "Support")', 1, "HI")""",
'''
rep("SH = 0.445 * SP['tw']",
"""LIFT = SP.get("lift", 0.0)
for _k in ("HumanoidRootPart", "LowerTorso", "UpperTorso", "Head", "TabardF", "TabardB", "Cape", "RightUpperLeg", "LeftUpperLeg"):
    J[_k] = J[_k] + V((0, 0, LIFT))
SH = 0.445 * SP['tw']""", 1, "lift-J")
rep("SH_R, SH_L = V((SH, 0.0, 1.50)), V((-SH, 0.0, 1.50))",
    "SH_R, SH_L = V((SH, 0.0, 1.50 + LIFT)), V((-SH, 0.0, 1.50 + LIFT))", 1, "lift-SH")
rep("GRIP_A = V((0.165, 0.275, 1.285))",
    "GRIP_A = V((0.165, 0.275, 1.285 + LIFT))", 1, "lift-GRIP")
''', "lift-reps")

# --- 3) Shield left-arm grip solve inside ARMS==down branch ---
ins_after("""rep("GRIP_A = V((0.165, 0.275, 1.285))",
    "GRIP_A = V((0.165, 0.275, 1.285 + LIFT))", 1, "lift-GRIP")""",
'''
rep("    EL_L, WR_L, F_L = solve_arm(SH_L, SH_L + V((-0.045, 0.02, -_reach)), V((0.0, -0.30, -1)))",
"""    EL_L, WR_L, F_L = solve_arm(SH_L, SH_L + V((-0.045, 0.02, -_reach)), V((0.0, -0.30, -1)))
    if ARCH == "Shield":  # left hand grips the shield housing (B4)
        EL_L, WR_L, F_L = solve_arm(SH_L, V((0.06, 0.295, 1.05 + LIFT)), V((-0.3, -0.2, -1)))""", 1, "shield-grip")
''', "shield-grip-rep")

# --- 4) build() lift translate before hs scale ---
ins_after('''rep("    hs = SP[\\"hs\\"]\\n    for bm in allp.values():\\n        bmesh.ops.scale(bm, vec=(1, 1, hs), verts=bm.verts[:])", "hs-anchor-placeholder", 1, "nope")''' if False else """rep('HI = ARCH in ("Heavy", "Commander", "Archon")', 'HI = ARCH in ("Heavy", "Commander", "Archon", "Exo", "Officer", "Prime", "Shield", "Support")', 1, "HI")""",
'''
rep("    hs = SP[\\"hs\\"]",
"""    if LIFT:
        for _k in ('UpperTorso', 'LowerTorso', 'Glow_UpperTorso', 'TabardF', 'TabardB', 'Head', 'Glow_Head', 'Cape',
                   'RightUpperArm', 'RightLowerArm', 'RightHand', 'LeftUpperArm', 'LeftLowerArm', 'LeftHand',
                   'Rifle', 'Glow_Rifle', 'Shield', 'Glow_Shield'):
            if _k in allp:
                bmesh.ops.translate(allp[_k], vec=(0, 0, LIFT), verts=allp[_k].verts[:])
    hs = SP[\\"hs\\"]""", 1, "lift-translate")
''', "lift-build-rep")

# --- 5) visor recess + back module recolor (reps against asc2 source) ---
ins_after("""rep("    hs = SP[\\"hs\\"]",""",
'''\nrep("hull(g, [(-.095, .205, 1.770), (.095, .205, 1.770), (-.095, .205, 1.738), (.095, .205, 1.738), (-.05, .247, 1.770), (.05, .247, 1.770), (-.05, .247, 1.738), (.05, .247, 1.738), (0, .266, 1.766), (0, .266, 1.742)], 0)",
      "hull(g, [(-.095, .200, 1.770), (.095, .200, 1.770), (-.095, .200, 1.738), (.095, .200, 1.738), (-.05, .230, 1.770), (.05, .230, 1.770), (-.05, .230, 1.738), (.05, .230, 1.738), (0, .242, 1.766), (0, .242, 1.742)], 0)", 1, "visor-recess")
rep('hull(bm, sym([(.11, -.225, 1.50), (.11, -.31, 1.47), (.095, -.31, 1.30), (.11, -.22, 1.28)]), "dark")',
    'hull(bm, sym([(.11, -.225, 1.50), (.11, -.31, 1.47), (.095, -.31, 1.30), (.11, -.22, 1.28)]), "plate")', 1, "backmod-plate")
''', "visor-back-reps")

# --- 6) Synth emblem larger (inside extras rep text in this file) ---
old_emb = 'emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.42), 1.15)'
assert s.count(old_emb) == 1
s = s.replace(old_emb, 'emblem(U_, (0, .205 * TORSO_DEPTH + .028, 1.40), 1.5)')

p.write_text(s, encoding="utf-8")
print("make_asc3 patched v07")
