"""Ascendancy infantry v2 pipeline (reuses hero_uv/hero_bake/hero_export by source substitution).
exec with STAGE in {"uv","pass:<name>","comp","lods"} and ARCH. State lives in bpy.app.driver_namespace[ARCH]."""
import bpy, os, io, contextlib, math
B = r"C:\Users\tnguy\gf-art-build\blender"
K = 3.2106
TEXDIR = os.path.join(B, "out_asc2", "tex")
GLBDIR = os.path.join(B, "out_asc2")
LUADIR = r"C:\Users\tnguy\galactic-force\tools\art\hero"
os.makedirs(TEXDIR, exist_ok=True)
DNS = bpy.app.driver_namespace
RBXN = {"Rifleman": "Rifleman", "Vanguard": "Vanguard", "Marksman": "Marksman", "Heavy": "Heavy", "Commander": "Commander", "Archon": "Archon"}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


OBS, VGR, BRZ, IVY = lin("#24212A"), lin("#51465E"), lin("#967854"), lin("#D6CBB4")
mul = lambda c, f: tuple(min(x * f, 1) for x in c)
PAL = {
    "suit": dict(base=mul(OBS, .7), wc=mul(VGR, 1.2), grime=.20, fine=.18),
    "plate": dict(base=lin("#4A4757"), wc=mul(IVY, .6), grime=.12, fine=.03, panel=0.0),
    "trim": dict(base=mul(BRZ, 1.35), wc=mul(IVY, .9), grime=.12),
    "strap": dict(base=lin("#5E4C80"), wc=mul(VGR, 1.2), grime=.18, fine=.08),
    "skin": dict(base=IVY, wc=mul(IVY, 1.1), grime=.08),
    "dark": dict(base=mul(OBS, .6), wc=mul(VGR, .8), grime=.22),
}


def sub(src, arch, res=2048):
    return (src.replace("HERO8_SRC", "ASC2_" + arch).replace("RES = 1024", "RES = %d" % res)
            .replace(r'OUT = r"C:\Users\tnguy\gf-art-build\blender\out_hero\tex"', 'OUT = r"%s"' % TEXDIR)
            .replace("GF_Hero_Asc_", "GF_Asc_%s_" % arch)
            .replace('bump.inputs["Strength"].default_value = 0.9', 'bump.inputs["Strength"].default_value = 0.35')
            .replace('h = MATH("ADD", h, MATH("MULTIPLY", nM, 0.25))', 'h = MATH("ADD", h, MATH("MULTIPLY", nM, 0.06))'))


def run(stage, arch):
    st = DNS.setdefault("asc2_" + arch, {"__name__": "x"})
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        if stage == "uv":
            g = {"ARCH": arch, "__name__": "x", "ARMS": "down"}
            exec(open(B + r"\asc2_gen.py", encoding="utf-8").read(), g)
            st["JF"], st["PARENT"] = g["JF"], g["PARENT"]
            exec(sub(open(B + r"\hero_uv.py", encoding="utf-8").read(), arch), st)
        elif stage.startswith("pass:"):
            bpy.context.scene.world.light_settings.distance = 0.3
            if "SPEC" not in st:
                exec(sub(open(B + r"\hero_bake.py", encoding="utf-8").read(), arch), st)
                for k, v in PAL.items():
                    st["SPEC"][k].update(v)
                st["setup"]()
            st["run_pass"](stage[5:], 12)
        elif stage == "comp":
            st["composite"](0.35)
        elif stage == "export":
            src = sub(open(B + r"\hero_export.py", encoding="utf-8").read(), arch)
            src = src.replace("S = 4.0 ", "S = %r " % K)
            src = src.replace(r'GLB = os.path.join(OUTD, "Hero_Ascendancy_Rifleman_v11.glb")', 'GLB = os.path.join(r"%s", "Asc2_%s.glb")' % (GLBDIR, arch))
            src = src.replace(r'LUA = r"C:\Users\tnguy\galactic-force\tools\art\hero\rifleman_data.luau"', 'LUA = r"%s\\asc2_%s_data.luau"' % (LUADIR, arch.lower()))
            src = src.replace(r'TEX = r"C:\Users\tnguy\gf-art-build\blender\out_hero\tex"', 'TEX = r"%s"' % TEXDIR)
            src = src.replace(r'OUTD = r"C:\Users\tnguy\gf-art-build\blender\out_hero"', 'OUTD = r"%s"' % GLBDIR)
            exec(src, st)
            st["collapse"]()
            P = dict(st["PARENT"])
            P.update({"TabardF": "LowerTorso", "TabardB": "LowerTorso", "Cape": "UpperTorso"})
            st["export"](st["JF"], P)
    return log.getvalue()


def full(arch):
    out = []
    for s in ("uv", "pass:albedo", "pass:ao", "pass:rough", "pass:height", "pass:mask", "pass:metal", "comp", "export"):
        saved = [(c, c.hide_render, c.hide_viewport) for c in bpy.data.collections]
        for c in bpy.data.collections:
            t = (c.name == "ASC2_" + arch)
            c.hide_render = not t; c.hide_viewport = not t
        try:
            if s == "uv": DNS.pop("asc2_" + arch, None)
            r = run(s, arch)
            out += [l for l in r.splitlines() if l.startswith(("exported", "height", "saved", "uv cov", "Traceback")) or "Error" in l]
        except Exception as e:
            out.append("FAIL %s %s: %r" % (arch, s, e))
            break
        finally:
            for c, r_, v in saved: c.hide_render = r_; c.hide_viewport = v
    return out
