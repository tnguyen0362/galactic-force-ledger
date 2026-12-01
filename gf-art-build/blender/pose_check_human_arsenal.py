"""Offline hold/aim/reload contact + reach check on an R15 BLOCK PROXY (not the production rig).
blender -b --factory-startup --python pose_check_human_arsenal.py -- "<ABS out dir>"
Weapon-local Roblox (x,y,z) = Blender (x,z,-y); poses copied from game-mirror WeaponPose.luau.
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from human_arsenal_lib import hexlin, render_view, get_mat

out = sys.argv[sys.argv.index('--') + 1]
fin = os.path.join(out, 'final')
os.makedirs(os.path.join(fin, 'poses'), exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(fin, 'arsenal_final_individual.blend'))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 900, 600

PROF = {  # primary, support, magazine (Roblox weapon-local), twoHanded
    'AR01': ((0, -0.16, 0.12), (0, -0.08, -0.5), (0, -0.21, -0.38), True),
    'SMG03': ((0, -0.14, 0.05), (0, -0.1, -0.35), (0, -0.24, -0.28), True),
    'LMG12': ((0, -0.18, 0.05), (0, -0.14, -0.6), (0, -0.28, -0.15), True),
    'SG04': ((0, -0.15, 0.12), (0, -0.06, -0.45), (0, -0.15, -0.1), True),
    'MR07': ((0, -0.14, 0.08), (0, -0.06, -0.5), (0, -0.2, -0.28), True),
    'GL22': ((0, -0.16, 0.15), (0, -0.1, -0.45), (0, -0.04, -0.25), True),
    'RL09': ((0, -0.18, 0.12), (0, -0.08, -0.5), (0, -0.1, 0.05), True),
    'P01': ((0, -0.14, 0.08), (0, 0, 0), (0, -0.18, 0.08), False),
}


def cf(px, py, pz):
    return Matrix.Translation((px, py, pz))


def rx(a): return Matrix.Rotation(a, 4, 'X')
def ry(a): return Matrix.Rotation(a, 4, 'Y')
def rz(a): return Matrix.Rotation(a, 4, 'Z')


R = math.radians
POSES = {
    'ready': cf(0.39, 0.03, -0.61) @ ry(R(15)) @ rx(R(-10)),
    'aim': cf(0.27, 0.40, -0.55) @ ry(R(15)),
}


def reload_pose(wid):
    heavy = any(k in wid for k in ('LMG', 'GL', 'RL'))
    compact = any(k in wid for k in ('P0', 'SMG'))
    b = POSES['ready']
    if heavy:
        return b @ cf(0, -0.22, 0.08) @ rx(R(-40)) @ ry(R(14)) @ rz(R(-20))
    if compact:
        return b @ cf(0, -0.05, 0) @ rx(R(-18)) @ ry(R(7)) @ rz(R(-10))
    return b @ rx(R(-28)) @ ry(R(10)) @ rz(R(-15))


# Roblox (x,y,z) -> Blender (x,-z,y)
def r2b(v): return Vector((v[0], -v[2], v[1]))


SHOULDER_R = Vector((1.0, 0.85, 0.0))
SHOULDER_L = Vector((-1.0, 0.85, 0.0))
MAXREACH = 1.89


def bladed(p, sh, deg):
    """rotate shoulder about the torso vertical axis (waist yaw) by deg."""
    return (ry(R(deg)) @ sh.to_4d()).to_3d()


rep = {}
mesh_cache = {}
for wid in PROF:
    root = bpy.data.objects[wid + '_Weapon_Root']
    kids = [o for o in root.children_recursive if o.type == 'MESH' and o.name.endswith('LOD0')]
    pts = []
    magpts = []
    for o in kids:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            (magpts if '_Mag_' in o.name else pts).append(Vector((p.x, p.z, -p.y)))  # -> Roblox local
    prim, sup, mag, two = (Vector(x) if not isinstance(x, bool) else x for x in PROF[wid])

    def mind(p, cloud):
        return min((p - q).length for q in cloud) if cloud else None

    r = {'primary_to_geometry': round(mind(prim, pts), 3), 'support_to_geometry': round(mind(sup, pts), 3) if two else None}
    allp = pts + magpts
    r['magazine_to_mag_geometry'] = round(mind(mag, magpts), 3) if magpts else None
    r['poses'] = {}
    for pn in ('ready', 'aim', 'reload'):
        W = POSES[pn] if pn != 'reload' else reload_pose(wid)
        gp = (W @ prim.to_4d()).to_3d() if False else (W @ Vector((prim.x, prim.y, prim.z, 1))).to_3d()
        gs = (W @ Vector((sup.x, sup.y, sup.z, 1))).to_3d()
        dr = (gp - SHOULDER_R).length
        dl_plain = (gs - SHOULDER_L).length
        best = min(((gs - bladed(None, SHOULDER_L, d)).length, d) for d in (0, 25, -25))
        r['poses'][pn] = {'right_reach': round(dr, 2), 'left_reach_plain': round(dl_plain, 2) if two else None,
                          'left_reach_best_waist': [round(best[0], 2), best[1]] if two else None,
                          'right_ok': dr <= MAXREACH, 'left_ok': (best[0] <= MAXREACH) if two else None}
    r['grip_contact_ok'] = r['primary_to_geometry'] < 0.06 and (r['support_to_geometry'] is None or r['support_to_geometry'] < 0.08)
    rep[wid] = r

# ---------- block-proxy renders (hold + reload) ----------
mats = {}


def blockmat(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = hexlin(col)
    return m


mt = blockmat('proxy_body', '6E7A86')
mskin = blockmat('proxy_hand', 'E0A880')
coll = bpy.data.collections.new('PROXY')
sc.collection.children.link(coll)


def block(name, c, s, m):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts[:])
    bmesh.ops.translate(bm, vec=c, verts=bm.verts[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def limb(name, a, b, th, m):
    d = b - a
    ob = block(name, (0, 0, 0), (th, th, d.length), m)
    ob.location = (a + b) / 2
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return ob


for o in list(coll.objects):
    pass
# static proxy (Roblox->Blender coords): torso 2x2x1 (HRP center), head, legs
block('torso', r2b((0, 0.4, 0)), (2.0, 1.0, 2.0 * 0.5 + 0.0) if False else (2.0, 1.0, 2.0), mt)  # (x, y(depth), z(height)) in Blender
for ob in list(coll.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
block('torso', (0, 0, 0.4), (2.0, 1.0, 2.0), mt)
block('head', (0, 0, 1.9), (1.2, 1.2, 1.2), mskin)
block('legL', (-0.5, 0, -1.6), (0.9, 0.9, 2.2), mt)
block('legR', (0.5, 0, -1.6), (0.9, 0.9, 2.2), mt)
dynamic = []
for wid in PROF:
    for o in bpy.data.objects:
        if o.name.startswith(wid + '_') and o.type in ('MESH',):
            o.hide_render = True
            o.hide_viewport = True


def show(wid, vis):
    for o in bpy.data.objects:
        if o.name.startswith(wid + '_') and o.type == 'MESH':
            o.hide_render = not vis
            o.hide_viewport = not vis
    # LOD1/LOD2 stay hidden
    for o in bpy.data.objects:
        if o.name.startswith(wid + '_') and o.type == 'MESH' and not o.name.endswith('LOD0'):
            o.hide_render = True
            o.hide_viewport = True


for wid in PROF:
    prim, sup, mag, two = (Vector(x) if not isinstance(x, bool) else x for x in PROF[wid])
    rootobj = bpy.data.objects[wid + '_Weapon_Root']
    show(wid, True)
    for pn in ('ready', 'reload'):
        W = POSES[pn] if pn != 'reload' else reload_pose(wid)
        # Roblox world matrix W -> Blender world for root: conv = C @ W @ C^-1 with C mapping axes, then weapon local axis fix
        C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Roblox->Blender basis change
        Wb = C @ W @ C.inverted()
        # weapon local: Blender weapon-local (x,y,z) = Roblox local (x,-z,y) -> already same basis change
        rootobj.matrix_world = Wb
        bpy.context.view_layer.update()
        tmp = []
        gp = (W @ Vector((*prim, 1))).to_3d()
        hr = r2b(gp)
        tmp.append(block('handR', hr, (0.28, 0.28, 0.28), mskin))
        sh = r2b(SHOULDER_R)
        tmp.append(limb('armR', sh, hr, 0.32, mt))
        if two:
            gs = (W @ Vector((*sup, 1))).to_3d()
            hl = r2b(gs)
            tmp.append(block('handL', hl, (0.28, 0.28, 0.28), mskin))
            tmp.append(limb('armL', r2b(SHOULDER_L), hl, 0.32, mt))
        render_view(sc, os.path.join(fin, 'poses', '%s_%s.png' % (wid, pn)), (0.0, 0.0, 0.0) if False else (14, 0.9, 0.7), (0, 0.9, 0.7), ortho=5.4)
        for o in tmp:
            bpy.data.objects.remove(o, do_unlink=True)
    rootobj.matrix_world = Matrix.Identity(4)
    show(wid, False)

json.dump(rep, open(os.path.join(fin, 'pose_report.json'), 'w'), indent=1)
for w, r in rep.items():
    print('POSE', w, r['primary_to_geometry'], r['support_to_geometry'], r['magazine_to_mag_geometry'],
          {k: (v['right_reach'], v['left_reach_best_waist']) for k, v in r['poses'].items()})
