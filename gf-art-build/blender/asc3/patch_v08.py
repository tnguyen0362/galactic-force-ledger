"""patch_v08 (teach make_asc3.py): v0.4 geometry micro-batch.
- legw: per-archetype leg armour thickness (scale leg bms X/Y about joints) for lifted heavies
- _leg shin guard aligned to knee->ankle segment (rot_y/rot_x from segment direction)
- Walker supersede shin guard aligned likewise
- Prime front tabard shortened (was ground-length black slab)
"""
import pathlib

p = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
s = p.read_text(encoding="utf-8")

def ins_after(anchor, addition, label):
    global s
    assert s.count(anchor) == 1, (label, s.count(anchor))
    s = s.replace(anchor, anchor + addition)

# 1) legw values in _SP (unique leg= anchors; Assault leg=1.02 now has lift=.08 after it)
for leg_old, lw in (("leg=1.02, lift=.08, wpn=", "1.12"),   # Assault
                    ("leg=1.26, lift=.60, wpn=", "1.30"),   # Exo
                    ("leg=1.22, lift=1.05, wpn=", "1.50")): # Prime
    assert s.count(leg_old) == 1, leg_old
    s = s.replace(leg_old, leg_old.replace(", wpn=", f", legw={lw}, wpn="))
print("legw values inserted")

# 2) build(): leg thickness scaling after existing right-leg scale, before mirroring.
#    Anchor is inside a rep() in make_asc3 - patch the rep's NEW text.
anchor2 = """    if SP["leg"] != 1.0:
        for _k in ("RightUpperLeg", "RightLowerLeg", "RightFoot"):
            scale_about(rl[_k], J[_k].x, J[_k].y, SP["leg"], SP["leg"])"""
assert s.count(anchor2) == 1, s.count(anchor2)
s = s.replace(anchor2, anchor2 + """
    _legw = SP.get("legw", 1.0)
    if _legw != 1.0:
        for _k in ("RightUpperLeg", "RightLowerLeg", "RightFoot"):
            scale_about(rl[_k], J[_k].x, J[_k].y, _legw, _legw)""")
print("legw build scaling inserted")

# 3) Prime tabard shorten: inside extras rep text (Archon branch)
old_tab = 'cape(TF_, 1.02, .22, .16, .20, .22, .26, "strap", panels=3)'
assert s.count(old_tab) == 1
s = s.replace(old_tab, 'cape(TF_, 1.02, .55 if A == "Prime" else .22, .16, .20, .22, .26, "strap", panels=3)')

# 4) _leg guard alignment + walker supersede guard alignment (inside APPEND literal)
old_g = """    if guard:
        gm = V(knee).lerp(V(ankle), .4)
        _box(lo, (gm.x + sx * lr * .5, gm.y, gm.z), (lr * 1.3, lr * 1.9, lr * 4.2), "skin", bev=lr * .2)"""
assert s.count(old_g) == 1
new_g = """    if guard:
        gm = V(knee).lerp(V(ankle), .4)
        _ry = math.atan2(knee[0] - ankle[0], knee[2] - ankle[2])
        _rx = -math.atan2(knee[1] - ankle[1], knee[2] - ankle[2])
        _box(lo, (gm.x + sx * lr * .5, gm.y, gm.z), (lr * 1.3, lr * 1.9, lr * 4.2), "skin", rot=(_rx, _ry, 0), bev=lr * .2)"""
s = s.replace(old_g, new_g)

old_w = """        _box(lo, (gm.x + sx * .10, gm.y, gm.z), (.36, .44, 1.15), "plate", bev=.05)
        _box(lo, (gm.x + sx * .29, gm.y, gm.z + .18), (.04, .26, .44), "trim", bev=.012)"""
assert s.count(old_w) == 1
new_w = """        _ry = math.atan2(knee[0] - ank[0], knee[2] - ank[2])
        _rx = -math.atan2(knee[1] - ank[1], knee[2] - ank[2])
        _box(lo, (gm.x + sx * .10, gm.y, gm.z), (.36, .44, 1.15), "plate", rot=(_rx, _ry, 0), bev=.05)
        _box(lo, (gm.x + sx * .29, gm.y, gm.z + .18), (.04, .26, .44), "trim", rot=(_rx, _ry, 0), bev=.012)"""
s = s.replace(old_w, new_w)

p.write_text(s, encoding="utf-8")
print("make_asc3 patched v08 (legw, guard alignment, Prime tabard)")
