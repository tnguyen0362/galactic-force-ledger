"""Human arsenal: other 7 weapons + same-scale lineup (AR01 appended from ar01_v1.blend).
blender -b --factory-startup --python gen_human_arsenal.py -- "<ABS out dir>"
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from human_arsenal_lib import *
import human_weapons as hw

out = sys.argv[sys.argv.index('--') + 1]
sc = setup_scene((1800, 760))
BUILD = [('P01', hw.p01), ('SMG03', hw.smg03), ('SG04', hw.sg04), ('GL22', hw.gl22), ('MR07', hw.mr07), ('LMG12', hw.lmg12), ('RL09', hw.rl09)]
BUD = {'AR01': 2000, 'SMG03': 1800, 'LMG12': 3000, 'SG04': 2000, 'MR07': 2500, 'GL22': 2500, 'RL09': 3000, 'P01': 1000}
rows = {'P01': (0, 0), 'SMG03': (1, 0), 'SG04': (2, 0), 'AR01': (3, 0), 'GL22': (0, 1), 'MR07': (1, 1), 'LMG12': (2, 1), 'RL09': (3, 1)}
SX, SZ = 3.5, 1.15

with bpy.data.libraries.load(os.path.join(out, 'ar01_v1.blend'), link=False) as (df, dt):
    dt.collections = ['AR01']
ar = dt.collections[0]
sc.collection.children.link(ar)
allw = {'AR01': ar}
rep = {}
for wid, fn in BUILD:
    c = bpy.data.collections.new(wid)
    sc.collection.children.link(c)
    body, mag = fn(c)
    for o in body:
        o.name = wid + '_' + o.name
    for o in mag:
        o.name = wid + '_MAG_' + o.name
    for o in c.objects:
        if o.type == 'EMPTY':
            o.name = wid + '_' + o.name
    allw[wid] = c
    rep[wid] = {'tris_body': tri_count(body), 'tris_mag': tri_count(mag), 'parts': len(body) + len(mag)}
for wid, c in allw.items():
    meshes = [o for o in c.objects if o.type == 'MESH']
    rep.setdefault(wid, {})
    rep[wid]['tris_total'] = tri_count(meshes)
    rep[wid]['budget_lod0'] = BUD[wid]
    rep[wid]['within_budget'] = rep[wid]['tris_total'] <= BUD[wid]
    ys = [1e9, -1e9]
    for o in meshes:
        for cc in o.bound_box:
            ys = [min(ys[0], cc[1]), max(ys[1], cc[1])]
    rep[wid]['y_extent'] = [round(ys[0], 2), round(ys[1], 2)]
    rep[wid]['length'] = round(ys[1] - ys[0], 2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'arsenal_individual_v1.blend'), copy=True)
for wid, c in allw.items():
    col, row = rows[wid]
    dy, dz = col * SX - 0.9, -row * SZ
    for o in c.objects:
        o.location.y += dy
        o.location.z += dz
    c['lineup_offset'] = (0.0, dy, dz)
json.dump(rep, open(os.path.join(out, 'arsenal_report.json'), 'w'), indent=1)
print('REPORT', json.dumps({k: (v['tris_total'], v['budget_lod0'], v['length']) for k, v in rep.items()}))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'arsenal_lineup_v1.blend'), copy=True)
render_view(sc, os.path.join(out, 'lineup_side.png'), (16, 4.5, -0.45), target=(0, 4.5, -0.45), ortho=14.0)
render_view(sc, os.path.join(out, 'lineup_34.png'), (9, -9, 4.5), target=(0, 4.6, -0.5), lens=38)
