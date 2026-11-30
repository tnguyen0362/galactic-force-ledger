"""BMM v4 kit: oriented boxes/bars, extruded polygon plates, panel tiling, shot helper.
Built on bmm_lib. All geometry is plain bmesh (no booleans) so reruns are fast and deterministic."""
import sys
sys.path.insert(0, r"C:\Users\tnguy\galactic-force\gf-art-build\blender")
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import bmm_lib as L
from bmm_lib import _finish, _bevel

# extra palette: lighter layered armour so plates read against each other (reference is mid-grey sculpt)
L.PALETTE.update({
    "BMM_ArmorA": ((0.115, 0.122, 0.135), 0.55, 0.52, 0),
    "BMM_ArmorB": ((0.075, 0.08, 0.092), 0.6, 0.5, 0),
    "BMM_ArmorC": ((0.17, 0.175, 0.185), 0.5, 0.55, 0),
    "BMM_Dark":   ((0.012, 0.013, 0.016), 0.5, 0.6, 0),
})
V = Vector


def basis(a, b, up=(0, 1, 0)):
    """Local->world matrix whose z runs a->b. Local -y is the 'front' of a vertical bar. Returns (M, length)."""
    z = V(b) - V(a)
    ln = z.length
    z.normalize()
    x = V(up).cross(z)
    if x.length < 1e-4:
        x = V((1, 0, 0)).cross(z)
    x.normalize()
    y = z.cross(x).normalized()
    return Matrix((x, y, z)).transposed(), ln


def basis_zx(z, x):
    z = V(z).normalized(); x = V(x)
    x = (x - z * x.dot(z)).normalized()
    y = z.cross(x).normalized()
    return Matrix((x, y, z)).transposed()


def euler_basis(rx=0, ry=0, rz=0):
    return (Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X'))


def obox(name, c, s, M, mt, top=(1, 1), bot=(1, 1), shear=(0, 0), bevel=0.015):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        t = top if v.co.z > 0 else bot
        v.co.x *= t[0] * s[0]
        v.co.y *= t[1] * s[1]
        if v.co.z > 0:
            v.co.x += shear[0]; v.co.y += shear[1]
        v.co.z *= s[2]
    _bevel(bm, bevel, 1)
    for v in bm.verts:
        v.co = M @ v.co + V(c)
    return _finish(name, bm, mt)


class Bar:
    """Oriented box between a and b with cross-section w (local x) x d (local y)."""
    def __init__(self, name, a, b, w, d, mt, top=(1, 1), bot=(1, 1), bevel=0.02, up=(0, 1, 0), shear=(0, 0)):
        self.M, self.ln = basis(a, b, up)
        self.c = (V(a) + V(b)) / 2
        self.w, self.d, self.name = w, d, name
        self.obj = obox(name, self.c, (w, d, self.ln), self.M, mt, top, bot, shear, bevel)

    def pt(self, u=0, v=0, t=0):
        """World point: u along local x, v along local y, t along length (absolute, from centre)."""
        return self.c + self.M @ V((u, v, t))

    def add(self, name, u, v, t, size, mt, bevel=0.01, top=(1, 1), bot=(1, 1), rot=None):
        M = self.M if rot is None else self.M @ rot
        return obox(name, self.pt(u, v, t), size, M, mt, top, bot, (0, 0), bevel)

    def tile(self, prefix, face, rows, cols, mats, margin=0.05, gap=0.022, th=(0.02, 0.04), seed=1,
             vents=0.2, lights=0.0, u_rng=None, t_rng=None):
        """Cover one face with raised panel plates. face: '-y','+y','-x','+x'."""
        rnd = random.Random(seed)
        if face[1] == 'y':
            wu = self.w; nrm = V((0, -1 if face[0] == '-' else 1, 0)); half = self.d / 2
            ax_u = V((1, 0, 0))
        else:
            wu = self.d; nrm = V((-1 if face[0] == '-' else 1, 0, 0)); half = self.w / 2
            ax_u = V((0, 1, 0))
        u0, u1 = (-wu / 2 + margin, wu / 2 - margin) if u_rng is None else u_rng
        t0, t1 = (-self.ln / 2 + margin, self.ln / 2 - margin) if t_rng is None else t_rng
        cw = (u1 - u0) / cols; ch = (t1 - t0) / rows
        out = []
        for r in range(rows):
            for c in range(cols):
                th_ = rnd.uniform(*th)
                uu = u0 + (c + 0.5) * cw; tt = t0 + (r + 0.5) * ch
                sz_u = cw - gap; sz_t = ch - gap
                loc = ax_u * uu + nrm * (half + th_ / 2 - 0.004) + V((0, 0, tt))
                if face[1] == 'y':
                    size = (sz_u, th_, sz_t)
                else:
                    size = (th_, sz_u, sz_t)
                m = mats[(r + c + rnd.randint(0, 1)) % len(mats)]
                p = obox("%s_%d_%d" % (prefix, r, c), self.c + self.M @ loc, size, self.M, m, bevel=min(0.012, th_ * 0.5))
                out.append(p)
                if rnd.random() < vents and min(sz_u, sz_t) > 0.09:
                    # louvre slots
                    n = 3
                    for k in range(n):
                        zz = tt - sz_t * 0.25 + k * sz_t * 0.25
                        loc2 = ax_u * uu + nrm * (half + th_ + 0.002) + V((0, 0, zz))
                        sz2 = (sz_u * 0.6, 0.012, 0.018) if face[1] == 'y' else (0.012, sz_u * 0.6, 0.018)
                        obox("%s_v%d_%d_%d" % (prefix, r, c, k), self.c + self.M @ loc2, sz2, self.M, "BMM_Dark", bevel=0.003)
                elif rnd.random() < lights and min(sz_u, sz_t) > 0.08:
                    loc2 = ax_u * uu + nrm * (half + th_ + 0.003) + V((0, 0, tt))
                    sz2 = (0.05, 0.012, 0.02) if face[1] == 'y' else (0.012, 0.05, 0.02)
                    obox("%s_l%d_%d" % (prefix, r, c), self.c + self.M @ loc2, sz2, self.M, "BMM_Orange", bevel=0.003)
        return out


def cylv(name, a, b, r1, r2=None, mt="BMM_Gunmetal", segs=14, bevel=0.0, caps=True):
    """Cylinder/cone from point a to point b."""
    M, ln = basis(a, b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r1,
                          radius2=(r1 if r2 is None else r2), depth=ln)
    _bevel(bm, bevel, 1)
    c = (V(a) + V(b)) / 2
    for v in bm.verts:
        v.co = M @ v.co + c
    return _finish(name, bm, mt, False)


def prism(name, pts, thick, M, c, mt, bevel=0.012, scale_top=1.0):
    """Extrude 2D polygon (CCW local xy) +-thick/2 along local z, then place with basis M at centre c."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, -thick / 2)) for x, y in pts]
    hi = [bm.verts.new((x * scale_top, y * scale_top, thick / 2)) for x, y in pts]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    n = len(pts)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _bevel(bm, bevel, 1)
    for v in bm.verts:
        v.co = M @ v.co + V(c)
    return _finish(name, bm, mt)


def mirror(objs, a="_L", b="_R"):
    return L.mirror_x(objs, a, b)


def new_objs_since(n_before):
    return list(L.collection().objects)[n_before:]


def count():
    return len(L.collection().objects), sum(len(o.data.polygons) for o in L.collection().objects if o.type == "MESH")


# ---------------- render helper ----------------
def setup_world_and_lights():
    sc = bpy.context.scene
    for n in [o.name for o in bpy.data.objects if o.name.startswith("BMMSHOT_")]:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    w = bpy.data.worlds.get("BMM_World") or bpy.data.worlds.new("BMM_World")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.02, 0.022, 0.028, 1); bg.inputs["Strength"].default_value = 1.0
    sc.world = w

    def lamp(nm, loc, energy, size, rgb):
        d = bpy.data.lights.new(nm, 'AREA'); d.energy = energy; d.size = size; d.color = rgb
        o = bpy.data.objects.new(nm, d); bpy.context.scene.collection.objects.link(o)
        o.location = loc
        direction = V((0, 0, 3)) - V(loc)
        o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    lamp("BMMSHOT_key", (4, -6, 7), 2200, 5, (1, 0.95, 0.88))
    lamp("BMMSHOT_fill", (-6, -4, 3), 800, 6, (0.7, 0.8, 1))
    lamp("BMMSHOT_rim", (0, 6, 6), 1400, 4, (1, 0.75, 0.55))


def shot(path, loc, target=(0, 0, 2.7), lens=50, res=(900, 900), name="BMMSHOT_cam"):
    sc = bpy.context.scene
    cam = bpy.data.objects.get(name)
    if cam is None:
        cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd)
        bpy.context.scene.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = loc
    cam.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    sc.render.image_settings.file_format = 'PNG'
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            sc.render.engine = eng; break
        except TypeError:
            pass
    bpy.ops.render.render(write_still=True)
    return path
