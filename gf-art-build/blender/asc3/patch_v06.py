"""patch_v06: restore into make_asc3.py the two v0.1 direct-to-asc3_gen fixes lost on regen:
1) pose-bone reset at end of _make_actions (else rigs stay in Death pose)
2) setup_studio() helper appended after _make_actions in APPEND
"""
import pathlib

mk = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\make_asc3.py")
s = mk.read_text(encoding="utf-8")

old = '    arm.animation_data.action = None\n    print("ASC3 rig actions:"'
assert s.count(old) == 1
new = ("    arm.animation_data.action = None\n"
       "    for pb in arm.pose.bones:  # reset to rest pose (last keyed Death values would otherwise linger)\n"
       "        pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)\n"
       "    bpy.context.scene.frame_set(1)\n"
       '    print("ASC3 rig actions:"')
s = s.replace(old, new)

bak = pathlib.Path(r"C:\Users\tnguy\gf-art-build\blender\asc3\asc3_gen_v01.py.bak").read_text(encoding="utf-8")
i = bak.index("\n\ndef setup_studio():")
studio = bak[i:]
assert "def setup_studio():" in studio and len(studio) < 3000
anchor = '    print("ASC3 rig actions:", [a.name for a in bpy.data.actions if a.name.startswith(unit + "_")])\n\'\'\''
assert s.count(anchor) == 1, s.count(anchor)
s = s.replace(anchor, '    print("ASC3 rig actions:", [a.name for a in bpy.data.actions if a.name.startswith(unit + "_")])\n' + studio.rstrip() + "\n'''")
mk.write_text(s, encoding="utf-8")
print("make_asc3: pose-reset + setup_studio restored into APPEND")
