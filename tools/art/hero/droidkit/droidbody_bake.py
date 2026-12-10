# Bake weathered PBR textures (color / normal / roughness / metalness) for the droid body meshes.
# exec droidkit_gen.py, droidbody_gen.py, then this.  ns["bake_arch"]("Rifleman", res=2048)
import bpy, bmesh, os, math, time

_box0 = box
def box(bone, mat, c, s, rot=(0,0,0), bevel=0.06, seg=2, taper=None):   # smoother bevels everywhere
    return _box0(bone, mat, c, s, rot=rot, bevel=bevel, seg=max(seg, 2), taper=taper)

def _mix(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'
    if isinstance(fac, (int, float)): n.inputs[0].default_value = fac
    else: nt.links.new(fac, n.inputs[0])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[2]

def _ramp(nt, src, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    cr = r.color_ramp
    while len(cr.elements) > len(stops): cr.elements.remove(cr.elements[-1])
    while len(cr.elements) < len(stops): cr.elements.new(0.5)
    for e, (p, col) in zip(cr.elements, stops):
        e.position = p; e.color = col
    nt.links.new(src, r.inputs[0])
    return r.outputs[0]

DEVICE = 'GPU'   # set to 'CPU' to force CPU
def _pick_device():
    if DEVICE != 'GPU': return 'CPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'HIP'
        prefs.refresh_devices() if hasattr(prefs, 'refresh_devices') else prefs.get_devices()
        for d in prefs.devices: d.use = (d.type == 'HIP')
        return 'GPU'
    except Exception as e:
        print("GPU unavailable, CPU fallback:", e); return 'CPU'

def _weathered_mat(key, img, base, rough0, metal0, seed):
    name = "BK_" + key
    if name in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials[name])
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    # edge wear: bevel normal vs true normal
    bev = nt.nodes.new("ShaderNodeBevel"); bev.inputs["Radius"].default_value = 0.09; bev.samples = 16
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'
    nt.links.new(bev.outputs[0], dot.inputs[0]); nt.links.new(geo.outputs["Normal"], dot.inputs[1])
    edge = _ramp(nt, dot.outputs["Value"], [(0.0, (1,1,1,1)), (0.93, (1,1,1,1)), (0.985, (0,0,0,1)), (1.0, (0,0,0,1))])
    # noise masks
    def noise(scale, detail=6, rough=0.55, off=0.0):
        n = nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = '4D'
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        n.inputs["W"].default_value = seed + off
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        return n.outputs["Fac"]
    chip = _ramp(nt, noise(2.6, 8, 0.6, 1), [(0.0, (0,0,0,1)), (0.66, (0,0,0,1)), (0.70, (1,1,1,1)), (1.0, (1,1,1,1))])
    wear_mask = _mix(nt, edge, (0,0,0,1), (1,1,1,1))                       # edge -> 1
    wear = wear_mask                                                       # wear only on convex edges
    wear = _ramp(nt, wear, [(0.0, (0,0,0,1)), (0.5, (0,0,0,1)), (0.9, (1,1,1,1))])
    grime = _ramp(nt, noise(3.2, 7, 0.7, 7), [(0.0, (0.72,0.72,0.72,1)), (0.5, (0.92,0.92,0.92,1)), (1.0, (1,1,1,1))])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.7; ao.samples = 32
    # scratches: stretched noise
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (30, 2.0, 30)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sn = nt.nodes.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 6; sn.inputs["Detail"].default_value = 3
    nt.links.new(mp.outputs[0], sn.inputs["Vector"])
    scr = _ramp(nt, sn.outputs["Fac"], [(0.0, (0,0,0,1)), (0.62, (0,0,0,1)), (0.66, (1,1,1,1)), (1.0, (1,1,1,1))])
    # panel lines
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.1
    br.inputs["Mortar Size"].default_value = 0.018; br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Color1"].default_value = (1,1,1,1); br.inputs["Color2"].default_value = (0.97,0.97,0.97,1)
    br.inputs["Brick Width"].default_value = 1.7; br.inputs["Row Height"].default_value = 0.9
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    panel = br.outputs["Fac"]   # 1 on mortar
    # colour
    paint = _mix(nt, (0,0,0,1) if False else grime, base, base)
    paint = _mix(nt, ao.outputs["Color"], (base[0]*0.25, base[1]*0.25, base[2]*0.25, 1), paint)
    metalc = (0.62, 0.63, 0.66, 1)
    col = _mix(nt, wear, paint, metalc)
    nt.links.new(col, bsdf.inputs["Base Color"])
    # roughness / metallic
    rr = _mix(nt, wear, (0.5, 0.5, 0.5, 1), (0.3, 0.3, 0.3, 1))
    
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(rr, sep.inputs[0])
    nt.links.new(sep.outputs[0], bsdf.inputs["Roughness"])
    mm = _mix(nt, wear, (0.0, 0.0, 0.0, 1), (0.95, 0.95, 0.95, 1))
    sep2 = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(mm, sep2.inputs[0])
    nt.links.new(sep2.outputs[0], bsdf.inputs["Metallic"])
    # normal: panel grooves + chips + scratches
    h = _mix(nt, chip, (0.5, 0.5, 0.5, 1), (0.56, 0.56, 0.56, 1))
    sepH = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(h, sepH.inputs[0])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.0; bump.inputs["Distance"].default_value = 0.03
    nt.links.new(sepH.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    # target image node (active)
    it = nt.nodes.new("ShaderNodeTexImage"); it.image = img
    nt.nodes.active = it
    return m

def _new_img(name, res, color, nc=False):
    if name in bpy.data.images: bpy.data.images.remove(bpy.data.images[name])
    im = bpy.data.images.new(name, res, res, alpha=False, float_buffer=False)
    im.generated_color = color
    if nc: im.colorspace_settings.name = "Non-Color"
    return im

def bake_arch(arch, res=2048, samples=8):
    t0 = time.time()
    scn, man, tris = run_body(arch)           # builds scene objects (GUN/DARK/AMB)
    objs = [o for o in scn.objects if o.type == "MESH" and not o.name.endswith("__AMB")]
    objs.sort(key=lambda o: o.name)
    # ---- joined copy for packing/baking
    verts, polys, mats, counts = [], [], [], []
    for o in objs:
        me = o.data; off = len(verts)
        verts += [tuple(v.co) for v in me.vertices]
        mi = 0 if o.name.endswith("__GUN") else 1
        for p in me.polygons:
            polys.append(tuple(off + i for i in p.vertices)); mats.append(mi)
        counts.append(len(me.loops))
    jm = bpy.data.meshes.new("DK_join"); jm.from_pydata(verts, [], polys); jm.update()
    for i, p in enumerate(jm.polygons): p.material_index = mats[i]; p.use_smooth = False
    jo = bpy.data.objects.new("DK_join", jm); scn.collection.objects.link(jo)
    imgs = {k: _new_img(f"DKT_{arch}_{k}", res, c, nc) for k, c, nc in
            (("color", (0.2,0.2,0.22,1), False), ("normal", (0.5,0.5,1,1), True), ("rough", (0.5,0.5,0.5,1), True), ("metal", (0.5,0.5,0.5,1), True))}
    def setup_mats(imgkey):
        jm.materials.clear()
        jm.materials.append(_weathered_mat("GUN", imgs[imgkey], (0.30, 0.31, 0.34, 1), 0.50, 0.0, 3.0))
        jm.materials.append(_weathered_mat("DARK", imgs[imgkey], (0.035, 0.037, 0.045, 1), 0.58, 0.40, 11.0))
    setup_mats("color")
    # ---- UV unwrap + pack
    for o in list(scn.objects): o.select_set(False)
    jo.select_set(True); bpy.context.view_layer.objects.active = jo
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(78), island_margin=0.0012, area_weight=0.6, correct_aspect=True)
    try: bpy.ops.uv.average_islands_scale()
    except Exception: pass
    bpy.ops.uv.pack_islands(margin=0.002)
    bpy.ops.object.mode_set(mode='OBJECT')
    # ---- bake passes
    scn.render.engine = 'CYCLES'; scn.cycles.samples = samples; scn.cycles.device = _pick_device()
    try: scn.cycles.use_denoising = False
    except Exception: pass
    def do_bake(imgkey, btype, **kw):
        setup_mats(imgkey)
        jo.select_set(True); bpy.context.view_layer.objects.active = jo
        bpy.ops.object.bake(type=btype, margin=6, use_clear=True, **kw)
    do_bake("color", 'DIFFUSE', pass_filter={'COLOR'})
    do_bake("normal", 'NORMAL')
    do_bake("rough", 'ROUGHNESS')
    # metalness: bake the metallic socket through EMIT with a temp rewiring
    for m in jm.materials:
        nt = m.node_tree
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        em = nt.nodes.new("ShaderNodeEmission")
        src = bs.inputs["Metallic"].links[0].from_socket
        nt.links.new(src, em.inputs["Color"])
        outn = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        nt.links.new(em.outputs[0], outn.inputs[0])
    do_bake("metal", 'EMIT')
    # ---- write images
    outdir = os.path.join(OUT, "export", f"tex_{arch}"); os.makedirs(outdir, exist_ok=True)
    for k, im in imgs.items():
        im.filepath_raw = os.path.join(outdir, f"{arch}_{k}.png"); im.file_format = 'PNG'; im.save()
    # ---- copy UVs back to the individual meshes
    uvl = jm.uv_layers.active.data
    buf = [0.0] * (len(jm.loops) * 2); uvl.foreach_get("uv", buf)
    pos = 0
    for o, n in zip(objs, counts):
        me = o.data
        for L in list(me.uv_layers): me.uv_layers.remove(L)
        L = me.uv_layers.new(name="UVMap")
        L.data.foreach_set("uv", buf[pos*2:(pos+n)*2]); pos += n
    # ---- export materials: simple principled w/ colour texture so GLB carries UVs
    for k, key in (("GUN", "GUN"), ("DARK", "DARK")):
        mname = f"DKX_{arch}_{key}"
        if mname in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials[mname])
        m = bpy.data.materials.new(mname); m.use_nodes = True
        nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        it = nt.nodes.new("ShaderNodeTexImage"); it.image = imgs["color"]; nt.links.new(it.outputs[0], bs.inputs["Base Color"])
        for o in objs:
            if o.name.endswith("__" + key):
                o.data.materials.clear(); o.data.materials.append(m)
    bpy.data.objects.remove(jo, do_unlink=True)
    scn.render.engine = 'BLENDER_EEVEE'
    return round(time.time() - t0, 1), outdir
