"""patch_v05: correctly swap dispatch rep openers in make_asc3.py.
Target segment:
  rep('''if not globals().get('NO_BUILD'):
      OBJS = build()''',
  '''def _asc3_main():
      if UNIT... (new body)''', 1, "dispatch")
"""
import pathlib

p = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
s = p.read_text(encoding="utf-8")
i0 = s.index("rep('''def _asc3_main():")
i1 = s.index(', 1, "dispatch")', i0) + len(', 1, "dispatch")')
seg = s[i0:i1]
# 1) restore OLD (search) string opener
seg = seg.replace("rep('''def _asc3_main():", "rep('''if not globals().get('NO_BUILD'):", 1)
# 2) change NEW (replacement) string opener: first '''if not... AFTER the OBJS=build() closers
anchor = seg.index("OBJS = build()")
j = seg.index("'''if not globals().get('NO_BUILD'):", anchor)
seg = seg[:j] + "'''def _asc3_main():" + seg[j + len("'''if not globals().get('NO_BUILD'):"):]
print(seg)
assert seg.count("def _asc3_main():") == 1
assert seg.startswith("rep('''if not globals().get('NO_BUILD'):")
s = s[:i0] + seg + s[i1:]
p.write_text(s, encoding="utf-8")
print("repaired ok")
