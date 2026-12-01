"""Rebuild both corner pieces as single continuous L-bodies."""
import ast
import re

PATH = "gfkit_v2_walls_b.py"


def replace_piece(path, name, block):
    s = open(path, encoding="utf-8").read()
    m = re.search(r'@piece\("(\w+)", "%s"' % re.escape(name), s)
    assert m, name
    start = m.start()
    nxt = s.find("\n@piece(", start + 10)
    end = nxt + 1 if nxt != -1 else len(s)
    s = s[:start] + block.rstrip() + "\n\n\n" + s[end:]
    open(path, "w", encoding="utf-8").write(s)
    ast.parse(s)


HEAD = '''from gfkit_v2 import (W, T, H, PIECES, piece, box, rbox, cyl, _obj_va, cbox, recess, band, rib,
                      pad, housing, louvres, slit, jag, rubble, rebar, prism_z, lpts)
'''

OUTER = '''@piece("walls", "Wall_Corner_Outer", "outer L corner: continuous body with pier", (350, 800))
def _(r):
    arm = 7.14
    prism_z(r, "wco_body", "BK_Frame", lpts(arm, T), 1.15, H - 0.80)
    prism_z(r, "wco_cap", "BK_Frame", lpts(arm, T + 0.24), H - 0.80, H - 0.06)
    prism_z(r, "wco_skirt", "BK_Soil", lpts(arm + 0.10, T + 0.34), 0, 1.15)
    # corner pier rising above the arms
    cbox(r, "wco_pier", "BK_Frame", -1.30, 1.30, -1.30, 1.30, 1.15, H + 0.20, ch=0.18, taper=0.05)
    cbox(r, "wco_piercap", "BK_Frame", -1.46, 1.46, -1.46, 1.46, H + 0.20, H + 0.78, ch=0.12, taper=0.26)
    cbox(r, "wco_pierbase", "BK_Soil", -1.60, 1.60, -1.60, 1.60, 0, 1.20, ch=0.13, taper=0.10)
    for s in (-1, 1):
        recess(r, "wco_pface%d" % s, "BK_Panel", 0, 5.6, 1.80, 5.8, s * 1.32, s * 1.02,
               depth=0.10, rim=0.15, side=s)
    # recessed panels on the two outward faces of each arm
    recess(r, "wco_fx", "BK_Panel", (1.9 + arm) / 2, 5.6, arm - 2.2, 5.8, -T / 2 - 0.02, -T / 2 + 0.30,
           depth=0.10, rim=0.16, side=-1)
    recess(r, "wco_fx2", "BK_Panel", (1.9 + arm) / 2, 5.6, arm - 2.2, 5.8, T / 2 + 0.02, T / 2 - 0.30,
           depth=0.10, rim=0.16, side=1)
    recess(r, "wco_fy", "BK_Panel", -T / 2 - 0.02, 5.6, arm - 2.2, 5.8, (1.9 + arm) / 2, (1.9 + arm) / 2 + 0.32,
           depth=0.10, rim=0.16, side=1)
    recess(r, "wco_fy2", "BK_Panel", T / 2 + 0.02, 5.6, arm - 2.2, 5.8, (1.9 + arm) / 2, (1.9 + arm) / 2 - 0.32,
           depth=0.10, rim=0.16, side=-1)
    for s in (-1, 1):
        slit(r, "wco_hz%d" % s, "BK_Hazard", -1.30, 1.30, s * 1.62, 0.50, 0.86, depth=0.05)
    box(r, "wco_glow", "BK_Glow", -0.30, 0.30, -1.34, -1.30, 3.0, 7.6)'''

INNER = '''@piece("walls", "Wall_Corner_Inner", "inside corner: continuous body + buttress post", (300, 700))
def _(r):
    arm = 7.14
    prism_z(r, "wci_body", "BK_Frame", lpts(arm, T), 1.15, H - 0.82)
    prism_z(r, "wci_cap", "BK_Frame", lpts(arm, T + 0.22), H - 0.82, H - 0.08)
    prism_z(r, "wci_skirt", "BK_Soil", lpts(arm + 0.10, T + 0.32), 0, 1.15)
    cbox(r, "wci_post", "BK_Frame", -1.45, 1.45, -1.45, 1.45, 1.15, H + 0.12, ch=0.18, taper=0.05)
    cbox(r, "wci_postcap", "BK_Frame", -1.60, 1.60, -1.60, 1.60, H + 0.12, H + 0.66, ch=0.10, taper=0.26)
    cbox(r, "wci_postbase", "BK_Soil", -1.72, 1.72, -1.72, 1.72, 0, 1.20, ch=0.14, taper=0.10)
    for s in (-1, 1):
        recess(r, "wci_pface%d" % s, "BK_Panel", -0.62, 5.6, 1.5, 5.6, s * 1.47 * 0 + s * 1.47, s * 1.20,
               depth=0.10, rim=0.14, side=s)
    recess(r, "wci_gx", "BK_Panel", (1.9 + arm) / 2, 5.6, arm - 2.2, 5.8, -T / 2 - 0.02, -T / 2 + 0.30,
           depth=0.10, rim=0.16, side=-1)
    recess(r, "wci_gy", "BK_Panel", -T / 2 - 0.02, 5.6, arm - 2.2, 5.8, (1.9 + arm) / 2, (1.9 + arm) / 2 + 0.32,
           depth=0.10, rim=0.16, side=1)
    for s in (-1, 1):
        slit(r, "wci_hz%d" % s, "BK_Hazard", -1.44, 1.44, s * 1.74, 0.52, 0.90, depth=0.05)
    box(r, "wci_glow", "BK_Glow", -0.28, 0.28, -1.49, -1.45, 3.2, 7.4)'''

# ensure the new primitives are imported
s = open(PATH, encoding="utf-8").read()
if "prism_z" not in s.split("@piece")[0]:
    old_head = '''from gfkit_v2 import (W, T, H, piece, box, rbox, cyl, _obj_va, cbox, recess, band, rib, pad,
                      housing, louvres, slit, jag, rubble, rebar)'''
    assert old_head in s
    s = s.replace(old_head, HEAD.rstrip(), 1)
    open(PATH, "w", encoding="utf-8").write(s)
    ast.parse(s)

for name, blk in (("Wall_Corner_Outer", OUTER), ("Wall_Corner_Inner", INNER)):
    replace_piece(PATH, name, blk)
    print("rebuilt", name)
