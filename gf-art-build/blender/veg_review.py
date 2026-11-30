"""Review renders for a vegetation biome suite (Eevee, dim key + rim). Used by gen_<biome>.py when GF_REVIEW=1.
Outputs into <out>/review: individual_<sid>.png, lineup.png, scale_r15.png, lod_strip.png, wire.png, dense.png
"""
import bpy, math, os, random
from mathutils import Vector

R15_H = 5.5       # studs, approx. R15 character height


def _engine(scene):
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
        try:
            scene.render.engine = e
            return e
        except TypeError:
            continue


def _setup(scene, w, h):
    eng = _engine(scene)
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    wd = bpy.data.worlds.get("RW") or bpy.data.worlds.new("RW")
    wd.use_nodes = True
    bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.20, 0.24, 0.30, 1)
    bg.inputs[1].default_value = 0.9
    scene.world = wd
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    return eng


def _lights(scene, c=(0, 0, 0), s=1.0):
    for o in [o for o in bpy.data.objects if o.name.startswith("RV_")]:
        bpy.data.objects.remove(o, do_unlink=True)

    def mk(name, kind, energy, rot, color):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = color
        o = bpy.data.objects.new(name, d)
        scene.collection.objects.link(o)
        o.rotation_euler = [math.radians(a) for a in rot]
        return o
    mk("RV_key", "SUN", 3.2, (52, 10, -35), (1.0, 0.93, 0.80))
    mk("RV_rim", "SUN", 1.4, (68, 0, 150), (0.65, 0.78, 1.0))


def _ground(w, h, color=(0.13, 0.15, 0.09, 1)):
    for o in [o for o in bpy.data.objects if o.name.startswith("RV_ground")]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.02))
    g = bpy.context.object
    g.name = "RV_ground"
    g.scale = (w, h, 1)
    m = bpy.data.materials.get("RV_gm") or bpy.data.materials.new("RV_gm")
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = color
    bs.inputs["Roughness"].default_value = 1.0
    g.data.materials.clear()
    g.data.materials.append(m)
    return g


def _cam(scene, loc, target, lens=50, ortho=None):
    for o in [o for o in bpy.data.objects if o.name == "RV_cam"]:
        bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("RV_cam")
    cd.lens = lens
    cd.clip_end = 5000
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    o = bpy.data.objects.new("RV_cam", cd)
    scene.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.camera = o
    return o


def _figure(x, y=0.0):
    """R15-ish placeholder: 5.5 stud capsule-ish figure (box torso + head) in neutral red."""
    parts = []
    m = bpy.data.materials.get("RV_fig") or bpy.data.materials.new("RV_fig")
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (0.9, 0.25, 0.2, 1)
    for (sz, z) in [((1.9, 1.0, 2.0), 3.0), ((0.9, 0.9, 1.9), 1.0), ((1.0, 1.0, 1.0), 4.55)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
        o = bpy.context.object
        o.name = "RV_fig"
        o.scale = sz
        o.data.materials.append(m)
        parts.append(o)
    return parts


def _clear_rv():
    for o in [o for o in bpy.data.objects if o.name.startswith("RV_")]:
        bpy.data.objects.remove(o, do_unlink=True)


def _place(objs, positions):
    """link-duplicate and move; returns copies"""
    out = []
    for ob, (x, y), rz in positions:
        c = ob.copy()
        c.data = ob.data
        c.name = "RV_inst"
        bpy.context.scene.collection.objects.link(c)
        c.location = (x, y, 0)
        c.rotation_euler = (0, 0, rz)
        out.append(c)
    return out


def _hide_all(objs):
    for o in objs:
        o.hide_render = True
        o.hide_viewport = True


def render(scene, path):
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def run(biome, objs, out_dir, roles_order, weights=None):
    """objs: {sid: {lod: object}}"""
    scene = bpy.context.scene
    rdir = os.path.join(out_dir, "review")
    os.makedirs(rdir, exist_ok=True)
    allobjs = [o for d in objs.values() for o in d.values()]
    _hide_all(allobjs)
    eng = _setup(scene, 1400, 700)
    _lights(scene)
    sids = [s for s in roles_order if s in objs]
    lod0 = {s: objs[s][0] for s in sids}

    def show(objlist):
        for o in objlist:
            o.hide_render = False
            o.hide_viewport = False

    # ---------- individual
    for s in sids:
        o = lod0[s]
        _clear_rv()
        _lights(scene)
        d = o.dimensions
        sz = max(d.x, d.y, d.z)
        _ground(sz * 4, sz * 4)
        _setup(scene, 640, 640)
        show([o])
        o.location = (0, 0, 0)
        tgt = (0, 0, d.z * 0.45)
        _cam(scene, (sz * 1.35, -sz * 1.9, d.z * 0.62), tgt, lens=50)
        render(scene, os.path.join(rdir, "individual_%s.png" % s))
        _hide_all([o])

    # ---------- lineup + scale (all species in one row, with R15 figure)
    _clear_rv()
    _lights(scene)
    gap = 5.0
    xs, x = {}, 0.0
    for s in sids:
        w = max(lod0[s].dimensions.x, lod0[s].dimensions.y)
        x += w * 0.5
        xs[s] = x
        x += w * 0.5 + gap
    total = x
    _ground(total + 40, 60)
    pos = [(lod0[s], (xs[s], 0), 0.0) for s in sids]
    show([])
    for s in sids:
        lod0[s].hide_render = False
        lod0[s].hide_viewport = False
        lod0[s].location = (xs[s], 0, 0)
    _figure(-4.0)
    hmax = max(lod0[s].dimensions.z for s in sids)
    _setup(scene, 2400, 700)
    _cam(scene, (total * 0.5, -total * 0.62, hmax * 0.5), (total * 0.5, 0, hmax * 0.42), lens=50)
    # lens wide enough: use orthographic for readability
    _cam(scene, (total * 0.5 - 2, -400, hmax * 0.46), (total * 0.5 - 2, 0, hmax * 0.46), ortho=max(total + 8, (hmax * 1.1) * 3.4))
    render(scene, os.path.join(rdir, "lineup.png"))
    # scale comparison: figure + each tree/shrub at same ortho, 2 rows not needed -> close crop of the first few
    _setup(scene, 1800, 600)
    _cam(scene, (total * 0.5 - 2, -400, hmax * 0.46), (total * 0.5 - 2, 0, hmax * 0.46), ortho=max(total + 8, (hmax * 1.1) * 3.0))
    render(scene, os.path.join(rdir, "scale_r15.png"))
    for s in sids:
        _hide_all([lod0[s]])

    # ---------- LOD strip: each species rows, 4 columns
    _clear_rv()
    _lights(scene)
    rows = len(sids)
    colw = max(max(o.dimensions.x, o.dimensions.y) for d in objs.values() for o in d.values()) * 1.15
    cellh = max(max(o.dimensions.z for o in d.values()) for d in objs.values())
    _ground(colw * 5, 20)
    # one image per species group of LODs, then stitch not needed: place all LODs per species on a row, species by species
    for s in sids:
        _clear_rv()
        _lights(scene)
        lods = sorted(objs[s])
        w = max(max(o.dimensions.x, o.dimensions.y) for o in objs[s].values())
        h = max(o.dimensions.z for o in objs[s].values())
        gp = w * 1.25
        _ground(gp * 6, 20)
        for i, l in enumerate(lods):
            o = objs[s][l]
            o.hide_render = False
            o.hide_viewport = False
            o.location = ((i - (len(lods) - 1) / 2) * gp, 0, 0)
        _setup(scene, 1400, 500)
        sc = max(gp * len(lods), h * 2.4)
        _cam(scene, (0, -400, h * 0.5), (0, 0, h * 0.5), ortho=sc)
        render(scene, os.path.join(rdir, "lod_%s.png" % s))
        for o in objs[s].values():
            o.hide_render = True
            o.hide_viewport = True

    # ---------- wireframe (Workbench) of LOD0 lineup
    _clear_rv()
    _ground(total + 40, 60)
    for s in sids:
        o = lod0[s]
        o.hide_render = False
        o.hide_viewport = False
        o.location = (xs[s], 0, 0)
        o.display_type = "WIRE"
    for o in bpy.data.objects:
        if o.name == "RV_ground":
            o.hide_render = True
    prev = scene.render.engine
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.type = "SOLID"
    sh.light = "FLAT"
    sh.color_type = "SINGLE"
    sh.show_object_outline = False
    sh.single_color = (0.85, 0.9, 0.85)
    scene.display.render_aa = "8"
    try:
        scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.07, 1)
    except Exception:
        pass
    _setup_wire = True
    scene.render.resolution_x, scene.render.resolution_y = 2400, 700
    scene.render.engine = "BLENDER_WORKBENCH"
    _cam(scene, (total * 0.5 - 2, -400, hmax * 0.46), (total * 0.5 - 2, 0, hmax * 0.46), ortho=max(total + 8, (hmax * 1.1) * 3.4))
    render(scene, os.path.join(rdir, "wire.png"))
    for s in sids:
        lod0[s].display_type = "TEXTURED"
        lod0[s].hide_render = True
        lod0[s].hide_viewport = True
    scene.render.engine = prev
    _engine(scene)
    for o in bpy.data.objects:
        if o.name == "RV_ground":
            o.hide_render = False

    # ---------- dense composition: ~200 instances, role mix
    rng = random.Random(7)
    _clear_rv()
    _lights(scene)
    _ground(220, 220)
    weights = weights or {"Canopy": 22, "Mid": 28, "Scrub": 55, "Ground": 80, "Log": 8, "Rock": 8}
    bag = []
    for s in sids:
        role = s.split("_")[0]
        n = max(1, int(round(weights.get(role, 20) / max(1, len([q for q in sids if q.startswith(role)])))))
        bag += [s] * n
    inst = []
    for s in bag:
        inst.append((objs[s][0], (rng.uniform(-70, 70), rng.uniform(-10, 85)), rng.uniform(0, 6.28)))
    _setup(scene, 1800, 900)
    # copies must be visible even though sources hidden
    cps = _place(None, inst)
    for c in cps:
        c.hide_render = False
    _figure(-6.0, -6.0)
    _cam(scene, (0, -78, 11.0), (0, 20, 15.0), lens=32)
    render(scene, os.path.join(rdir, "dense.png"))
    return eng
