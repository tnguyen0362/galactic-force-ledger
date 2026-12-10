"""asc3_battlefield: group presentation scene from ASC3B bake copies.
Run on cumulative bake file: blender --background asc3_bake_Walker.blend --python asc3_battlefield.py
Moves each ASC3B_<arch> group (location delta from its AABB) into a battlefield formation,
adds ground plane + sun, saves asc3_battlefield.blend (presentation source), renders
out_asc3/battlefield.png. Units face +Y; camera front-right low.
"""
import bpy, math
from mathutils import Vector

OUT_PNG = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\battlefield.png"
OUT_BLEND = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\asc3_battlefield.blend"

# desired formation: arch -> (center_x, center_y, base_z)
FORMATION = {
    "Walker":       (0.0, 7.0, 0.0),
    "Prime":        (-6.8, 5.0, 0.0),
    "Exo":          (6.8, 4.5, 0.0),
    "Officer":      (-3.4, 2.0, 0.0),
    "Shield":       (3.6, 1.6, 0.0),
    "Support":      (-3.6, 0.4, 0.0),
    "Synth":        (-1.7, -0.2, 0.0),
    "Assault":      (0.1, -0.6, 0.0),
    "Infiltrator":  (1.8, 0.0, 0.0),
    "Hound":        (-5.8, -1.8, 0.0),
    "Drone":        (0.4, 3.0, 5.2),
}

bpy.context.view_layer.update()
for coll in bpy.data.collections:
    if coll.name.startswith("ASC3_"):
        coll.hide_render = True
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        o.hide_render = True

for arch, (tx, ty, tz) in FORMATION.items():
    coll = bpy.data.collections.get("ASC3B_" + arch)
    if not coll:
        print("MISSING", arch); continue
    mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
    for o in coll.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.location + v.co
            mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
    c = (mins + maxs) / 2
    delta = Vector((tx - c.x, ty - c.y, tz - mins.z))
    for o in coll.objects:
        o.location += delta
    print("PLACED", arch, "delta", tuple(round(v, 2) for v in delta))

# ground
bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 2, 0))
ground = bpy.context.active_object
ground.name = "BattlefieldGround"
gm = bpy.data.materials.new("GroundMat"); gm.use_nodes = True
bsdf = gm.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.16, 0.18, 0.15, 1)
    bsdf.inputs["Roughness"].default_value = 0.95
ground.data.materials.append(gm)

# sun front-top-right (units face +Y)
sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 2.6; sun_d.angle = 0.5
sun = bpy.data.objects.new("Sun", sun_d); bpy.context.scene.collection.objects.link(sun)
sun.rotation_euler = Vector((0.45, -1.0, -0.85)).normalized().to_track_quat('-Z', 'Y').to_euler()

# camera low front-right
scene = bpy.context.scene
cam = bpy.data.cameras.new("BattleCam"); cam.lens = 35
co = bpy.data.objects.new("BattleCam", cam); scene.collection.objects.link(co)
target = Vector((0, 2.2, 1.9))
co.location = Vector((13.5, 21.0, 5.2))
co.rotation_euler = (target - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = co
for cn in ("ASC3_Camera",):
    c = bpy.data.collections.get(cn)
    if c:
        c.hide_render = True

scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 2560; scene.render.resolution_y = 1440; scene.render.resolution_percentage = 100
scene.render.filepath = OUT_PNG
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.render.render(write_still=True)
print("BATTLEFIELDONE", OUT_PNG, OUT_BLEND)
