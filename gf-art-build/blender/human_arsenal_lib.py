"""Shared helpers for the Galactic Force HUMAN arsenal (graphite/navy/steel/ceramic/cyan).
Blender axes: +Y forward (muzzle), +Z up, X lateral. 1 BU = 1 stud. Weapon origin = Roblox Grip part.
"""
import bpy, bmesh, math, json, os
from mathutils import Matrix, Vector


def s2l(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexlin(h):
    h = h.lstrip('#')
    return tuple(s2l(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


PALETTE = {
    'graphite': '252D35', 'navy': '3B4D60', 'steel': '83909B', 'ceramic': 'D8DCD9',
    'cyan': '58C8F0', 'gold': 'C9A24A', 'polymer': '14181D',
}
ROUGH = {'graphite': 0.55, 'navy': 0.5, 'steel': 0.38, 'ceramic': 0.45, 'cyan': 0.2, 'gold': 0.4, 'polymer': 0.75}
METAL = {'graphite': 0.6, 'navy': 0.4, 'steel': 0.85, 'ceramic': 0.0, 'cyan': 0.0, 'gold': 0.7, 'polymer': 0.0}


def get_mat(name):
    mn = 'HM_' + name
    m = bpy.data.materials.get(mn)
    if m:
        return m
    m = bpy.data.materials.new(mn)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = hexlin(PALETTE[name])
    b.inputs['Roughness'].default_value = ROUGH[name]
    b.inputs['Metallic'].default_value = METAL[name]
    if name == 'cyan':
        b.inputs['Emission Color'].default_value = hexlin(PALETTE['cyan'])
        b.inputs['Emission Strength'].default_value = 2.5
    return m


def _finish(name, bm, mat, coll, bevel=0.0, angle=35):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(get_mat(mat))
    if bevel > 0:
        md = ob.modifiers.new('Bevel', 'BEVEL')
        md.width = bevel
        md.segments = 1
        md.limit_method = 'ANGLE'
        md.angle_limit = math.radians(angle)
    return ob


def slab(name, pts, xa, xb, mat, coll, xa2=None, xb2=None, bevel=0.0):
    """Extrude a (y,z) side profile across X. (xa,xb) at min y, (xa2,xb2) at max y (taper)."""
    xa2 = xa if xa2 is None else xa2
    xb2 = xb if xb2 is None else xb2
    ys = [p[0] for p in pts]
    y0, y1 = min(ys), max(ys)
    bm = bmesh.new()
    vl, vr = [], []
    for y, z in pts:
        t = (y - y0) / (y1 - y0) if y1 > y0 else 0
        vl.append(bm.verts.new((xa + (xa2 - xa) * t, y, z)))
        vr.append(bm.verts.new((xb + (xb2 - xb) * t, y, z)))
    bm.faces.new(vl)
    bm.faces.new(list(reversed(vr)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vl[i], vl[j], vr[j], vr[i]))
    return _finish(name, bm, mat, coll, bevel)


def tube(name, y0, y1, r0, r1, mat, coll, x=0.0, z=0.0, seg=8, bevel=0.0):
    """Cone/cylinder along +Y from y0 (radius r0) to y1 (radius r1)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=(y1 - y0))
    m = Matrix.Translation((x, (y0 + y1) / 2, z)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts[:])
    return _finish(name, bm, mat, coll, bevel)


def box(name, cx, cy, cz, sx, sy, sz, mat, coll, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts[:])
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts[:])
    return _finish(name, bm, mat, coll, bevel)


def tri_count(obs):
    dg = bpy.context.evaluated_depsgraph_get()
    total = 0
    for ob in obs:
        if ob.type != 'MESH':
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        total += len(me.loop_triangles)
        ev.to_mesh_clear()
    return total


def setup_scene(out_png_size=(900, 520)):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES'):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y = out_png_size
    sc.render.film_transparent = False
    w = bpy.data.worlds.new('W') if not sc.world else sc.world
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.10, 0.115, 0.13, 1)
    bg.inputs['Strength'].default_value = 1.0
    try:
        sc.view_settings.view_transform = 'Standard'
    except Exception:
        pass
    for nm, loc, e, col in (('Key', (3, -3, 4), 3.0, (1, 0.96, 0.9)), ('Fill', (-4, -2, 1.5), 1.2, (0.7, 0.8, 1.0)),
                            ('Rim', (-2, 4, 3), 2.0, (0.8, 0.9, 1.0))):
        ld = bpy.data.lights.new(nm, 'SUN')
        ld.energy = e
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0.5, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return sc


def render_view(sc, path, loc, target=(0, 0.48, 0), ortho=None, lens=60):
    cam = bpy.data.objects.get('RC')
    if not cam:
        cd = bpy.data.cameras.new('RC')
        cam = bpy.data.objects.new('RC', cd)
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = loc
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def tubex(name, x0, x1, r0, r1, y, z, mat, coll, seg=12, bevel=0.0):
    """Cone/cylinder along X (for drums)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=(x1 - x0))
    m = Matrix.Translation(((x0 + x1) / 2, y, z)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts[:])
    return _finish(name, bm, mat, coll, bevel)


def rail(coll, y0, y1, z, hw=0.034, pitch=0.11, h=0.015, mat='graphite'):
    pts = [(y0, z), (y0, z + 0.03)]
    y = y0
    while y + pitch < y1:
        pts += [(y + 0.02, z + 0.03), (y + 0.02, z + 0.03 + h), (y + 0.02 + pitch * 0.45, z + 0.03 + h), (y + 0.02 + pitch * 0.45, z + 0.03)]
        y += pitch
    pts += [(y1, z + 0.03), (y1, z)]
    return slab('Rail', pts, -hw, hw, mat, coll)


def markers(coll, grip, sup, mag, muzzle, eject):
    for nm, loc in (('Weapon_Root', (0, 0, 0)), ('Grip_Primary', grip), ('Grip_Secondary', sup), ('Magazine_Grip', mag),
                    ('Muzzle_Attachment', muzzle), ('Ejection_Effect_Attachment', eject)):
        e = bpy.data.objects.new(nm, None)
        e.empty_display_size = 0.04
        coll.objects.link(e)
        e.location = loc


def ribs(coll, n, z0, dz, ya, yb, lean, hw, name='MagRib', mat='polymer'):
    out = []
    for k in range(n):
        z = z0 - k * dz
        d = (z0 - z) * lean
        out.append(slab('%s%d' % (name, k), [(ya + d, z), (ya + d, z - 0.016), (yb + d, z - 0.016), (yb + d, z)], -hw, hw, mat, coll))
    return out
