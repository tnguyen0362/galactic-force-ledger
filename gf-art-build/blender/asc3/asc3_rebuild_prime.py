"""asc3_rebuild_prime: D8 fix deployment. Run headless on a COPY of asc3_v04.blend:
  blender --background asc3_v05_work.blend --python asc3_rebuild_prime.py
Deletes old Prime (meshes/rig/actions/LODs/attachments/collision), rebuilds Prime from
asc3_gen.py (post-patch_v09), applies lineup offset (18.4,0,0), regenerates Prime
attachments + collision (finish logic, scoped), saves out_asc3/asc3_v05.blend.
v04 source file is never opened for writing.
"""
import bpy
from mathutils import Vector

OUT = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\asc3_v05.blend"
OFF = Vector((18.4, 0, 0))

# 1) strip old Prime
for cn in ("ASC3_Prime", "ASC3_Prime_LOD1", "ASC3_Prime_LOD2", "ASC3_Prime_LOD3"):
    c = bpy.data.collections.get(cn)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
rig = bpy.data.objects.get("Prime_Rig")
if rig:
    bpy.data.objects.remove(rig, do_unlink=True)
for a in list(bpy.data.actions):
    if a.name.startswith("Prime_"):
        bpy.data.actions.remove(a)
ac = bpy.data.collections.get("ASC3_Attach")
if ac:
    for o in list(ac.objects):
        if o.name.startswith("ATT_Prime_"):
            bpy.data.objects.remove(o, do_unlink=True)
cc = bpy.data.collections.get("ASC3_COL")
if cc:
    for o in list(cc.objects):
        if o.name.startswith("COL_Prime_"):
            bpy.data.objects.remove(o, do_unlink=True)
print("STRIPPED old Prime")

# 2) rebuild Prime from generator
ns = {"ARCH": "Prime", "ARMS": "aim", "RIG": 1, "__name__": "asc3prime"}
exec(open(r"C:\Users\tnguy\gf-art-build\blender\asc3\asc3_gen.py", encoding="utf-8").read(), ns)
coll = bpy.data.collections["ASC3_Prime"]
for o in coll.objects:
    o.location = o.location + OFF
arm = bpy.data.objects.get("Prime_Rig")
if arm:
    arm.location = arm.location + OFF
bpy.context.view_layer.update()
print("REBUILT Prime parts:", len([o for o in coll.objects if o.type == 'MESH']), "rig:", bool(arm))

# 3) scoped attachments (asc3_finish logic, Prime only)
def bp(bone):
    return arm.matrix_world @ arm.data.bones[bone].head_local

def add_empty(name, loc):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .09; e.location = loc
    ac.objects.link(e); return e

add_empty("ATT_Prime_Root", bp("HumanoidRootPart"))
add_empty("ATT_Prime_Head", bp("Head"))
add_empty("ATT_Prime_Chest", bp("UpperTorso"))
add_empty("ATT_Prime_HandR", bp("RightHand"))
add_empty("ATT_Prime_HandL", bp("LeftHand"))
add_empty("ATT_Prime_FootR", bp("RightFoot"))
add_empty("ATT_Prime_FootL", bp("LeftFoot"))
if "Rifle" in arm.data.bones:
    grip = bp("Rifle"); tail = arm.matrix_world @ arm.data.bones["Rifle"].tail_local
    d = (tail - grip).normalized()
    add_empty("ATT_Prime_WeaponGrip", grip)
    add_empty("ATT_Prime_Muzzle", grip + d * 1.0)

# 4) scoped collision (asc3_finish logic, Prime only)
def aabb(coll):
    mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
    for o in coll.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.location + v.co; mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
    return mins, maxs

import bmesh
def col_box(name, centre, size):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = centre; o.display_type = 'WIRE'; o.hide_render = True
    cc.objects.link(o); return o

mins, maxs = aabb(coll); c = (mins + maxs) / 2; sz = maxs - mins
col_box("COL_Prime_Torso", (c.x, c.y, mins.z + sz.z * .58), (sz.x * .52, sz.y * .42, sz.z * .5))
col_box("COL_Prime_Head", (c.x, c.y + sz.y * .18, mins.z + sz.z * .93), (.26, .26, sz.z * .16))
print("Prime AABB zmin", round(mins.z, 3), "height", round(sz.z, 3), "attach total", len(ac.objects), "col total", len(cc.objects))

# 5) verify rear block materials present on UpperTorso mesh
for o in coll.objects:
    if o.type == 'MESH' and "UpperTorso" in o.name and "LOD" not in o.name:
        print("UPPERTORSO_MATS", o.name, [m.name if m else None for m in o.data.materials])
        o.data.calc_loop_triangles()
        print("UPPERTORSO_TRIS", len(o.data.loop_triangles))

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVEDV05", OUT)
