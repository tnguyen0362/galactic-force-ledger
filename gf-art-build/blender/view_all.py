"""Open in a NEW Blender window: lays out every LOD0 vegetation GLB, one row per biome. blender --python view_all.py"""
import bpy, os, glob
root = os.path.dirname(os.path.abspath(__file__))
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
y = 0.0
for biome in ["forest", "grassland", "arid", "tundra", "coastal"]:
    x = 0.0
    maxd = 0.0
    for p in sorted(glob.glob(os.path.join(root, "out_" + biome, "Veg_*.glb"))):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        new = [o for o in bpy.data.objects if o not in before]
        top = [o for o in new if o.parent is None]
        w = max([max(o.dimensions.x, o.dimensions.y) for o in new if o.type == "MESH"] + [1.0])
        d = max([o.dimensions.length for o in new if o.type == "MESH"] + [1.0])
        x += w * 0.5 + 3
        for o in top:
            o.location = (x, y, 0)
        x += w * 0.5
        maxd = max(maxd, d)
    y -= 70
for a in bpy.context.screen.areas:
    if a.type == "VIEW_3D":
        a.spaces[0].shading.type = "MATERIAL"
        a.spaces[0].clip_end = 5000
        with bpy.context.temp_override(area=a, region=a.regions[-1]):
            bpy.ops.view3d.view_all()
