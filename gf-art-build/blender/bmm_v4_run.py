"""Headless driver: python -> blender -b --factory-startup --python bmm_v4_run.py -- [stages] [outdir]
Builds BMM v4 in a clean scene (does not touch the live interactive Blender) and renders review shots."""
import sys, os, traceback, bpy
HERE = r"C:\Users\tnguy\galactic-force\gf-art-build\blender"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else r"C:\Users\tnguy\galactic-force\gf-art-build\hero_wip\_bmm_shots"
SAVE = argv[1] if len(argv) > 1 and argv[1].endswith(".blend") else ""
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
g = {"__name__": "__main__"}
for f in ("bmm_v4_legs.py", "bmm_v4_torso.py", "bmm_v4_arms.py"):
    try:
        exec(compile(open(os.path.join(HERE, f), encoding="utf8").read(), f, "exec"), g)
    except Exception:
        traceback.print_exc()
        break
sys.path.insert(0, HERE)
import bmm_lib2 as K
K.setup_world_and_lights()
shots = {
    "front": ((0, -12.5, 2.9), (0, 0, 2.9), 50),
    "q34": ((8.5, -9.5, 3.8), (0, 0, 2.9), 50),
    "side": ((13, 0, 3.0), (0, 0, 2.9), 50),
    "back": ((-6, 10, 4.5), (0, 0, 2.9), 50),
    "closeup": ((3.5, -5.5, 4.4), (0.6, -0.3, 4.2), 60),
}
for k, (loc, tgt, lens) in shots.items():
    if True:
        K.shot(os.path.join(OUT, "bmm_%s.png" % k), loc, tgt, lens, (900, 900))
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE, copy=True)
print("DONE", K.count())
