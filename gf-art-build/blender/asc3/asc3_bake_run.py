"""asc3_bake_run: headless bake driver. Usage:
blender --background asc3_v03.blend --python asc3_bake_run.py -- <Arch...> [samples]
Bakes each <Arch> sequentially (2048 atlas -> out_asc3/tex), saves out_asc3/asc3_bake_<Arch>.blend per unit.
Source collections untouched (bake works on ASC3B_ copies).
"""
import bpy, sys, os

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
samples = 12
archs = []
for a in argv:
    if a.isdigit():
        samples = int(a)
    else:
        archs.append(a)
if not archs:
    archs = ["Synth"]

ns = {}
exec(open(r"C:\Users\tnguy\gf-art-build\blender\asc3\asc3_bake.py", encoding="utf-8").read(), ns)
for arch in archs:
    p = ns["bake_unit"](arch, samples=samples)
    out_blend = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\asc3_bake_%s.blend" % arch
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    print("BAKEDONE", arch, p, out_blend, os.path.getsize(out_blend), flush=True)
print("ALLBAKEDONE", archs)
