"""patch_v09 (teach make_asc3.py): D8 fix — Prime flagship rear power block.
Was: plain dark "strap" slab (rear proof: dominant black box, only the off-centre glow strip read).
Now: ceramic "plate" block (mirrors Exo rear treatment) + pale "skin" top-cap/bottom-skirt plates
+ two proud "strap" cooling fins on the rear face. Existing off-centre glow strip kept (clear of fins).
Anchor is inside the prime-masts rep() literal in make_asc3.py.
"""
import pathlib

p = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
s = p.read_text(encoding="utf-8")

old = '''            hull(U_, [(-.30, -.22, 1.10), (.30, -.22, 1.10), (-.30, -.52, 1.10), (.30, -.52, 1.10),
                      (-.30, -.22, 1.68), (.30, -.22, 1.68), (-.30, -.52, 1.68), (.30, -.52, 1.68)], "strap", bev=0.010)  # flagship rear power block'''
assert s.count(old) == 1, s.count(old)

new = '''            hull(U_, [(-.30, -.22, 1.10), (.30, -.22, 1.10), (-.30, -.52, 1.10), (.30, -.52, 1.10),
                      (-.30, -.22, 1.68), (.30, -.22, 1.68), (-.30, -.52, 1.68), (.30, -.52, 1.68)], "plate", bev=0.010)  # flagship rear power block (ceramic, D8)
            hull(U_, [(-.24, -.52, 1.585), (.24, -.52, 1.585), (-.24, -.548, 1.585), (.24, -.548, 1.585),
                      (-.24, -.52, 1.665), (.24, -.52, 1.665), (-.24, -.548, 1.665), (.24, -.548, 1.665)], "skin", bev=0.005)  # rear top cap plate
            hull(U_, [(-.24, -.52, 1.10), (.24, -.52, 1.10), (-.24, -.548, 1.10), (.24, -.548, 1.10),
                      (-.24, -.52, 1.185), (.24, -.52, 1.185), (-.24, -.548, 1.185), (.24, -.548, 1.185)], "skin", bev=0.005)  # rear bottom skirt plate
            for _fx in (-0.02, 0.17):  # proud cooling fins (clear of the glow strip at x -.20..-.17)
                hull(U_, [(_fx - .04, -.52, 1.24), (_fx + .04, -.52, 1.24), (_fx - .04, -.575, 1.24), (_fx + .04, -.575, 1.24),
                          (_fx - .04, -.52, 1.56), (_fx + .04, -.52, 1.56), (_fx - .04, -.575, 1.56), (_fx + .04, -.575, 1.56)], "strap", bev=0.004)'''

s = s.replace(old, new)
p.write_text(s, encoding="utf-8")
print("make_asc3 patched v09 (Prime rear block D8)")
