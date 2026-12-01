"""Replace the two corner pieces with clean L-junctions."""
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


OUTER = '''@piece("walls", "Wall_Corner_Outer", "outer L corner: pier with two recessed arms", (350, 800))
def _(r):
    arm = 7.14
    t2 = T / 2
    # corner pier (reads taller than the arms: a corner tower stub)
    cbox(r, "wco_pier", "BK_Frame", -1.30, 1.30, -1.30, 1.30, 0, H + 0.15, ch=0.18, taper=0.05)
    cbox(r, "wco_pierbase", "BK_Soil", -1.62, 1.62, -1.62, 1.62, 0, 1.15, ch=0.14, taper=0.10)
    cbox(r, "wco_piercap", "BK_Frame", -1.46, 1.46, -1.46, 1.46, H + 0.15, H + 0.72, ch=0.12, taper=0.26)
    for s in (-1, 1):
        recess(r, "wco_pface%d" % s, "BK_Panel", 0, 5.4, 1.9, 6.2, s * 1.32, s * 1.00,
               depth=0.11, rim=0.15, side=s)
    # +X arm
    cbox(r, "wco_armx", "BK_Frame", 1.24, arm, -0.70, 0.70, 0, H - 0.80, ch=0.11)
    recess(r, "wco_armxf", "BK_Panel", (1.35 + arm) / 2, 5.6, arm - 1.65, 6.0, -0.72, -0.42,
           depth=0.11, rim=0.16, side=-1)
    cbox(r, "wco_armxcap", "BK_Frame", 1.24, arm, -0.84, 0.84, H - 0.80, H - 0.06, ch=0.10, taper=0.14)
    # +Y arm
    cbox(r, "wco_army", "BK_Frame", -0.70, 0.70, 1.24, arm, 0, H - 0.80, ch=0.11)
    recess(r, "wco_armyf", "BK_Panel", -0.72, 5.6, arm - 1.65, 6.0, (1.35 + arm) / 2, (1.30 + arm) / 2 + 0.30,
           depth=0.11, rim=0.16, side=1)
    cbox(r, "wco_armycap", "BK_Frame", -0.84, 0.84, 1.24, arm, H - 0.80, H - 0.06, ch=0.10, taper=0.14)
    # engineered corner gusset tucked inside the junction
    rbox(r, "wco_gusset", "BK_Frame", 0.62, 0.62, 4.1, 1.05, 0.34, 5.4, rz=-45)
    slit(r, "wco_hz", "BK_Hazard", -1.30, 1.30, -1.64, 0.50, 0.86, depth=0.05)
    box(r, "wco_glow", "BK_Glow", -0.42, 0.42, -1.34, -1.30, 2.2, 8.6)'''

INNER = '''@piece("walls", "Wall_Corner_Inner", "inside corner with buttress post", (300, 700))
def _(r):
    arm = 7.14
    cbox(r, "wci_post", "BK_Frame", -1.48, 1.48, -1.48, 1.48, 0, H + 0.10, ch=0.20, taper=0.05)
    cbox(r, "wci_base", "BK_Soil", -1.80, 1.80, -1.80, 1.80, 0, 1.20, ch=0.16, taper=0.12)
    cbox(r, "wci_cap", "BK_Frame", -1.62, 1.62, -1.62, 1.62, H + 0.10, H + 0.64, ch=0.10, taper=0.28)
    cbox(r, "wci_armx", "BK_Frame", 1.44, arm, -0.70, 0.70, 0, H - 0.82, ch=0.11)
    cbox(r, "wci_army", "BK_Frame", -0.70, 0.70, 1.44, arm, 0, H - 0.82, ch=0.11)
    recess(r, "wci_fx", "BK_Panel", (1.55 + arm) / 2, 5.5, arm - 1.75, 5.9, -0.72, -0.42,
           depth=0.11, rim=0.16, side=-1)
    recess(r, "wci_fy", "BK_Panel", -0.72, 5.5, arm - 1.75, 5.9, (1.55 + arm) / 2, (1.50 + arm) / 2 + 0.30,
           depth=0.11, rim=0.16, side=1)
    for s in (-1, 1):
        cbox(r, "wci_buttress%d" % s, "BK_Frame", s * 1.48 - 0.30, s * 1.48 + 0.30,
             -1.80, -1.44, 0, H - 1.6, ch=0.08, taper=0.06)
    slit(r, "wci_hz", "BK_Hazard", -1.44, 1.44, -1.82, 0.52, 0.90, depth=0.05)
    box(r, "wci_glow", "BK_Glow", -0.40, 0.40, -1.52, -1.48, 2.4, 8.4)'''

for name, blk in (("Wall_Corner_Outer", OUTER), ("Wall_Corner_Inner", INNER)):
    replace_piece(PATH, name, blk)
    print("rebuilt", name)
