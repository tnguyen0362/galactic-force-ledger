"""asc3_renderclose: textured close-up (head/torso) and top views from per-arch bake blends.
blender --background asc3_bake_<Arch>.blend --python asc3_renderclose.py -- <Arch> <close|top>
Solo mode: hides all source ASC3_* collections and other ASC3B_* (bake blends are cumulative
full-scene files; neighbours occlude off-axis views).
Output: out_asc3/texproof_<Arch>_<mode>.png
"""
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arch = argv[0] if argv else "Synth"
mode = argv[1] if len(argv) > 1 else "close"

for coll in bpy.data.collections:
    if coll.name.startswith("ASC3_") or (coll.name.startswith("ASC3B_") and coll.name != "ASC3B_" + arch):
        coll.hide_render = True
rig = bpy.data.objects.get(arch + "_Rig")
if rig:
    rig.hide_render = True

coll = bpy.data.collections["ASC3B_" + arch]
mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
for o in coll.objects:
    if o.type != 'MESH':
        continue
    for v in o.data.vertices:
        w = o.location + v.co; mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
c = (mins + maxs) / 2
size = max(maxs - mins)

if mode == "close":
    # aim at upper body: center xy, z at 72% of height; tighter distance
    c.z = mins.z + (maxs.z - mins.z) * 0.72
    dist = size * 0.95
    az = math.radians(30); el = math.radians(14)
else:  # top
    dist = size * 2.1
    az = math.radians(35); el = math.radians(72)

cam = bpy.data.objects["ASC3_Cam"]
cam.location = c + Vector((dist * math.cos(el) * math.sin(az), dist * math.cos(el) * math.cos(az), dist * math.sin(el)))
cam.rotation_euler = (c - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 42
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280; sc.render.resolution_y = 960; sc.render.resolution_percentage = 100
sc.render.filepath = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\texproof_%s_%s.png" % (arch, mode)
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print("PROOFRENDER", sc.render.filepath)
