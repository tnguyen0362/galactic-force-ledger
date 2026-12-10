"""v10 non-humanoid edits to match the reference sheet (applied in live Blender on asc3_v10.blend):
 - Walker/Hound feet enlarged (rigid to same bone, so rig-safe): Walker xy*3.4 z*3.0, Hound xy*1.6 z*1.4
 - Drone 'Arms' (quad rotors) replaced by swept delta wings + red root stripe (sheet's Surveillance Drone is winged).
   Wing slabs: plate (mat1) + trim (mat2); all verts weighted to VisualRoot.
Run order: asc3_cleanup.cleanup(), redtone(), flatten_pauldron_apex(), then this, then bake (see bake_v10.log driver).
"""
