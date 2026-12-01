"""GF Kit_BK v2 — complete self-contained rebuild of the 103-piece modular library.

Importable module (survives between MCP calls via importlib.reload):

    import sys, importlib
    sys.path.insert(0, r"C:\\Users\\tnguy\\galactic-force\\tools\\art\\kit")
    import gfkit_v2 as K; importlib.reload(K)
    K.build_all()

Contracts preserved from v1 (bk_bake.py / install_bk.luau keep working):
  * module W 14.28 x T 1.4 x H 10 studs, fractions allowed
  * pivot = bottom-centre at the root EMPTY origin; variants match base footprints
  * root EMPTY named exactly the piece name, child meshes at loc 0 with verts in root space
  * materials only BK_Panel BK_Frame BK_Hazard BK_Navy BK_Glass BK_Soil BK_Glow BK_Cyan
  * glow/cyan parts stay separate objects -> installer makes them Neon
  * part names containing vent/grille/louvre receive the VENT atlas strip

v2 elevates geometry only. Every added element must earn its triangles with a structural,
defensive or industrial purpose: chamfered frames, recessed armour, engineered ribs, deep
window reveals, real louvre occlusion, footing pads, integrated hazard channels.
"""

import bpy
import bmesh
import math
from mathutils import Vector, Matrix, Euler

W, T, H = 14.28, 1.4, 10.0
COL = "BASEKIT"
PIECES = {}          # name -> (family, fn, note)
BUDGET = {}          # name -> (target_lo, target_hi) LOD0 triangles

FAM_ROWS = {"walls": 0, "damage": 1, "circulation": 2, "utility": 3,
            "defence": 4, "rubble": 5, "misc": 6}


def piece(family, name, note="", budget=(150, 450)):
    def deco(fn):
        PIECES[name] = (family, fn, note)
        BUDGET[name] = budget
        return fn
    return deco


def _col():
    return bpy.data.collections[COL]


# ---------------------------------------------------------------- base primitives
def box(root, name, m, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0),
                       (y0 + y1) / 2 + v.co.y * (y1 - y0),
                       (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(name, me)
    _col().objects.link(o)
    o.parent = root
    return o


def rbox(root, name, m, cx, cy, cz, sx, sy, sz, rx=0.0, ry=0.0, rz=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    R = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()
    for v in bm.verts:
        v.co = Vector((cx, cy, cz)) + R @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(name, me)
    _col().objects.link(o)
    o.parent = root
    return o


def cyl(root, name, m, cx, cy, z0, z1, r, axis="z", seg=12, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r,
                          radius2=(r if r2 is None else r2), depth=abs(z1 - z0))
    mid = (z0 + z1) / 2
    for v in bm.verts:
        p = v.co
        if axis == "z":
            v.co = Vector((cx + p.x, cy + p.y, mid + p.z))
        elif axis == "x":
            v.co = Vector((mid + p.z, cx + p.x, cy + p.y))
        else:
            v.co = Vector((cx + p.x, mid + p.z, cy + p.y))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(name, me)
    _col().objects.link(o)
    o.parent = root
    return o


def prism_z(root, name, m, pts, z0, z1):
    """Extrude a closed XY polygon along Z. One continuous body -> no seams at junctions."""
    n = len(pts)
    V = [(x, y, z0) for (x, y) in pts] + [(x, y, z1) for (x, y) in pts]
    F = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, n + j, n + i))
    return _obj_va(root, name, m, V, F)


def lpts(arm, t):
    """L footprint: arms along +X and +Y from the origin, thickness t, centred on the axes."""
    h = t / 2
    return [(-h, -h), (arm, -h), (arm, h), (h, h), (h, arm), (-h, arm)]


def _obj_va(root, name, m, verts, faces):
    bm = bmesh.new()
    bv = [bm.verts.new(v) for v in verts]
    bm.verts.ensure_lookup_table()
    for f in faces:
        try:
            bm.faces.new([bv[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(name, me)
    _col().objects.link(o)
    o.parent = root
    return o


# ---------------------------------------------------------------- v2 detail vocabulary
def _ring(hx, hy, ch):
    ch = max(0.01, min(ch, hx * 0.75, hy * 0.75))
    return [(hx - ch, -hy), (hx, -(hy - ch)), (hx, hy - ch), (hx - ch, hy),
            (-(hx - ch), hy), (-hx, hy - ch), (-hx, -(hy - ch)), (-(hx - ch), -hy)]


def cbox(root, name, m, x0, x1, y0, y1, z0, z1, ch=0.14, taper=0.0):
    """Chamfered prism. `taper` shrinks the top footprint (capping stones, plinth skirts)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = abs(x1 - x0) / 2, abs(y1 - y0) / 2
    lo = _ring(hx, hy, ch)
    t = max(0.0, min(taper, min(hx, hy) * 0.7))
    hi = _ring(max(hx - t, hx * 0.25), max(hy - t, hy * 0.25), max(ch - t * 0.6, ch * 0.3))
    V = [(cx + px, cy + py, z0) for (px, py) in lo] + [(cx + px, cy + py, z1) for (px, py) in hi]
    F = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]
    F.append(tuple(range(7, -1, -1)))
    F.append(tuple(range(8, 16)))
    return _obj_va(root, name, m, V, F)


def recess(root, name, m, cx, cz, w, h, yface, yback, depth=0.10, rim=0.16, side=1):
    """Sunken armour panel. 20 tris, but reads as a full depth layer."""
    w2, h2 = w / 2, h / 2
    ir = max(rim, 0.04)
    xa, xb, za, zb = cx - w2, cx + w2, cz - h2, cz + h2
    xi0, xi1, zi0, zi1 = xa + ir, xb - ir, za + ir, zb - ir
    yi = yface - side * depth
    V = [(xa, yface, za), (xb, yface, za), (xb, yface, zb), (xa, yface, zb),
         (xi0, yi, zi0), (xi1, yi, zi0), (xi1, yi, zi1), (xi0, yi, zi1),
         (xa, yback, za), (xb, yback, za), (xb, yback, zb), (xa, yback, zb)]
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
         (7, 6, 5, 4),
         (8, 9, 1, 0), (9, 10, 2, 1), (10, 11, 3, 2), (11, 8, 0, 3),
         (10, 9, 8, 11)]
    if side < 0:
        F = [tuple(reversed(f)) for f in F]
    return _obj_va(root, name, m, V, F)


def band(root, name, m, x0, x1, y0, y1, z0, z1, ch=0.06):
    return cbox(root, name, m, x0, x1, y0, y1, z0, z1, ch=ch)


def rib(root, name, m, x0, x1, y0, y1, z0, z1, lean=0.45):
    """Angled structural buttress."""
    dx = (x1 - x0) * 0.18
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0 + dx, y0, z1), (x1 - dx, y0, z1), (x1 - dx, y1, z1), (x0 + dx, y1, z1)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return _obj_va(root, name, m, V, F)


def pad(root, name, m, cx, cy, sx, sy, z0, z1, ch=0.10):
    return cbox(root, name, m, cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z0, z1, ch=ch)


def housing(root, name, m_frame, m_glass, cx, cz, w, h, yface, depth=0.36, rim=0.22):
    """Deep window reveal + proud bezel: the shadow line that kills flat facades."""
    w2, h2 = w / 2, h / 2
    xa, xb, za, zb = cx - w2, cx + w2, cz - h2, cz + h2
    yb = yface + depth if yface < 0 else yface - depth
    V = [(xa, yface, za), (xb, yface, za), (xb, yface, zb), (xa, yface, zb),
         (xa, yb, za), (xb, yb, za), (xb, yb, zb), (xa, yb, zb)]
    # open reveal tube: NO back cap, so the glazing behind it is actually visible
    F = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if yface > 0:
        F = [tuple(reversed(f)) for f in F]
    _obj_va(root, name + "_recess", m_frame, V, F)
    # pane sits just inside the mouth and nearly fills the opening, so glazing reads at distance
    gy = yb + (0.10 if yface < 0 else -0.10)
    box(root, name + "_glass", m_glass, xa + 0.08, xb - 0.08,
        min(gy, gy + 0.07), max(gy, gy + 0.07), za + 0.08, zb - 0.08)
    sgn = -1 if yface < 0 else 1
    yo = yface + sgn * 0.11
    for tag, (bx0, bx1, bz0, bz1) in {
        "sill": (xa - 0.14, xb + 0.14, za - 0.22, za + 0.02),
        "head": (xa - 0.14, xb + 0.14, zb - 0.02, zb + 0.20),
        "jl": (xa - 0.16, xa + 0.02, za, zb),
        "jr": (xb - 0.02, xb + 0.16, za, zb),
    }.items():
        cbox(root, "%s_%s" % (name, tag), m_frame, bx0, bx1,
             min(yface, yo), max(yface, yo), bz0, bz1, ch=0.05)


def louvres(root, name, m, cx, cz, w, h, yface, n=6, depth=0.30, pitch_deg=32):
    """Angled slats with genuine occlusion (occlusion = the point of a louvre)."""
    yb = yface + depth if yface < 0 else yface - depth
    ay = (yface + yb) / 2
    step = h / n
    for i in range(n):
        z = cz - h / 2 + step * (i + 0.5)
        rbox(root, "%s_slat%d" % (name, i), m, cx, ay, z, w - 0.10, depth * 1.30, 0.17,
             rx=(pitch_deg if yface < 0 else -pitch_deg))
    t = 0.16
    sgn = -1 if yface < 0 else 1
    yo = yface + sgn * 0.07
    for tag, (bx0, bx1, bz0, bz1) in {
        "bot": (cx - w / 2 - t, cx + w / 2 + t, cz - h / 2 - t, cz - h / 2),
        "top": (cx - w / 2 - t, cx + w / 2 + t, cz + h / 2, cz + h / 2 + t),
        "l": (cx - w / 2 - t, cx - w / 2, cz - h / 2, cz + h / 2),
        "r": (cx + w / 2, cx + w / 2 + t, cz - h / 2, cz + h / 2),
    }.items():
        cbox(root, "%s_%s" % (name, tag), m, bx0, bx1,
             min(yface, yo), max(yface, yo), bz0, bz1, ch=0.04)


def slit(root, name, m, x0, x1, yface, z0, z1, depth=0.06):
    yo = yface - (depth if yface < 0 else -depth)
    box(root, name, m, x0, x1, min(yface, yo), max(yface, yo), z0, z1)


# ---------------------------------------------------------------- damage vocabulary
def jag(root, name, m, x0, x1, y0, y1, z0, ztop, teeth=5, seed=1, drop=1.1):
    """Broken top edge: stepped fracture, not a clean cut."""
    rnd = _rng(seed)
    step = (x1 - x0) / teeth
    for i in range(teeth):
        hh = ztop - rnd() * drop
        if hh <= z0 + 0.15:
            continue
        box(root, "%s_t%d" % (name, i), m, x0 + i * step, x0 + (i + 1) * step + 0.01,
            y0, y1, z0, hh)


def _rng(seed):
    state = [seed & 0x7FFFFFFF or 1]

    def nxt():
        state[0] = (1103515245 * state[0] + 12345) & 0x7FFFFFFF
        return state[0] / 0x7FFFFFFF
    return nxt


def rubble(root, name, cx, cy, n=5, spread=2.5, base=0.0, seed=1, big=1.0):
    rnd = _rng(seed)
    for i in range(n):
        px = cx + (rnd() - 0.5) * spread
        py = cy + (rnd() - 0.5) * spread * 0.7
        s = (0.28 + rnd() * 0.62) * big
        hh = (0.18 + rnd() * 0.5) * big
        rbox(root, "%s_rb%d" % (name, i), "BK_Soil", px, py, base + hh / 2, s, s * 0.8, hh,
             rx=rnd() * 40 - 20, ry=rnd() * 40 - 20, rz=rnd() * 90)


def rebar(root, name, cx, cy, z, n=4, span=2.5, length=2.2, seed=7):
    rnd = _rng(seed)
    for i in range(n):
        px = cx + (rnd() - 0.5) * span
        py = cy + (rnd() - 0.5) * 0.4
        cyl(root, "%s_rbr%d" % (name, i), "BK_Frame", px, py, z, z + length * (0.5 + rnd() * 0.6),
            (0.05 + rnd() * 0.04), axis="z", seg=4)
