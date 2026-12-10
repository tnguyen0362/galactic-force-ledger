"""asc3_bake: texture bake proof pipeline for asc3 (adapted from asc2_pipe/hero_uv/hero_bake).
Copies a unit collection -> ASC3B_<arch> with its own ASC3B_* materials (source untouched),
shared-atlas UV (smart-project + pack), Cycles bake passes (albedo/ao/rough/height/mask/metal),
composite -> GF_Asc3_<arch>_BC/N/RM.png (2048) in out_asc3/tex, runtime-textured GLB proof export.
Run inside Blender. bake_unit("Synth") etc. Sequential per unit; state in driver_namespace.
"""
import bpy, os, math, contextlib, io

B = r"C:\Users\tnguy\gf-art-build\blender"
OUT = os.path.join(B, "out_asc3")
TEXDIR = os.path.join(OUT, "tex")
os.makedirs(TEXDIR, exist_ok=True)
RES = 2048

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

mul = lambda c, f: tuple(min(x * f, 1) for x in c)
PAL = {
    "suit":  dict(base=lin("#17181A"), rough=.85, metal=0.0, wc=mul(lin("#4A4A4E"), 1.2), wr=.75, wm=0.0, grime=.20, fine=.18),
    "plate": dict(base=lin("#BDAE9F"), rough=.48, metal=.05, wc=mul(lin("#D2C6B8"), 1.1), wr=.38, wm=.10, grime=.12, fine=.06, panel=.25),
    "trim":  dict(base=lin("#8B2E2E"), rough=.55, metal=.15, wc=mul(lin("#B24C42"), 1.1), wr=.40, wm=.30, grime=.15, fine=.08),
    "strap": dict(base=lin("#4A4A4E"), rough=.42, metal=.75, wc=mul(lin("#8A8A90"), 1.1), wr=.32, wm=.90, grime=.18, fine=.10),
    "skin":  dict(base=lin("#9A968E"), rough=.52, metal=.15, wc=mul(lin("#C9C5BC"), 1.1), wr=.45, wm=.20, grime=.10, fine=.08),
    "dark":  dict(base=lin("#232426"), rough=.50, metal=.60, wc=mul(lin("#55565A"), 1.1), wr=.40, wm=.70, grime=.22, fine=.12),
}

GPU = True   # set False to force CPU

def _gpu_device():
    """HIP (AMD RX 7700) if available, else CPU. Measured 3.7x faster on a plain Cycles render."""
    if not GPU: return "CPU"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "HIP"; pr.get_devices()
        ok = False
        for d in pr.devices:
            d.use = (d.type == "HIP"); ok = ok or d.use
        return "GPU" if ok else "CPU"
    except Exception as e:
        print("GPU unavailable, CPU:", e); return "CPU"

def sub_bake(src, arch):
    return (src.replace("HERO8_SRC", "ASC3B_" + arch)
               .replace("H8_", "ASC3B_")
               .replace("RES = 1024", "RES = %d" % RES)
               .replace('OUT = r"C:\\Users\\tnguy\\gf-art-build\\blender\\out_hero\\tex"', 'OUT = r"%s"' % TEXDIR.replace("\\", "\\\\"))
               .replace("GF_Hero_Asc_", "GF_Asc3_%s_" % arch)
               .replace('bump.inputs["Strength"].default_value = 0.9', 'bump.inputs["Strength"].default_value = 0.35')
               .replace('not o.name.startswith("Glow_")', '"Glow_" not in o.name')
               .replace("bc_lin = alb * (0.42 + 0.58 * ao)", "bc_lin = alb * 1.18 * (0.78 + 0.22 * ao)")
               .replace('sc.cycles.device = "CPU"', 'sc.cycles.device = _gpu_device()'))

def make_copy_collection(arch):
    src = bpy.data.collections["ASC3_" + arch]
    name = "ASC3B_" + arch
    if name in bpy.data.collections:
        c = bpy.data.collections[name]
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for m in list(bpy.data.materials):
        if m.name.startswith("ASC3B_"):
            bpy.data.materials.remove(m)
    dst = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(dst)
    # per-slot material copies so bake rebuild never touches shared ASC3_* mats
    matmap = {}
    for mn in ("suit", "plate", "trim", "strap", "skin", "dark"):
        m = bpy.data.materials.get("ASC3_" + mn)
        if m:
            cm = m.copy(); cm.name = "ASC3B_" + mn; matmap[mn] = cm
    for o in src.objects:
        if o.type != 'MESH':
            continue
        dup = o.copy()
        # capture the POSED mesh (A-pose) via armature modifier evaluation
        _dg = bpy.context.evaluated_depsgraph_get()
        _ev = o.evaluated_get(_dg)
        _ms = bpy.data.meshes.new_from_object(_ev, preserve_all_data_layers=True, depsgraph=_dg)
        _ms.name = o.data.name + "_BK"
        dup.data = _ms
        dup.name = o.name + "_BK"
        for m in list(dup.modifiers):
            dup.modifiers.remove(m)
        dup.parent = None; dup.matrix_world = o.matrix_world.copy()
        for m in list(dup.modifiers):
            if m.type == 'ARMATURE':
                dup.modifiers.remove(m)
        dup.vertex_groups.clear()
        # remap slot materials to bake copies (glow keeps shared ASC3_glow)
        for i, s in enumerate(dup.material_slots):
            if not s.material:
                continue
            for mn, cm in matmap.items():
                if s.material.name == "ASC3_" + mn:
                    dup.data.materials[i] = cm
        dup.location = o.location
        dst.objects.link(dup)
    return dst

def uv_stage(arch):
    coll = bpy.data.collections["ASC3B_" + arch]
    objs = [o for o in coll.objects if o.type == 'MESH']
    tex_objs = [o for o in objs if "Glow_" not in o.name]
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        for m in list(o.modifiers):
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.modifier_apply(modifier=m.name)
            o.select_set(False)
    # per-object unwrap (5.3 multi-object UV ops are per-object only), then shelf-pack bounds into atlas
    bounds = []
    for o in tex_objs:
        o.hide_viewport = False; o.hide_set(False)
        if o.data.uv_layers:
            for uvl in list(o.data.uv_layers):
                o.data.uv_layers.remove(uvl)
        o.data.uv_layers.new(name="UVMap")
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        arr = [0.0] * (len(o.data.loops) * 2)
        o.data.uv_layers[0].data.foreach_get("uv", arr)
        minu, maxu = min(arr[0::2]), max(arr[0::2]); minv, maxv = min(arr[1::2]), max(arr[1::2])
        bounds.append((o, arr, minu, maxu, minv, maxv, maxu - minu, maxv - minv))
    # skyline bottom-left pack of per-object UV bounds (rotation allowed), area-fit scale
    order = sorted(bounds, key=lambda b: -(b[6] * b[7]))
    def pack(k):
        placed = []  # (x, y, w, h, name, rot)
        for (o, arr, minu, maxu, minv, maxv, w, h) in order:
            best = None
            for rot in (False, True):
                w2, h2 = ((h if rot else w) * k, (w if rot else h) * k)
                xs = {0.002} | {p[0] + p[2] + 0.004 for p in placed}
                ys = {0.002} | {p[1] + p[3] + 0.004 for p in placed}
                for yy in sorted(ys):
                    for xx in sorted(xs):
                        if xx + w2 > 0.998:
                            continue
                        if any(xx < p[0] + p[2] + 0.002 and xx + w2 + 0.002 > p[0] and yy < p[1] + p[3] + 0.002 and yy + h2 + 0.002 > p[1] for p in placed):
                            continue
                        cand = (yy, xx, rot)
                        if best is None or cand < best[0]:
                            best = (cand, xx, yy, rot)
                        break  # lowest y for this rot found (xs sorted)
            (yy, xx, rot), px, py, _r = best[0], best[1], best[2], best[3]
            w2, h2 = ((h if rot else w) * k, (w if rot else h) * k)
            placed.append((px, py, w2, h2, o.name, rot))
        return placed
    total_area = sum(b[6] * b[7] for b in bounds)
    k = math.sqrt(0.90 / max(total_area, 1e-6))
    placed = pack(k)
    ph = max((p[1] + p[3] for p in placed), default=0.0)
    if ph > 0.99:
        k *= 0.99 / ph
        placed = pack(k)
        ph = max((p[1] + p[3] for p in placed), default=0.0)
    posmap = {p[4]: (p[0], p[1], p[5]) for p in placed}
    for (o, arr, minu, maxu, minv, maxv, w, h) in bounds:
        ox, oy, rot = posmap[o.name]
        for i in range(0, len(arr), 2):
            u, v = arr[i], arr[i + 1]
            if rot:
                arr[i] = (v - minv) * k + ox + 0.002
                arr[i + 1] = (maxu - u) * k + oy + 0.002
            else:
                arr[i] = (u - minu) * k + ox + 0.002
                arr[i + 1] = (v - minv) * k + oy + 0.002
        o.data.uv_layers[0].data.foreach_set("uv", arr)
    print(f"UV skyline-pack {arch}: k={k:.3f} packed_h={ph:.3f} areasum={total_area:.2f}")
    tot_uv = 0.0; dens = []
    for o in tex_objs:
        uv = o.data.uv_layers[0].data
        for p in o.data.polygons:
            uvs = [uv[li].uv for li in p.loop_indices]
            a2 = 0.0
            for i in range(len(uvs)):
                x1, y1 = uvs[i]; x2, y2 = uvs[(i + 1) % len(uvs)]
                a2 += x1 * y2 - x2 * y1
            a2 = abs(a2) / 2; tot_uv += a2
            if p.area > 1e-7 and a2 > 0:
                dens.append(math.sqrt(a2 / p.area))
    dens.sort(); med = dens[len(dens) // 2] if dens else 0
    print(f"UV {arch}: coverage={tot_uv:.3f} texel@{RES} median={med*RES:.0f}px/m texobjs={len(tex_objs)}")
    return tot_uv

def bake_unit(arch, samples=12):
    """Isolated bake: everything except this unit's ASC3B copy is render-hidden during the bake (restored after).
    Measured on Synth/GPU: 318 s -> 161 s, and AO no longer occluded by overlapping sources/other bake copies."""
    make_copy_collection(arch)
    _hid = []
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.hide_render and arch_of_bake(o) != arch:
            o.hide_render = True; _hid.append(o)
    try:
        return _bake_unit(arch, samples)
    finally:
        for o in _hid:
            o.hide_render = False

def arch_of_bake(o):
    for c in o.users_collection:
        if c.name.startswith("ASC3B_"):
            return c.name[6:]
    return None

NORMAL_SOFT = 0.4  # normal xy scale toward flat after bake
JOIN = True      # bake one joined throwaway mesh per pass (see _bake_unit)
AO_SAMPLES = 64   # only AO is ray-sampled; the other passes are deterministic so extra samples are wasted on them
TIMES = []
OPTS = {}   # optional experiments: persistent (bool), adaptive (bool)
def _bake_unit(arch, samples=12):
    import time as _t
    TIMES.clear(); _t0 = _t.time()
    cov = uv_stage(arch); TIMES.append(("uv_stage", round(_t.time() - _t0, 1)))
    st = {"__name__": "asc3bake", "_gpu_device": _gpu_device}
    src = open(os.path.join(B, "hero_bake.py"), encoding="utf-8").read()
    src = sub_bake(src, arch)
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        exec(src, st)
        for k, v in PAL.items():
            st["SPEC"][k].update(v)
        _t1 = _t.time(); st["setup"](); TIMES.append(("setup", round(_t.time() - _t1, 1)))
        _cy = bpy.context.scene.cycles
        if "persistent" in OPTS: bpy.context.scene.render.use_persistent_data = OPTS["persistent"]
        if "adaptive" in OPTS: _cy.use_adaptive_sampling = OPTS["adaptive"]
        _full = list(st["tex_objs"]); _J = None
        if JOIN:
            # Blender's bake loops per object (scene sync + readback each, ~1.4 s/object/pass); one joined mesh = one cycle per pass.
            # Measured Synth albedo pass: 18 meshes 25.2 s -> joined 4.3 s. Joined copy is throwaway; the real meshes are untouched.
            _dg = bpy.context.evaluated_depsgraph_get(); _parts = []
            for o in _full:
                d = bpy.data.objects.new("J_" + o.name, bpy.data.meshes.new_from_object(o.evaluated_get(_dg)))
                d.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(d); _parts.append(d)
            bpy.ops.object.select_all(action="DESELECT")
            for d in _parts: d.select_set(True)
            bpy.context.view_layer.objects.active = _parts[0]; bpy.ops.object.join()
            _J = bpy.context.view_layer.objects.active
            for o in _full: o.hide_render = True
            st["tex_objs"][:] = [_J]
        try:
            for p in ("albedo", "ao", "rough", "height", "mask", "metal"):
                _t1 = _t.time(); st["run_pass"](p, AO_SAMPLES if p == "ao" else samples); TIMES.append((p, round(_t.time() - _t1, 1)))
        finally:
            if _J is not None:
                me = _J.data; bpy.data.objects.remove(_J, do_unlink=True); bpy.data.meshes.remove(me)
                for o in _full: o.hide_render = False
                st["tex_objs"][:] = _full
        _t1 = _t.time(); st["composite"](0.35); TIMES.append(("composite+save", round(_t.time() - _t1, 1)))
        for _pn in ("albedo", "ao", "rough"):
            _im = st["IM"].get(_pn)
            if _im:
                _im.filepath_raw = os.path.join(TEXDIR, "GF_Asc3_%s_DBG_%s.png" % (arch, _pn))
                _im.file_format = "PNG"; _im.save()
    keep = [l for l in log.getvalue().splitlines() if l.startswith(("albedo", "ao", "rough", "height", "mask", "metal", "materials rebuilt", "saved textures"))]
    print("\n".join(keep))
    post_process(arch)
    # runtime textured material on bake copies + proof GLB
    apply_runtime_materials(arch)
    path = os.path.join(TEXDIR, "ASC3_%s_textured.glb" % arch)
    coll = bpy.data.collections["ASC3B_" + arch]
    bpy.ops.object.select_all(action='DESELECT')
    for o in coll.objects:
        if o.type == 'MESH':
            o.select_set(True)
    bpy.context.view_layer.objects.active = coll.objects[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_animations=False)
    print("TEXTURED GLB", path, os.path.getsize(path), "uvcov", round(cov, 3))
    return path


def _seg_d(px, py, ax, ay, bx, by):
    import numpy as np
    dx, dy = bx - ax, by - ay
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))

def glyph_mask(s, t):
    """Ascendancy 'A' mark in glyph space s,t in [-1,1] (apex up): two legs + crossbar + apex dot. True where painted."""
    w = 0.16
    d = np_min(_seg_d(s, t, 0, 0.95, -0.80, -0.95), _seg_d(s, t, 0, 0.95, 0.80, -0.95), _seg_d(s, t, -0.42, -0.35, 0.42, -0.35))
    return d < w

def np_min(*a):
    import numpy as np
    r = a[0]
    for x in a[1:]: r = np.minimum(r, x)
    return r

def post_process(arch, mark=True):
    """Texture fixes after composite: (1) clamp metal<=0.55 & rough>=0.40 (blotchy chrome look from procedural metal noise);
    (2) paint the Ascendancy 'A' insignia on the chest front plate by rasterising UV triangles and testing the glyph in 3D (x,z)."""
    import numpy as np
    rmp = os.path.join(TEXDIR, "GF_Asc3_%s_RM.png" % arch)
    bcp = os.path.join(TEXDIR, "GF_Asc3_%s_BC.png" % arch)
    def load(pth):
        im = bpy.data.images.load(pth, check_existing=False); im.colorspace_settings.name = "Non-Color"
        W, H = im.size; return im, np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    def save(im, a):
        im.pixels.foreach_set(a.reshape(-1)); im.file_format = "PNG"; im.filepath_raw = im.filepath; im.save(); bpy.data.images.remove(im)
    im, a = load(rmp)
    a[..., 2] = np.minimum(a[..., 2], 0.55); a[..., 1] = np.maximum(a[..., 1], 0.40)
    save(im, a)
    # soften the baked normal map: full-strength bake of the plate detail reads as dark grid seams/glints on flat plates (Roblox can't scale normal strength)
    im, a = load(os.path.join(TEXDIR, "GF_Asc3_%s_N.png" % arch))
    a[..., 0:2] = 0.5 + (a[..., 0:2] - 0.5) * NORMAL_SOFT
    save(im, a)
    if not mark: return
    o = bpy.data.objects.get("%s|UpperTorso_BK" % arch)
    if not o: return
    me = o.data; uv = me.uv_layers[0].data
    plate = [i for i, m in enumerate(me.materials) if m and m.name.endswith("_plate")]
    # the chest centre has a vertical fin, so put the mark on one pectoral plate (the +x half), not on the centreline
    front = [p for p in me.polygons if p.normal.y > 0.6 and p.material_index in plate and p.center.x > 0.04]
    if not front: return
    zs = [me.vertices[v].co.z for p in front for v in p.vertices]; xs = [me.vertices[v].co.x for p in front for v in p.vertices]
    z0, z1, x0, x1 = min(zs), max(zs), min(xs), max(xs)
    cx = (x0 + x1) / 2; cz = z0 + 0.62 * (z1 - z0); half = min(0.075, 0.18 * (x1 - x0))   # glyph half-height (m)
    im, b = load(bcp); H, W = b.shape[:2]; red = np.array([0.55, 0.16, 0.15], dtype=np.float32)
    painted = 0
    for p in front:
        loops = list(p.loop_indices); vs = [me.vertices[me.loops[l].vertex_index].co for l in loops]; uvs = [np.array(uv[l].uv) for l in loops]
        for k in range(1, len(loops) - 1):
            tri = (0, k, k + 1)
            P = np.array([[vs[i].x, vs[i].z] for i in tri]); U = np.array([uvs[i] for i in tri]) * [W, H]
            minx, maxx = int(max(0, U[:, 0].min() - 1)), int(min(W - 1, U[:, 0].max() + 1)); miny, maxy = int(max(0, U[:, 1].min() - 1)), int(min(H - 1, U[:, 1].max() + 1))
            if maxx < minx or maxy < miny: continue
            gx, gy = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
            d = (U[1] - U[0], U[2] - U[0]); den = d[0][0] * d[1][1] - d[1][0] * d[0][1]
            if abs(den) < 1e-9: continue
            l1 = ((gx - U[0][0]) * d[1][1] - (gy - U[0][1]) * d[1][0]) / den; l2 = ((gy - U[0][1]) * d[0][0] - (gx - U[0][0]) * d[0][1]) / den
            ins = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
            if not ins.any(): continue
            X = P[0][0] + l1 * (P[1][0] - P[0][0]) + l2 * (P[2][0] - P[0][0]); Z = P[0][1] + l1 * (P[1][1] - P[0][1]) + l2 * (P[2][1] - P[0][1])
            g = glyph_mask((X - cx) / half * 1.0, (Z - cz) / half) & ins
            if g.any():
                ys, xs_ = np.nonzero(g); b[miny + ys, minx + xs_, :3] = red   # Blender image rows run bottom-up, same as UV v
                painted += int(g.sum())
    save(im, b)
    print("insignia texels", painted)

def apply_runtime_materials(arch):
    """One shared runtime Principled material (all slots) using BC/RM/N atlas; glow slots keep emissive."""
    bc = bpy.data.images.load(os.path.join(TEXDIR, "GF_Asc3_%s_BC.png" % arch))
    rm = bpy.data.images.load(os.path.join(TEXDIR, "GF_Asc3_%s_RM.png" % arch))
    n = bpy.data.images.load(os.path.join(TEXDIR, "GF_Asc3_%s_N.png" % arch))
    rm.colorspace_settings.name = "Non-Color"; n.colorspace_settings.name = "Non-Color"  # data maps: sRGB here skewed proof renders (fake seams/glints)
    m = bpy.data.materials.new("ASC3_RT_" + arch); m.use_nodes = True
    nt = m.node_tree; bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    def tex(img, x):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.location = (x, 0); return t
    tbc, trm, tn = tex(bc, -600), tex(rm, -600), tex(n, -600)
    nt.links.new(tbc.outputs["Color"], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.location = (-300, -200)
    nt.links.new(trm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
    nrm = nt.nodes.new("ShaderNodeNormalMap"); nrm.location = (-300, 200)
    nt.links.new(tn.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])
    coll = bpy.data.collections["ASC3B_" + arch]
    for o in coll.objects:
        if o.type != 'MESH' or "Glow_" in o.name:
            continue
        o.data.materials.clear()
        o.data.materials.append(m)
    return m

if __name__ == "__main__":
    pass
