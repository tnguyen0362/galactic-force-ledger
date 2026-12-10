"""patch_v04: repair dispatch rep in make_asc3.py (patch_v03 hit the OLD string instead of NEW)."""
import pathlib

p = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
s = p.read_text(encoding="utf-8")
i0 = s.index("rep('''def _asc3_main():")
i1 = s.index(', 1, "dispatch")', i0) + len(', 1, "dispatch")')
seg = s[i0:i1]
print("--- segment before ---")
print(seg)
# old (search) string first line must be the asc2 original
seg2 = seg.replace("rep('''def _asc3_main():", "rep('''if not globals().get('NO_BUILD'):", 1)
# new (replacement) string: the SECOND '''if not... opener inside seg2 becomes def
first = seg2.index("'''if not globals().get('NO_BUILD'):")
seg2 = seg2[:first] + "'''def _asc3_main():" + seg2[first + len("'''if not globals().get('NO_BUILD'):"):]
print("--- segment after ---")
print(seg2)
assert seg2.count("def _asc3_main():") == 1
s = s[:i0] + seg2 + s[i1:]
p.write_text(s, encoding="utf-8")
print("dispatch rep repaired")
