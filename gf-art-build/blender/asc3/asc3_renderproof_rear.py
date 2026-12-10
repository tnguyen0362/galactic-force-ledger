"""asc3_renderproof_rear: textured rear three-quarter (and optional low) proof.
blender --background asc3_bake_<Arch>.blend --python asc3_renderproof_rear.py -- <Arch> [az_deg] [el_deg] [suffix]
Writes out_asc3/texproof_<Arch>_<suffix>.png (default suffix 'rear'). Same framing as asc3_renderproof.
"""
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arch = argv[0] if argv else "Synth"
az = math.radians(float(argv[1])) if len(argv) > 1 else math.radians(215)
el = math.radians(float(argv[2])) if len(argv) > 2 else math.radians(12)
suffix = argv[3] if len(argv) > 3 else "rear"

for nm in ("ASC3_" + arch,):
    c = bpy.data.collections.get(nm)
    if c:
        c.hide_viewport = True
if suffix == "side":  # lineup runs along X: hide neighbour units (source ASC3_* + other ASC3B_*) or they occlude the profile
    for coll in bpy.data.collections:
        if coll.name.startswith("ASC3_") or (coll.name.startswith("ASC3B_") and coll.name != "ASC3B_" + arch):
            coll.hide_render = True
rig = bpy.data.objects.get(arch + "_Rig")
if rig:
    rig.hide_viewport = True

coll = bpy.data.collections["ASC3B_" + arch]
mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
for o in coll.objects:
    if o.type != 'MESH':
        continue
    for v in o.data.vertices:
        w = o.location + v.co; mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
c = (mins + maxs) / 2
size = max(maxs - mins)
dist = size * 1.9
cam = bpy.data.objects["ASC3_Cam"]
cam.location = c + Vector((dist * math.cos(el) * math.sin(az), dist * math.cos(el) * math.cos(az), dist * math.sin(el)))
cam.rotation_euler = (c - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 42
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280; sc.render.resolution_y = 960; sc.render.resolution_percentage = 100
sc.render.filepath = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\texproof_%s_%s.png" % (arch, suffix)
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print("PROOFRENDER", sc.render.filepath)
