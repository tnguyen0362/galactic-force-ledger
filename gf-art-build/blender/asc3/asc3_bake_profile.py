# Profile/isolation test: python run in live Blender via timer. Usage: set VARIANT then exec.
import bpy, time, os, sys
B = r"C:\Users\tnguy\gf-art-build\blender"
LOG = os.path.join(B, "out_asc3", "bake_profile.log")
def L(s):
    open(LOG, "a").write(s + "\n")
VARIANT = globals().get("VARIANT", "iso")
SAMPLES = globals().get("SAMPLES", 12)
ns = {"__name__": "asc3bake_mod"}
exec(open(os.path.join(B, "asc3", "asc3_bake.py"), encoding="utf-8").read(), ns)
ns["TEXDIR"] = os.path.join(B, "out_asc3", "tex_test"); os.makedirs(ns["TEXDIR"], exist_ok=True)
_orig=ns["make_copy_collection"]
def _mk(arch):
    c=_orig(arch)
    for o in c.objects: o.hide_render=False
    return c
ns["make_copy_collection"]=_mk
def run():
    t0 = time.time()
    try:
        arch = "Synth"
        hid = []
        if VARIANT == "iso":
            for o in bpy.data.objects:
                if o.type == "MESH" and not o.hide_render:
                    c = [x.name for x in o.users_collection]
                    if not any(n == "ASC3B_" + arch for n in c):
                        hid.append(o); o.hide_render = True
        L("variant %s samples %d hidden %d" % (VARIANT, SAMPLES, len(hid)))
        ns["bake_unit"](arch, samples=SAMPLES)
        for o in hid: o.hide_render = False
        L("%s %s done %.0fs" % (arch, VARIANT, time.time() - t0))
    except Exception as e:
        import traceback; L("ERR " + traceback.format_exc())
    L("PROFDONE")
    return None
bpy.app.timers.register(run, first_interval=0.5)
