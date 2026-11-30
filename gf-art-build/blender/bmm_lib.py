"""Bastion Missile Mech (BMM) - modeling toolkit. Idempotent: bmm_* scripts rebuild collection BMM_MECH.
Mech faces -Y, stands on z=0, ~5.5 m tall. mech R = -X, mech L = +X (matches old BOSS_FINAL layout)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

COL = "BMM_MECH"

PALETTE = {  # name: (rgb, metallic, roughness, emission_strength)
    "BMM_Navy":      ((0.028, 0.040, 0.062), 0.65, 0.5, 0),
    "BMM_Frame":     ((0.13, 0.14, 0.15), 0.7, 0.5, 0),
    "BMM_Gunmetal":  ((0.032, 0.034, 0.04), 0.85, 0.45, 0),
    "BMM_Silver":    ((0.14, 0.145, 0.155), 0.9, 0.38, 0),
    "BMM_Ribbed":    ((0.015, 0.016, 0.018), 0.3, 0.8, 0),
    "BMM_BoreBlack": ((0.006, 0.006, 0.008), 0.3, 0.7, 0),
    "BMM_Brass":     ((0.30, 0.19, 0.05), 0.95, 0.35, 0),
    "BMM_Orange":    ((1.0, 0.3, 0.04), 0.0, 0.4, 3.0),
    "BMM_Red":       ((1.0, 0.03, 0.02), 0.0, 0.4, 5.0),
    "BMM_Amber":     ((1.0, 0.55, 0.08), 0.0, 0.2, 1.8),
    "BMM_Hazard":    ((0.32, 0.33, 0.32), 0.3, 0.6, 0),
}


def mat(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    rgb, metal, rough, em = PALETTE[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if em:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*rgb, 1)
                break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = em
    if not em:
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = 9.0; no.inputs["Detail"].default_value = 8.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.75
        cr.color_ramp.elements[0].color = (0.55, 0.55, 0.55, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 1.0
        mx.inputs[6].default_value = (*rgb, 1)
        nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
        nt.links.new(no.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs["To Min"].default_value = max(0.05, rough - 0.12); rr.inputs["To Max"].default_value = min(1.0, rough + 0.22)
        nt.links.new(no.outputs["Fac"], rr.inputs["Value"])
        nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    m.diffuse_color = (*rgb, 1)
    return m


def collection(reset=False):
    c = bpy.data.collections.get(COL)
    if c and reset:
        for o in list(c.objects):
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
    if not c:
        c = bpy.data.collections.new(COL)
        bpy.context.scene.collection.children.link(c)
    return c


def _finish(name, bm, material, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(material))
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    collection().objects.link(o)
    return o


def _bevel(bm, off, seg=1):
    seg = 1  # faceted hard-surface look: single chamfer
    if off > 0:
        bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], offset=off,
                        segments=seg, affect='EDGES', profile=0.5)


def box(name, c, s, mt="BMM_Navy", top=(1, 1), bot=(1, 1), shear=(0, 0), bevel=0.015, seg=1, rot=None):
    """Chamfered box. c centre, s full size xyz. top/bot: xy scale of top/bottom face. shear: xy shift of top face."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        t = top if v.co.z > 0 else bot
        v.co.x *= t[0]
        v.co.y *= t[1]
        if v.co.z > 0:
            v.co.x += shear[0] / s[0]
            v.co.y += shear[1] / s[1]
        v.co.x *= s[0]; v.co.y *= s[1]; v.co.z *= s[2]
    _bevel(bm, bevel, seg)
    if rot:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rot[0], 3, rot[1]))
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(c))
    return _finish(name, bm, mt)


def cyl(name, c, r, length, axis="Z", mt="BMM_Gunmetal", segs=16, r2=None, bevel=0.0, smooth=False, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r,
                          radius2=(r if r2 is None else r2), depth=length)
    _bevel(bm, bevel, 1)
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(c))
    return _finish(name, bm, mt, smooth)


def sphere(name, c, r, mt="BMM_Gunmetal", seg=12, sx=1, sy=1, sz=1):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=r)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(c))
    return _finish(name, bm, mt, True)


def tube_path(name, pts, r, mt="BMM_Ribbed", segs=8):
    """Swept tube along polyline pts (hoses/cables)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        if i == 0:
            d = pts[1] - p
        elif i == len(pts) - 1:
            d = p - pts[i - 1]
        else:
            d = pts[i + 1] - pts[i - 1]
        d.normalize()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        a = d.cross(up).normalized(); b = d.cross(a).normalized()
        ring = []
        for k in range(segs):
            t = 2 * math.pi * k / segs
            ring.append(bm.verts.new(p + (a * math.cos(t) + b * math.sin(t)) * r))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return _finish(name, bm, mt, True)


def mirror_x(objs, suffix_from="_L", suffix_to="_R"):
    """Return mirrored copies (x -> -x) with flipped normals fixed."""
    out = []
    for o in objs:
        me = o.data.copy()
        n = o.name.replace(suffix_from, suffix_to) if suffix_from in o.name else o.name + "_mir"
        bm = bmesh.new(); bm.from_mesh(me)
        for v in bm.verts:
            v.co.x = -v.co.x
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(me); bm.free()
        c = bpy.data.objects.new(n, me)
        collection().objects.link(c)
        out.append(c)
    return out


def rivets(prefix, pts, mt="BMM_Silver", r=0.017, h=0.014, axis="Y"):
    """Row of small fastener heads. pts: list of (x,y,z)."""
    out = []
    for i, p in enumerate(pts):
        out.append(cyl("%s_%d" % (prefix, i), p, r, h, axis, mt, 6))
    return out


def xbrace(name, c, w, h, mt="BMM_Gunmetal", t=0.016, depth=0.012, plane="X"):
    """Raised X brace panel marking like the reference pods. plane: face normal axis."""
    ang = math.atan2(h, w)
    ln = math.hypot(w, h)
    o = []
    for k, sgn in enumerate((1, -1)):
        if plane == "X":
            o.append(box("%s_%d" % (name, k), c, (depth, ln, t), mt, bevel=0.003, rot=(sgn * ang, 'X')))
        else:
            o.append(box("%s_%d" % (name, k), c, (ln, depth, t), mt, bevel=0.003, rot=(sgn * ang, 'Y')))
    return o
