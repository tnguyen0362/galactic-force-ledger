"""patch_v03: make_asc3.py must emit the _asc3_main() deferred dispatch (appended helpers
are defined after the asc2 dispatch point), the EOF guard call, and drop hound placeholder lines."""
import pathlib

p = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
s = p.read_text(encoding="utf-8")

# 1) dispatch rep: wrap in def _asc3_main (old/new strings inside the rep call)
old_disp = """rep('''if not globals().get('NO_BUILD'):"""
assert s.count(old_disp) == 1
s = s.replace(old_disp, """rep('''def _asc3_main():""")

# 2) EOF guard call after APPEND
old_tail = 's = s.rstrip() + "\\n" + APPEND + "\\n"'
assert s.count(old_tail) == 1, s.count(old_tail)
new_tail = 's = s.rstrip() + "\\n" + APPEND + "\\n\\nif not globals().get(\'NO_BUILD\'):\\n    _asc3_main()\\n"'
s = s.replace(old_tail, new_tail)

# 3) drop hound placeholder lines inside APPEND literal
junk = '    _box(g, (.095, .745, .86), (.165, .03, .165), 0 if False else "dark", bev=.005)  # placeholder replaced below\n    # rebuild glow properly (mat index 0 in glow bm is stripped in _finish)\n    g = new_bm()\n'
assert s.count(junk) == 1
s = s.replace(junk, "")
junk2 = '        _box(body, (sx * .27, .30, .74), (.05, .20, .20), "trim", (0, 0, 0), .01) if False else None\n'
assert s.count(junk2) == 1
s = s.replace(junk2, "")

p.write_text(s, encoding="utf-8")
print("make_asc3 patched: dispatch wrap + EOF guard + placeholder cleanup")
