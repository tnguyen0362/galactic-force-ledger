"""asc3_present v2: textured faction lineup from bake copies.
Run headless on the cumulative bake file:
  blender --background asc3_bake_Walker.blend --python asc3_present.py
Renders ASC3B_<arch> copies (atlas UVs + ASC3B materials, as in texproof_*) with studio lights,
hides source ASC3_* / LOD / rig / attach / collision collections. Ortho front view (+Y side,
units face +Y), auto-fit to world AABB. Output: out_asc3/lineup_textured.png.
(v1 rendered source meshes in v04: they carry no UV layer, so RT textures sampled one texel.)
"""
import bpy, math

OUT = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\lineup_textured.png"
ARCHES = ["Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime", "Hound", "Drone", "Walker"]

bpy.context.view_layer.update()
visible = 0
for c in bpy.data.collections:
    if c.name.startswith("ASC3B_"):
        c.hide_render = False
        visible += 1
    elif c.name.startswith("ASC3_") or c.name in ("ASC3_Camera",):
        c.hide_render = True
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        o.hide_render = True
print("BAKECOLLSVISIBLE", visible)

xs = []; zs = []
for arch in ARCHES:
    coll = bpy.data.collections.get("ASC3B_" + arch)
    if not coll:
        print("MISSINGBAKE", arch); continue
    for o in coll.objects:
        if o.type != 'MESH':
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); zs.append(w.z)
cx = (min(xs) + max(xs)) / 2; spanx = max(xs) - min(xs)
cz = (min(zs) + max(zs)) / 2; spanz = max(zs) - min(zs)
print("LINEUPBOUNDS x", min(xs), max(xs), "z", min(zs), max(zs))

scene = bpy.context.scene
cam = bpy.data.cameras.new("PresentCam"); cam.type = 'ORTHO'
aspect = 2560 / 1100
cam.ortho_scale = max(spanx * 1.06, spanz * aspect * 1.15)
co = bpy.data.objects.new("PresentCam", cam); scene.collection.objects.link(co)
co.location = (cx, 30, cz + 0.6); co.rotation_euler = (math.radians(87), 0, math.radians(180))
scene.camera = co
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 2560; scene.render.resolution_y = 1100; scene.render.resolution_percentage = 100
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("PRESENTDONE", OUT)
