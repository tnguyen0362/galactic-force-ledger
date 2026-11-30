"""Headless pose check of BMM_Rig. blender -b hero_wip/bmm_rig_v1.blend --python bmm_rig_pose_test.py -- <shotdir>"""
import bpy, sys, math, os
sys.path.insert(0, r"C:\Users\tnguy\galactic-force\gf-art-build\blender")
from mathutils import Vector as V, Matrix
import bmm_lib2 as K
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
for c in bpy.data.collections:
    if c.name == "BMM_MECH":
        c.hide_render = True; c.hide_viewport = True
arm = bpy.data.objects["BMM_Rig"]
K.setup_world_and_lights()
# lights/camera were authored for the -Y facing mech; mirror them so the +Y facing front is lit
for o in bpy.data.objects:
    if o.name.startswith("BMMSHOT_") and o.type == "LIGHT":
        o.location.y *= -1; o.location.x *= -1
        o.rotation_euler = (V((0, 0, 3)) - o.location).to_track_quat('-Z', 'Y').to_euler()


def rot(name, axis, deg):
    """rotate pose bone about its own head with a world-space axis (parent chain handled by Blender)"""
    pb = arm.pose.bones[name]
    h = arm.matrix_world @ pb.head
    R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h)
    pb.matrix = R @ pb.matrix
    bpy.context.view_layer.update()


def reset():
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def shot(name, loc=(7.5, 8.5, 4.2), tgt=(0, 0, 2.8)):
    K.shot(os.path.join(OUT, name + ".png"), loc, tgt, 45, (800, 800))


reset(); shot("pose_rest")
reset()
rot("thigh.R", 'X', 38); rot("shin.R", 'X', -50); rot("foot.R", 'X', 12)
rot("thigh.L", 'X', -18); rot("shin.L", 'X', -10)
rot("upperarm.R", 'X', -25); rot("upperarm.L", 'X', 30); rot("forearm.L", 'X', 20)
rot("pelvis", 'Z', 8); rot("chest", 'Z', -12); rot("head", 'Z', 15)
shot("pose_stride")
reset()
rot("rack.L", 'X', 38); rot("rack.R", 'X', 38)
rot("upperarm.R", 'X', 80); rot("forearm.R", 'X', 10)
rot("upperarm.L", 'X', 50); rot("pod.L", 'X', 25)
rot("chest", 'X', -8); rot("head", 'Z', -20)
arm.pose.bones["cannon_recoil.R"].location = (0, -0.0, 0)
shot("pose_fire")
print("POSES DONE")
