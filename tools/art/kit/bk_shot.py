"""Preview renderer for BASEKIT pieces (inside Blender): exec(open(...).read()); shot([names], out_png, az, el)"""
import bpy, math, mathutils


def shot(names, out, az=-30, el=28, res=(1400, 800), pad=1.12, cols=7, gap=24):
    """Temporarily lays the named roots in a tight grid (cols x rows, `gap` apart) so one image shows many pieces; restores after."""
    sc = bpy.context.scene
    saved = {n: bpy.data.objects[n].location.copy() for n in names}
    for i, n in enumerate(names):
        bpy.data.objects[n].location = (1000 + (i % cols) * gap, 1000 - (i // cols) * gap, 0)
    bpy.context.view_layer.update()
    try:
        _shot(names, out, az, el, res, pad)
    finally:
        for n, l in saved.items():
            bpy.data.objects[n].location = l
        bpy.context.view_layer.update()


def _shot(names, out, az, el, res, pad):
    sc = bpy.context.scene
    vis = set(); pts = []
    for n in names:
        r = bpy.data.objects[n]
        for c in [r] + list(r.children_recursive):
            vis.add(c.name)
            if c.type == "MESH":
                for b in c.bound_box:
                    pts.append(c.matrix_world @ mathutils.Vector(b))
    for o in bpy.data.objects:
        if o.type in ("MESH", "EMPTY"):
            o.hide_render = o.name not in vis
    mn = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (mn + mx) / 2
    size = (mx - mn).length
    cam = bpy.data.objects.get("TMPCAM")
    if cam is None:
        cam = bpy.data.objects.new("TMPCAM", bpy.data.cameras.new("TMPCAM"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.clip_start = 0.1; cam.data.clip_end = 20000
    d = size * 2
    az_, el_ = math.radians(az), math.radians(el)
    cam.location = ctr + mathutils.Vector((math.sin(az_) * math.cos(el_), -math.cos(az_) * math.cos(el_), math.sin(el_))) * d
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    xs = [(inv @ p).x for p in pts]; ys = [(inv @ p).y for p in pts]
    aspect = res[0] / res[1]
    cam.data.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * aspect) * pad
    cam.data.shift_x = ((max(xs) + min(xs)) / 2) / cam.data.ortho_scale
    cam.data.shift_y = ((max(ys) + min(ys)) / 2) / cam.data.ortho_scale
    viewcol = {"BK_Panel": (0.55, 0.58, 0.6, 1), "BK_Frame": (0.3, 0.32, 0.36, 1), "BK_Hazard": (0.95, 0.7, 0.05, 1), "BK_Navy": (0.18, 0.28, 0.5, 1),
               "BK_Glass": (0.3, 0.7, 0.85, 1), "BK_Soil": (0.4, 0.3, 0.2, 1), "BK_Glow": (1.0, 0.5, 0.05, 1), "BK_Cyan": (0.1, 0.8, 1, 1)}
    for k, v in viewcol.items():
        if k in bpy.data.materials:
            bpy.data.materials[k].diffuse_color = v
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = out
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.film_transparent = False
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
    bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects:
        o.hide_render = False
    print("shot", out, "pts", len(pts), "size", round(size, 1))
