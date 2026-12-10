"""asc3_renderlod: LOD0-3 comparison renders from asc3_v04.blend (untextured source meshes,
studio lights). Usage: blender --background asc3_v04.blend --python asc3_renderlod.py -- <Arch>
Shows ASC3_<Arch> (LOD0) then ASC3_<Arch>_LOD1cuda... collections ASC3_<Arch>_LOD{1,2,3} in turn,
same framing (contact sheet assembled externally). Output: out_asc3/lod_<Arch>_L{0..3}.png
"""
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arch = argv[0] if argv else "Synth"

LOD_COLLS = [arch and "ASC3_" + arch, "ASC3_%s_LOD1" % arch, "ASC3_%s_LOD2" % arch, "ASC3_%s_LOD3" % arch]
# bounds from LOD0 collection
coll0 = bpy.data.collections["ASC3_" + arch]
mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
for o in coll0.objects:
    if o.type != 'MESH':
        continue
    for v in o.data.vertices:
        w = o.location + v.co; mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
c = (mins + maxs) / 2
size = max(maxs - mins); dist = size * 1.9
az = math.radians(35); el = math.radians(10)
cam = bpy.data.objects["ASC3_Cam"]
cam.location = c + Vector((dist * math.cos(el) * math.sin(az), dist * math.cos(el) * math.cos(az), dist * math.sin(el)))
cam.rotation_euler = (c - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 42
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900; sc.render.resolution_y = 675; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'

for i, cn in enumerate(LOD_COLLS):
    for coll in bpy.data.collections:
        if coll.name.startswith("ASC3_") or coll.name.startswith("ASC3B_"):
            active = (coll.name == cn)
            coll.hide_render = not active
            # audit hid LOD objects individually (hide_render+hide_viewport): unhide target's objects
            for o in coll.objects:
                o.hide_render = not active
                if active:
                    o.hide_viewport = False
    rig = bpy.data.objects.get(arch + "_Rig")
    if rig:
        rig.hide_render = True
    sc.render.filepath = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\lod_%s_L%d.png" % (arch, i)
    bpy.ops.render.render(write_still=True)
    print("LODRENDER", sc.render.filepath)
