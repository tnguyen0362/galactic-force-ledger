"""Finalize the human arsenal: merge+UV atlas (1024), LOD1/LOD2, GLB/FBX export, QA renders.
blender -b --factory-startup --python finalize_human_arsenal.py -- "<ABS out dir>"
Input: arsenal_individual_v1.blend (from gen_human_arsenal.py). Output: <out>/final/...
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
from human_arsenal_lib import PALETTE, ROUGH, METAL, hexlin, tri_count, setup_scene, render_view

out = sys.argv[sys.argv.index('--') + 1]
fin = os.path.join(out, 'final')
os.makedirs(fin, exist_ok=True)
for sub in ('atlas', 'export', 'renders'):
    os.makedirs(os.path.join(fin, sub), exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'arsenal_individual_v1.blend'))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 900, 500
ENGINE = sc.render.engine

BUD = {'AR01': (2000, 1000, 350), 'SMG03': (1800, 900, 300), 'LMG12': (3000, 1500, 500), 'SG04': (2000, 1000, 350),
       'MR07': (2500, 1250, 400), 'GL22': (2500, 1250, 400), 'RL09': (3000, 1500, 500), 'P01': (1000, 500, 200)}
ROWS = {'P01': (0, 0), 'SMG03': (1, 0), 'SG04': (2, 0), 'AR01': (3, 0), 'GL22': (0, 1), 'MR07': (1, 1), 'LMG12': (2, 1), 'RL09': (3, 1)}
ORDER = ['graphite', 'navy', 'steel', 'ceramic', 'gold', 'polymer', 'cyan']
GRID = 4

# ---------- atlas textures (1024^2, 4x4 swatch grid) ----------
N = 1024
cell = N // GRID


def make_img(name, fn, nc):
    arr = np.zeros((N, N, 4), dtype=np.float32)
    arr[..., 3] = 1.0
    for i, k in enumerate(ORDER):
        col, rowB = i % GRID, (GRID - 1) - (i // GRID)
        arr[rowB * cell:(rowB + 1) * cell, col * cell:(col + 1) * cell, :3] = fn(k)
    im = bpy.data.images.new(name, N, N, alpha=False)
    im.colorspace_settings.name = 'sRGB' if nc else 'Non-Color'
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw = os.path.join(fin, 'atlas', name + '.png')
    im.file_format = 'PNG'
    im.save()
    return im


def srgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


im_c = make_img('HumanArsenal_Color', lambda k: srgb(PALETTE[k]), True)
im_m = make_img('HumanArsenal_Metalness', lambda k: [METAL[k]] * 3, False)
im_r = make_img('HumanArsenal_Roughness', lambda k: [ROUGH[k]] * 3, False)

mat_atlas = bpy.data.materials.new('HumanArsenal_Atlas')
mat_atlas.use_nodes = True
nt = mat_atlas.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for im, sock in ((im_c, 'Base Color'), (im_m, 'Metallic'), (im_r, 'Roughness')):
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = im
    t.interpolation = 'Closest'
    nt.links.new(t.outputs['Color'], bsdf.inputs[sock])
mat_glow = bpy.data.materials.new('HumanArsenal_Glow')
mat_glow.use_nodes = True
g = next(n for n in mat_glow.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
g.inputs['Base Color'].default_value = hexlin(PALETTE['cyan'])
g.inputs['Emission Color'].default_value = hexlin(PALETTE['cyan'])
g.inputs['Emission Strength'].default_value = 2.5
g.inputs['Roughness'].default_value = 0.2


def swatch_uv(name):
    i = ORDER.index(name)
    col, rowB = i % GRID, (GRID - 1) - (i // GRID)
    return ((col + 0.5) / GRID, (rowB + 0.5) / GRID)


def mat_key(ob):
    return ob.material_slots[0].material.name.replace('HM_', '')


def merged_mesh(name, objs):
    """Evaluate (bevel applied), merge into one bmesh, atlas UVs, mat idx 0 atlas / 1 glow, flat shading."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    for ob in objs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        start = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        key = mat_key(ob)
        u, v = swatch_uv(key)
        for f in bm.faces[start:]:
            f.material_index = 1 if key == 'cyan' else 0
            f.smooth = False
            for l in f.loops:
                l[uvl].uv = (u, v)
        bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    # remove_doubles keeps per-face uv/mat; fine (flat swatches)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_atlas)
    me.materials.append(mat_glow)
    return me


def tri_of_mesh(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def decimated(me, name, target_tris):
    base = tri_of_mesh(me)
    if base <= target_tris:
        return me.copy()
    ratio = target_tris / base
    for _ in range(12):
        ob = bpy.data.objects.new('_tmp', me)
        sc.collection.objects.link(ob)
        md = ob.modifiers.new('Dec', 'DECIMATE')
        md.decimate_type = 'COLLAPSE'
        md.ratio = ratio
        md.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        res = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob, do_unlink=True)
        t = tri_of_mesh(res)
        if t <= target_tris:
            res.name = name
            return res
        bpy.data.meshes.remove(res)
        ratio *= 0.92
    res = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())) if False else None
    raise RuntimeError('could not reach target for ' + name)


# hide all original geometry from rendering until processed
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = True
        o.hide_viewport = True

report = {}
wids = ['P01', 'SMG03', 'SG04', 'AR01', 'GL22', 'MR07', 'LMG12', 'RL09']
final_objs = {}


def look_at_cam(loc, tgt, ortho=None, lens=45):
    render_view(sc, None, loc, tgt, ortho, lens) if False else None


def shoot(path, loc, tgt, ortho=None, lens=45):
    render_view(sc, path, loc, tgt, ortho, lens)


for wid in wids:
    coll = bpy.data.collections[wid]
    meshes = [o for o in coll.objects if o.type == 'MESH']
    empties = [o for o in coll.objects if o.type == 'EMPTY']
    body = [o for o in meshes if '_MAG_' not in o.name]
    mags = [o for o in meshes if '_MAG_' in o.name]
    src_tris = tri_count(meshes)
    for o in meshes:
        o.hide_viewport = False
    bpy.context.view_layer.update()
    body_me = merged_mesh(wid + '_BodyMesh', body)
    mag_me = merged_mesh(wid + '_MagMesh', mags) if mags else None
    b0 = tri_of_mesh(body_me)
    m0 = tri_of_mesh(mag_me) if mag_me else 0
    for e in empties:
        base = e.name.split('.')[0]
        for pre in (wid + '_',):
            if base.startswith(pre):
                base = base[len(pre):]
        e.name = 'TMP_' + e.name
        e.name = wid + '_' + base
    root = next(e for e in empties if 'Weapon_Root' in e.name)
    lods = {}
    for li in range(3):
        tgt = BUD[wid][li] if li == 0 else min(BUD[wid][li], int((b0 + m0) * (0.5 if li == 1 else 0.2)))
        if li == 0:
            bme, mme = body_me, mag_me
        else:
            tot = b0 + m0
            tb = int(tgt * b0 / tot)
            tm = max(tgt - tb, 60) if mag_me else 0
            bme = decimated(body_me, '%s_Body_LOD%d' % (wid, li), tb)
            mme = decimated(mag_me, '%s_Mag_LOD%d' % (wid, li), tm) if mag_me else None
        bme.name = '%s_Body_LOD%d' % (wid, li)
        bo = bpy.data.objects.new(bme.name, bme)
        sc.collection.objects.link(bo)
        bo.parent = root
        objs = [bo]
        if mme:
            mme.name = '%s_Mag_LOD%d' % (wid, li)
            mo = bpy.data.objects.new(mme.name, mme)
            sc.collection.objects.link(mo)
            mo.parent = root
            objs.append(mo)
        lods[li] = objs
    for e in empties:
        if e is not root:
            e.parent = root
    # remove source parts
    for o in meshes:
        bpy.data.objects.remove(o, do_unlink=True)
    # counts
    rep = {'source_tris': src_tris, 'budget': BUD[wid], 'lod_tris': {}, 'lod_meshes': {}, 'materials': 2}
    for li in range(3):
        rep['lod_tris'][li] = tri_count(lods[li])
        rep['lod_meshes'][li] = len(lods[li])
        rep['lod_tris_ok'] = rep.get('lod_tris_ok', True) and rep['lod_tris'][li] <= BUD[wid][li]
    # bbox
    xs, ys, zs = [], [], []
    for o in lods[0]:
        for c in o.bound_box:
            xs.append(c[0]); ys.append(c[1]); zs.append(c[2])
    bb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
    rep['bbox'] = [round(v, 3) for v in bb]
    rep['length'] = round(bb[3] - bb[2], 2)
    report[wid] = rep
    final_objs[wid] = (root, lods, empties)
    # ---- export per LOD ----
    for li in range(3):
        for o in bpy.data.objects:
            o.select_set(False)
        sel = [root] + [e for e in empties if e is not root] + lods[li]
        # hide other LODs from selection export by selecting only these
        for o in sel:
            o.hide_viewport = False
            o.select_set(True)
        d = os.path.join(fin, 'export', wid)
        os.makedirs(d, exist_ok=True)
        # temporarily unparent other LODs' visibility not needed: use_selection exports selected only
        bpy.ops.export_scene.gltf(filepath=os.path.join(d, '%s_LOD%d.glb' % (wid, li)), export_format='GLB',
                                  use_selection=True, export_apply=False, export_yup=True)
        if li == 0:
            bpy.ops.export_scene.fbx(filepath=os.path.join(d, '%s_LOD0.fbx' % wid), use_selection=True,
                                     axis_forward='Y', axis_up='Z', path_mode='COPY', embed_textures=True,
                                     mesh_smooth_type='FACE')
    # ---- QA renders (LOD0 only visible) ----
    for li in range(3):
        for o in lods[li]:
            o.hide_render = (li != 0)
            o.hide_viewport = (li != 0)
    cx, cy, cz = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2, (bb[4] + bb[5]) / 2
    ctr = Vector((cx, cy, cz))
    L = max(bb[3] - bb[2], 1.2)
    ortho = L * 1.25 * 1.0
    R = os.path.join(fin, 'renders')
    shoot(os.path.join(R, wid + '_side_R.png'), ctr + Vector((16, 0, 0)), ctr, ortho=ortho)
    shoot(os.path.join(R, wid + '_side_L.png'), ctr + Vector((-16, 0, 0)), ctr, ortho=ortho)
    d = L * 1.5 + 1.5
    shoot(os.path.join(R, wid + '_34front.png'), ctr + Vector((0.55, 0.7, 0.35)).normalized() * d, ctr, lens=45)
    shoot(os.path.join(R, wid + '_34rear.png'), ctr + Vector((0.55, -0.7, 0.35)).normalized() * d, ctr, lens=45)
    # wireframe
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.type = 'SOLID'
    sc.display.shading.light = 'FLAT'
    sc.display.shading.color_type = 'SINGLE'
    sc.display.shading.single_color = (0.75, 0.85, 0.95)
    sc.display.shading.show_object_outline = False
    for o in lods[0]:
        wm = o.modifiers.new('WF', 'WIREFRAME')
        wm.thickness = 0.0035
        wm.use_replace = True
        wm.use_even_offset = False
    shoot(os.path.join(R, wid + '_wire.png'), ctr + Vector((16, 0, 0)), ctr, ortho=ortho)
    for o in lods[0]:
        o.modifiers.remove(o.modifiers['WF'])
    sc.render.engine = ENGINE
    # LOD comparison: stack vertically, solid
    for li in range(3):
        for o in lods[li]:
            o.hide_render = False
            o.hide_viewport = False
    sp = (bb[5] - bb[4]) + 0.25
    root_loc = root.location.copy()
    # offset via per-LOD parent-less shifting of mesh objects (root children) -> shift the objects' location
    for li in (1, 2):
        for o in lods[li]:
            o.location.z -= sp * li
    ctr2 = ctr + Vector((0, 0, -sp))
    shoot(os.path.join(R, wid + '_lods.png'), ctr2 + Vector((16, 0, 0)), ctr2, ortho=max(ortho, sp * 3.3 * 1.8))
    for li in (1, 2):
        for o in lods[li]:
            o.location.z += sp * li
    # hide everything of this weapon
    for li in range(3):
        for o in lods[li]:
            o.hide_render = True
            o.hide_viewport = True
    print('DONE', wid, rep['lod_tris'], rep['length'])

# ---- final blends: individual + lineup(LOD0) ----
for wid in wids:
    root, lods, empties = final_objs[wid]
    for o in lods[0]:
        o.hide_render = False
        o.hide_viewport = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(fin, 'arsenal_final_individual.blend'), copy=True)
SX, SZ = 3.5, 1.15
for wid in wids:
    root, lods, empties = final_objs[wid]
    col, row = ROWS[wid]
    root.location = (0, col * SX - 0.9, -row * SZ)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(fin, 'arsenal_final_lineup.blend'), copy=True)
sc.render.resolution_x, sc.render.resolution_y = 1800, 760
shoot(os.path.join(fin, 'renders', 'LINEUP_side.png'), (16, 4.5, -0.45), (0, 4.5, -0.45), ortho=14.0)
shoot(os.path.join(fin, 'renders', 'LINEUP_34.png'), (9, -9, 4.5), (0, 4.6, -0.5), lens=38)
json.dump(report, open(os.path.join(fin, 'final_report.json'), 'w'), indent=1)
print('FINAL', json.dumps({k: (v['lod_tris'], v['length']) for k, v in report.items()}))
