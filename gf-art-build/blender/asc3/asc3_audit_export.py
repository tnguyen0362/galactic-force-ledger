"""asc3_audit_export: LOD1/LOD2 decimated copies, per-unit GLB export (LOD0, transforms zeroed),
measured stats JSON -> out_asc3/stats.json. Run inside Blender after a full asc3 build.
Lineup offsets are temporarily zeroed for export and restored afterwards.
"""
import bpy, os, json, math
from mathutils import Vector

OUT = r"C:\Users\tnguy\gf-art-build\blender\out_asc3"
os.makedirs(OUT, exist_ok=True)
UNITS = ["Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime", "Hound", "Drone", "Walker"]
OFFSETS = {"Synth": (0, 0, 0), "Assault": (2.3, 0, 0), "Infiltrator": (4.6, 0, 0), "Support": (6.9, 0, 0),
           "Shield": (9.2, 0, 0), "Exo": (12.2, 0, 0), "Officer": (15.2, 0, 0), "Prime": (18.4, 0, 0),
           "Hound": (1.5, -3.2, 0), "Drone": (5.0, -3.2, 0), "Walker": (11.0, -3.4, 0)}
LODS = [("LOD1", 0.45), ("LOD2", 0.18), ("LOD3", 0.06)]

stats = {}

def mesh_tris(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)

def unit_stats(unit, coll):
    tris = verts = parts = 0
    for o in coll.objects:
        if o.type == 'MESH':
            tris += mesh_tris(o); verts += len(o.data.vertices); parts += 1
    return dict(tris=tris, verts=verts, parts=parts)

# ---- LOD copies -------------------------------------------------------------
for unit in UNITS:
    src = bpy.data.collections["ASC3_" + unit]
    stats[unit] = {"LOD0": unit_stats(unit, src)}
    for lod_name, ratio in LODS:
        cname = "ASC3_%s_%s" % (unit, lod_name)
        if cname in bpy.data.collections:
            old = bpy.data.collections[cname]
            for o in list(old.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(old)
        lc = bpy.data.collections.new(cname)
        bpy.context.scene.collection.children.link(lc)  # hide only AFTER decimate bake (hidden objects evaluate unevaluated)
        for o in src.objects:
            if o.type != 'MESH':
                continue
            dup = o.copy(); dup.data = o.data.copy()
            dup.name = o.name + "_" + lod_name
            for m in list(dup.modifiers):
                dup.modifiers.remove(m)
            dec = dup.modifiers.new("Dec", 'DECIMATE'); dec.ratio = ratio; dec.use_collapse_triangulate = True
            lc.objects.link(dup)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            ev = dup.evaluated_get(dg)
            newmesh = bpy.data.meshes.new_from_object(ev)
            dup.data = newmesh
            for m in list(dup.modifiers):
                dup.modifiers.remove(m)
            dup.hide_render = True; dup.hide_viewport = True
        stats[unit][lod_name] = unit_stats(unit, lc)
        lc.hide_viewport = True; lc.hide_render = True
    arm = bpy.data.objects.get(unit + "_Rig")
    stats[unit]["bones"] = len(arm.data.bones) if arm else 0
    stats[unit]["actions"] = sorted(a.name for a in bpy.data.actions if a.name.startswith(unit + "_") and not a.name.endswith(".001"))
    print(unit, stats[unit])

# ---- GLB exports (LOD0, lineup offsets zeroed) -------------------------------
for unit in UNITS:
    off = Vector(OFFSETS[unit])
    src = bpy.data.collections["ASC3_" + unit]
    objs = [o for o in src.objects if o.type == 'MESH']
    arm = bpy.data.objects.get(unit + "_Rig")
    sel = objs + ([arm] if arm else [])
    for o in sel:
        o.location = o.location - off
    if arm:
        for o in objs:
            mw = o.matrix_world.copy(); o.parent = arm; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel:
        o.select_set(True)
    bpy.context.view_layer.objects.active = sel[0]
    path = os.path.join(OUT, "ASC3_%s.glb" % unit)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_animations=False)
    if arm:
        for o in objs:
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in sel:
        o.location = o.location + off
    stats[unit]["glb_bytes"] = os.path.getsize(path)
    print("EXPORTED", path, stats[unit]["glb_bytes"])

stats["_meta"] = {
    "shared_materials": sorted(m.name for m in bpy.data.materials if m.name.startswith("ASC3_")),
    "attachment_count": len(bpy.data.collections["ASC3_Attach"].objects) if "ASC3_Attach" in bpy.data.collections else 0,
    "collision_count": len(bpy.data.collections["ASC3_COL"].objects) if "ASC3_COL" in bpy.data.collections else 0,
    "note": "LOD counts measured on decimated hidden copies; GLB = LOD0 export_apply (edge-split baked), no animations exported.",
}
with open(os.path.join(OUT, "stats.json"), "w") as f:
    json.dump(stats, f, indent=1)
print("STATS WRITTEN", os.path.join(OUT, "stats.json"))
