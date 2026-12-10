"""asc3_machinerig: authoring rigs + gait/hover actions for Hound, War Walker, Surveillance Drone.
Rigid whole-part vertex groups on armatures whose bones match the geometry builders' joint
coordinates (asc3_gen build_hound/build_walker/build_drone). Run in Blender after machine build
(before or after lineup offsets; armature inherits the collection offset from Body object).
Actions: Hound Idle/Walk, Walker Idle/Walk, Drone Hover/Scan. Pose reset to rest at end.
"""
import bpy, math
from mathutils import Vector

def _rig(unit, joints, parents, part2bone, tails=None):
    coll = bpy.data.collections["ASC3_" + unit]
    import re as _re
    def _key(nm):
        k = nm.rsplit("|", 1)[-1]
        return _re.sub(r"\.\d+$", "", k)
    objs = {_key(o.name): o for o in coll.objects if o.type == 'MESH'}
    base = objs.get("Body")
    off = base.location.copy() if base else Vector((0, 0, 0))
    arm_data = bpy.data.armatures.new(unit + "_RigData")
    arm = bpy.data.objects.new(unit + "_Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    arm.location = off
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for nm, pj in joints.items():
        b = arm_data.edit_bones.new(nm)
        b.head = pj
        pn = parents.get(nm)
        if tails and nm in tails:
            b.tail = pj + Vector(tails[nm])
        elif pn in joints:
            d = pj - joints[pn]
            b.tail = pj + (d.normalized() * 0.12 if d.length > 1e-5 else Vector((0, 0, .12)))
        else:
            b.tail = pj + Vector((0, 0, .12))
        if pn in eb:
            b.parent = eb[pn]
        eb[nm] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for part, bone in part2bone.items():
        o = objs.get(part)
        if not o or bone not in eb:
            continue
        vg = o.vertex_groups.new(name=bone)
        vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        md = o.modifiers.new("Rig", "ARMATURE"); md.object = arm
    arm.hide_render = True
    return arm

def _key(pb, f):
    pb.keyframe_insert(data_path="rotation_euler", frame=f)
    pb.keyframe_insert(data_path="location", frame=f)

def _set(pb, rx=0.0, ry=0.0, rz=0.0, loc=(0, 0, 0)):
    pb.rotation_mode = 'XYZ'; pb.rotation_euler = (rx, ry, rz); pb.location = loc

def _action(arm, name):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act
    return act

def _reset(arm):
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.scene.frame_set(1)

# ---------------------------------------------------------------- Hound
def rig_hound():
    J = {"Body": Vector((0, 0, .80)), "Head": Vector((0, .66, .82))}
    P = {"Body": None, "Head": "Body"}
    P2B = {"Body": "Body", "Head": "Head", "Glow_Head": "Head"}
    legs = {"FL": ((-0.30, .32, .72), (-0.50, .40, .38), (-0.52, .34, .08)),
            "FR": ((0.30, .32, .72), (0.50, .40, .38), (0.52, .34, .08)),
            "RL": ((-0.30, -.34, .72), (-0.50, -.42, .38), (-0.52, -.36, .08)),
            "RR": ((0.30, -.34, .72), (0.50, -.42, .38), (0.52, -.36, .08))}
    for pref, (hip, knee, ank) in legs.items():
        J[pref + "UpperLeg"] = Vector(hip); J[pref + "LowerLeg"] = Vector(knee); J[pref + "Foot"] = Vector(ank)
        P[pref + "UpperLeg"] = "Body"; P[pref + "LowerLeg"] = pref + "UpperLeg"; P[pref + "Foot"] = pref + "LowerLeg"
        P2B[pref + "UpperLeg"] = pref + "UpperLeg"; P2B[pref + "LowerLeg"] = pref + "LowerLeg"; P2B[pref + "Foot"] = pref + "Foot"
    tails = {"Head": (0, .22, 0)}
    for pref, (hip, knee, ank) in legs.items():
        tails[pref + "Foot"] = (0, .18, -.02)
    arm = _rig("Hound", J, P, P2B, tails)
    B = arm.pose.bones
    act = _action(arm, "Hound_Idle")
    for f in range(0, 73, 6):
        t = f / 24.0
        for nm, pb in B.items():
            if nm == "Head": _set(pb, ry=.35 * math.sin(t * .6), rx=.06 * math.sin(t * 1.3))
            elif nm == "Body": _set(pb, loc=(0, 0, .008 * math.sin(t * 1.4)))
            else: _set(pb)
            _key(pb, f)
    act = _action(arm, "Hound_Walk")
    phase = {"FL": 0.0, "RR": 0.0, "FR": math.pi, "RL": math.pi}
    for f in range(0, 25, 3):
        p = 2 * math.pi * f / 24.0
        for nm, pb in B.items():
            if nm.endswith("UpperLeg"):
                _set(pb, rx=.42 * math.sin(p + phase[nm[:2]]))
            elif nm.endswith("LowerLeg"):
                _set(pb, rx=-.5 * max(0.0, math.sin(p + phase[nm[:2]] - .8)))
            elif nm.endswith("Foot"):
                _set(pb, rx=-.15 * math.sin(p + phase[nm[:2]] - .5))
            elif nm == "Body":
                _set(pb, rx=.03 * math.sin(2 * p), rz=.025 * math.sin(p), loc=(0, 0, .02 * abs(math.sin(p))))
            elif nm == "Head":
                _set(pb, rx=.05 + .04 * math.sin(2 * p), ry=.06 * math.sin(p))
            else:
                _set(pb)
            _key(pb, f)
    _reset(arm)
    print("Hound rig done:", [b.name for b in arm.data.bones])
    return arm

# ---------------------------------------------------------------- Walker
def rig_walker():
    J = {"Body": Vector((0, .1, 3.55)), "Optics": Vector((0, 1.52, 3.18)), "Cannon": Vector((0, 1.82, 3.80))}
    P = {"Body": None, "Optics": "Body", "Cannon": "Body"}
    P2B = {"Body": "Body", "Optics": "Optics", "Cannon": "Cannon", "Glow_Body": "Optics"}
    legs = {"FL": ((-0.95, 1.15, 3.30), (-1.48, 1.38, 1.90), (-1.28, 1.52, .20)),
            "FR": ((0.95, 1.15, 3.30), (1.48, 1.38, 1.90), (1.28, 1.52, .20)),
            "RL": ((-0.95, -1.15, 3.30), (-1.48, -1.38, 1.90), (-1.28, -1.52, .20)),
            "RR": ((0.95, -1.15, 3.30), (1.48, -1.38, 1.90), (1.28, -1.52, .20))}
    for pref, (hip, knee, ank) in legs.items():
        J[pref + "UpperLeg"] = Vector(hip); J[pref + "LowerLeg"] = Vector(knee); J[pref + "Foot"] = Vector(ank)
        P[pref + "UpperLeg"] = "Body"; P[pref + "LowerLeg"] = pref + "UpperLeg"; P[pref + "Foot"] = pref + "LowerLeg"
        P2B[pref + "UpperLeg"] = pref + "UpperLeg"; P2B[pref + "LowerLeg"] = pref + "LowerLeg"; P2B[pref + "Foot"] = pref + "Foot"
    tails = {"Optics": (0, .25, 0), "Cannon": (0, .4, .05)}
    for pref in legs:
        tails[pref + "Foot"] = (0, .3, -.02)
    arm = _rig("Walker", J, P, P2B, tails)
    B = arm.pose.bones
    act = _action(arm, "Walker_Idle")
    for f in range(0, 97, 8):
        t = f / 24.0
        for nm, pb in B.items():
            if nm == "Body": _set(pb, rz=.006 * math.sin(t * .5), loc=(0, 0, .01 * math.sin(t * .9)))
            elif nm == "Optics": _set(pb, ry=.18 * math.sin(t * .4), rx=.03 * math.sin(t * .8))
            elif nm == "Cannon": _set(pb, ry=.10 * math.sin(t * .4 + .4))
            else: _set(pb)
            _key(pb, f)
    act = _action(arm, "Walker_Walk")
    phase = {"FL": 0.0, "RR": 0.0, "FR": math.pi, "RL": math.pi}
    for f in range(0, 73, 6):
        p = 2 * math.pi * f / 72.0
        for nm, pb in B.items():
            if nm.endswith("UpperLeg"):
                _set(pb, rx=.16 * math.sin(p + phase[nm[:2]]))
            elif nm.endswith("LowerLeg"):
                _set(pb, rx=-.20 * max(0.0, math.sin(p + phase[nm[:2]] - .8)))
            elif nm.endswith("Foot"):
                _set(pb, rx=-.08 * math.sin(p + phase[nm[:2]] - .5))
            elif nm == "Body":
                _set(pb, rz=.018 * math.sin(p), rx=.012 * math.sin(2 * p), loc=(0, 0, .035 * abs(math.sin(p))))
            elif nm == "Optics":
                _set(pb, rx=.02, ry=.05 * math.sin(p * .5))
            elif nm == "Cannon":
                _set(pb, ry=.06 * math.sin(p * .5 + .3))
            else:
                _set(pb)
            _key(pb, f)
    _reset(arm)
    print("Walker rig done:", [b.name for b in arm.data.bones])
    return arm

# ---------------------------------------------------------------- Drone
def rig_drone():
    J = {"VisualRoot": Vector((0, 0, 1.60)), "Optic": Vector((0, .30, 1.60))}
    P = {"VisualRoot": None, "Optic": "VisualRoot"}
    P2B = {"Body": "VisualRoot", "Arms": "VisualRoot", "Glow_Body": "Optic"}
    arm = _rig("Drone", J, P, P2B, {"VisualRoot": (0, 0, .12), "Optic": (0, .18, 0)})
    B = arm.pose.bones
    act = _action(arm, "Drone_Hover")
    for f in range(0, 73, 6):
        t = f / 24.0
        for nm, pb in B.items():
            if nm == "VisualRoot":
                _set(pb, rx=.05 * math.sin(t * .9), ry=.04 * math.sin(t * .7 + 1.0), loc=(0, 0, .045 * math.sin(t * 1.6)))
            elif nm == "Optic":
                _set(pb, ry=.30 * math.sin(t * .55), rx=.10 * math.sin(t * .8))
            else:
                _set(pb)
            _key(pb, f)
    act = _action(arm, "Drone_Scan")
    for f in range(0, 73, 6):
        t = f / 24.0
        for nm, pb in B.items():
            if nm == "VisualRoot":
                _set(pb, rx=.10 * math.sin(t * .5), loc=(0, 0, .03 * math.sin(t * 1.2)))
            elif nm == "Optic":
                _set(pb, ry=.65 * math.sin(t * .8), rx=.18 * math.sin(t * 1.1 + .5))
            else:
                _set(pb)
            _key(pb, f)
    _reset(arm)
    print("Drone rig done:", [b.name for b in arm.data.bones])
    return arm

def rig_all():
    rig_hound(); rig_walker(); rig_drone()
    print("machine rigs done")
