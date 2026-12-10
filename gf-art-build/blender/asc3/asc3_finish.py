"""asc3_finish: lineup offsets + attachment empties + simplified collision boxes.
Run inside Blender after building all 11 units and setup_studio()."""
import bpy, bmesh
from mathutils import Vector

OFFSETS = {"Synth": (0, 0, 0), "Assault": (2.3, 0, 0), "Infiltrator": (4.6, 0, 0), "Support": (6.9, 0, 0),
           "Shield": (9.2, 0, 0), "Exo": (12.2, 0, 0), "Officer": (15.2, 0, 0), "Prime": (18.4, 0, 0),
           "Hound": (1.5, -3.2, 0), "Drone": (5.0, -3.2, 0), "Walker": (11.0, -3.4, 0)}

for name in ("ASC3_Attach", "ASC3_COL"):
    if name in bpy.data.collections:
        c = bpy.data.collections[name]
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)

for unit, off in OFFSETS.items():
    v = Vector(off)
    for o in bpy.data.collections["ASC3_" + unit].objects:
        o.location = o.location + v
    arm = bpy.data.objects.get(unit + "_Rig")
    if arm:
        arm.location = arm.location + v

attach_coll = bpy.data.collections.new("ASC3_Attach")
bpy.context.scene.collection.children.link(attach_coll)

def add_empty(name, loc):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .09; e.location = loc
    attach_coll.objects.link(e); return e

for u in ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime"):
    arm = bpy.data.objects[u + "_Rig"]; M = arm.matrix_world
    def bp(bone, M=M, arm=arm):
        return M @ arm.data.bones[bone].head_local
    add_empty(f"ATT_{u}_Root", bp("HumanoidRootPart"))
    add_empty(f"ATT_{u}_Head", bp("Head"))
    add_empty(f"ATT_{u}_Chest", bp("UpperTorso"))
    add_empty(f"ATT_{u}_HandR", bp("RightHand"))
    add_empty(f"ATT_{u}_HandL", bp("LeftHand"))
    add_empty(f"ATT_{u}_FootR", bp("RightFoot"))
    add_empty(f"ATT_{u}_FootL", bp("LeftFoot"))
    if "Rifle" in arm.data.bones:
        grip = bp("Rifle"); tail = M @ arm.data.bones["Rifle"].tail_local
        d = (tail - grip).normalized()
        add_empty(f"ATT_{u}_WeaponGrip", grip)
        add_empty(f"ATT_{u}_Muzzle", grip + d * 1.0)
    if u == "Shield":
        add_empty("ATT_Shield_Shield", Vector((9.2 + .06, .38, 1.02)))

offs = {"Hound": Vector((1.5, -3.2, 0)), "Drone": Vector((5.0, -3.2, 0)), "Walker": Vector((11.0, -3.4, 0))}
land = {"Hound": [("Optic", (.095, .75, .86)), ("Root", (0, 0, .8)), ("FootFL", (-.52, .40, .05))],
        "Drone": [("Optic", (0, .40, 1.60)), ("Root", (0, 0, 1.60))],
        "Walker": [("Optic", (0, 1.70, 3.18)), ("CannonMuzzle", (0, 3.38, 3.97)), ("Root", (0, .1, 3.55)), ("FootFL", (-1.28, 1.62, .14))]}
for u, lst in land.items():
    for nm, p in lst:
        add_empty(f"ATT_{u}_{nm}", Vector(p) + offs[u])

col_coll = bpy.data.collections.new("ASC3_COL")
bpy.context.scene.collection.children.link(col_coll)

def col_box(name, centre, size):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = centre; o.display_type = 'WIRE'; o.hide_render = True
    col_coll.objects.link(o); return o

def aabb(coll):
    # raw-vertex AABB: Object.bound_box went stale across repeated exec-rebuilds in one session
    mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
    for o in coll.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.location + v.co; mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
    return mins, maxs

for u in ("Hound", "Drone", "Walker"):
    mins, maxs = aabb(bpy.data.collections["ASC3_" + u]); c = (mins + maxs) / 2; sz = maxs - mins
    col_box(f"COL_{u}_Body", (c.x, c.y, mins.z + sz.z * .62), (sz.x * .8, sz.y * .75, sz.z * .55))
    print(u, "size", tuple(round(v, 2) for v in sz), "zmin", round(mins.z, 2))
for u in ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime"):
    mins, maxs = aabb(bpy.data.collections["ASC3_" + u]); c = (mins + maxs) / 2; sz = maxs - mins
    col_box(f"COL_{u}_Torso", (c.x, c.y, mins.z + sz.z * .58), (sz.x * .52, sz.y * .42, sz.z * .5))
    col_box(f"COL_{u}_Head", (c.x, c.y + sz.y * .18, mins.z + sz.z * .93), (.26, .26, sz.z * .16))
    print(u, "size", tuple(round(v, 2) for v in sz), "zmin", round(mins.z, 2))
col_box("COL_Shield_Shield", (9.2 + .06, .40, 1.02), (.66, .10, 1.05))
print("attachments:", len(attach_coll.objects), "collision:", len(col_coll.objects))
