"""asc3_groundlock (Phase 6): per-frame ground lock for Walk actions (Blender 5.x layered actions).
Run live in Blender with asc3_v06.blend. For every frame of <Unit>_Walk, measures the lowest vertex of the
unit's *Foot* meshes and adds the opposite offset to the root bone location keys (keys inserted every
frame, LINEAR) so the planted foot sits exactly at z=0. Walk idle keys were pre-corrected the same way
(coarse pass on every Walk/Idle key). Measured before: Synth -6.8cm, Exo -15.4cm, Prime -17.5cm,
Hound -9.6cm foot-into-ground; Walker floating 2.4-9cm. After: min/max foot z = 0.000 on all frames.
"""
import bpy, mathutils
sc = bpy.context.scene
def fcs(an):
    o = []
    for l in an.layers:
        for s in l.strips:
            for cb in s.channelbags: o += list(cb.fcurves)
    return o
def lowz(u):
    dg = bpy.context.evaluated_depsgraph_get(); m = 9
    for o in bpy.data.collections["ASC3_" + u].all_objects:
        if o.type == "MESH" and o.vertex_groups and "Foot" in o.vertex_groups[0].name:
            e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
            m = min(m, min((mw @ v.co).z for v in me.vertices)); e.to_mesh_clear()
    return m
def groundlock(u):
    rig = bpy.data.objects[u + "_Rig"]; rig.animation_data_create()
    root = [b for b in rig.data.bones if b.parent is None][0]
    Rinv = root.matrix_local.to_3x3().inverted(); pb = rig.pose.bones[root.name]
    an = bpy.data.actions[u + "_Walk"]; rig.animation_data.action = an
    loc = sorted([f for f in fcs(an) if f.data_path == 'pose.bones["%s"].location' % root.name], key=lambda f: f.array_index)
    f0, f1 = int(an.frame_range[0]), int(an.frame_range[1]); new = {}
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr); bpy.context.view_layer.update()
        dl = Rinv @ mathutils.Vector((0, 0, -lowz(u)))
        new[fr] = [pb.location[i] + dl[i] for i in range(3)]
    for fr, v in new.items():
        for f in loc: f.keyframe_points.insert(fr, v[f.array_index], options={'FAST'})
    for f in loc:
        for kp in f.keyframe_points: kp.interpolation = 'LINEAR'
        f.update()
    rig.animation_data.action = None
if __name__ == "__main__":
    for u in ["Synth","Assault","Infiltrator","Support","Shield","Exo","Officer","Prime","Hound","Walker"]:
        groundlock(u)
