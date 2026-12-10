"""patch_v02: remove asc2 chest glow seam/gem/pec-seams from asc3 (v0.2 readability fix).
Edits asc3_gen.py directly AND teaches make_asc3.py to apply the same removals on regen."""
import pathlib

SEAM = "    hull(g, [(-.008, .2155, 1.285), (.008, .2155, 1.285), (-.008, .2165, 1.585), (.008, .2165, 1.585), (0, .2135, 1.285), (0, .2135, 1.585)], 0, bev=0)   # chest seam\n"
PEC = "    for _s in (1, -1):\n        hull(g, [(_s * .03, .2285, 1.338), (_s * .21, .2, 1.338), (_s * .03, .2285, 1.346), (_s * .21, .2, 1.346), (_s * .03, .2235, 1.338), (_s * .21, .195, 1.338)], 0, bev=0)  # pec under-seam\n"
GEM = "    hull(g, [(-.032, .292, 1.43), (.032, .292, 1.43), (0, .296, 1.465), (0, .296, 1.395), (0, .270, 1.43)], 0)\n"

# 1) asc3_gen.py: remove if present (gem already removed in v0.1 patch attempt)
p = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\asc3_gen.py")
s = p.read_text(encoding="utf-8")
for nm, chunk in (("seam", SEAM), ("pec", PEC), ("gem", GEM)):
    if chunk in s:
        assert s.count(chunk) == 1, nm
        s = s.replace(chunk, "")
        print("asc3_gen: removed", nm)
    else:
        print("asc3_gen: already absent", nm)
p.write_text(s, encoding="utf-8")

# 2) make_asc3.py: fix broken gem rep line + add seam/pec reps before it
mp = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
ms = mp.read_text(encoding="utf-8")
# find the broken gem-off rep line and replace whole line
lines = ms.split("\n")
fixed = []
for ln in lines:
    if '"gem-off"' in ln and "rep(" in ln:
        fixed.append("rep(" + repr(SEAM) + ", '', 1, \"chest-seam-off\")")
        fixed.append("rep(" + repr(PEC) + ", '', 1, \"pec-seam-off\")")
        fixed.append("rep(" + repr(GEM) + ", '', 1, \"gem-off\")")
        print("make_asc3: rewrote gem rep -> seam/pec/gem reps")
    else:
        fixed.append(ln)
ms2 = "\n".join(fixed)
assert '"chest-seam-off"' in ms2 and '"pec-seam-off"' in ms2
mp.write_text(ms2, encoding="utf-8")
print("done")
