"""BASEKIT v2 — artistic elevation layer. Runs INSIDE Blender, exec AFTER bk_pieces_v1.py.

    exec(open(r"C:\\Users\\tnguy\\galactic-force\\tools\\art\\kit\\bk_pieces_v1.py").read())
    exec(open(r"C:\\Users\\tnguy\\galactic-force\\tools\\art\\kit\\bk_pieces_v1b.py").read())
    exec(open(r"C:\\Users\\tnguy\\galactic-force\\tools\\art\\kit\\bk_pieces_v2.py").read())
    build_family("walls")

v2 OVERRIDES PIECES entries by name, so any piece not yet re-authored keeps its v1 geometry.
Contracts are untouched: same names, same footprints, same bottom-centre pivots, same
root-EMPTY + child-mesh structure, same BK_* material vocabulary, same glow-part separation.

Design vocabulary (each primitive exists to create a specific light-catching or depth cue):
  cbox     chamfered/tapered prism  -> structural frames read as machined, catch a highlight
  recess   sunken panel field       -> depth hierarchy, the single biggest "not a box" cue
  rib      angled buttress          -> engineered support, strong diagonal in silhouette
  housing  deep window reveal       -> shadow line + sill + head, kills the flat-facade look
  louvres  angled slat bank         -> ventilation with real occlusion
  band     inset trim groove        -> separates storeys, hides seams, hosts hazard strips
  pad      footing block            -> load-bearing connection to ground
  slit     narrow inset light/hazard channel
"""

import math

# ---------------------------------------------------------------- generic mesh builder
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


def _ring(hx, hy, ch):
    """Octagonal footprint, chamfer ch on the four vertical corners."""
    ch = min(ch, hx * 0.75, hy * 0.75)
    return [(hx - ch, -hy), (hx, -(hy - ch)), (hx, hy - ch), (hx - ch, hy),
            (-(hx - ch), hy), (-hx, hy - ch), (-hx, -(hy - ch)), (-(hx - ch), -hy)]


def cbox(root, name, m, x0, x1, y0, y1, z0, z1, ch=0.14, taper=0.0):
    """Chamfered prism. taper shrinks the TOP footprint (capping stones, plinth skirts)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    lo = _ring(hx, hy, ch)
    t = max(0.0, min(taper, min(hx, hy) * 0.7))
    hi = _ring(max(hx - t, hx * 0.25), max(hy - t, hy * 0.25), max(ch - t * 0.6, ch * 0.35))
    V = [(cx + px, cy + py, z0) for (px, py) in lo] + [(cx + px, cy + py, z1) for (px, py) in hi]
    F = []
    for i in range(8):
        j = (i + 1) % 8
        F.append((i, j, 8 + j, 8 + i))
    F.append(tuple(range(7, -1, -1)))
    F.append(tuple(range(8, 16)))
    return _obj_va(root, name, m, V, F)


def recess(root, name, m, cx, cz, w, h, yface, yback, depth=0.10, rim=0.16, side=1):
    """Sunken armour panel on a slab face. yface = outer face plane, yback = slab back.
    side=+1 sinks toward -Y (front face at low Y), side=-1 toward +Y."""
    w2, h2 = w / 2, h / 2
    ir = max(rim, 0.04)
    xa, xb = cx - w2, cx + w2
    za, zb = cz - h2, cz + h2
    xi0, xi1 = xa + ir, xb - ir
    zi0, zi1 = za + ir, zb - ir
    yf = yface
    yi = yface - side * depth
    V = [(xa, yf, za), (xb, yf, za), (xb, yf, zb), (xa, yf, zb),
         (xi0, yi, zi0), (xi1, yi, zi0), (xi1, yi, zi1), (xi0, yi, zi1),
         (xa, yback, za), (xb, yback, za), (xb, yback, zb), (xa, yback, zb)]
    o = (0, 1, 2, 3)
    i_ = (4, 5, 6, 7)
    b_ = (8, 9, 10, 11)
    F = [
        (o[0], o[1], i_[1], i_[0]),   # bottom rim
        (o[1], o[2], i_[2], i_[1]),   # right rim
        (o[2], o[3], i_[3], i_[2]),   # top rim
        (o[3], o[0], i_[0], i_[3]),   # left rim
        (i_[3], i_[2], i_[1], i_[0]),  # recessed back plane
        (b_[0], b_[1], o[1], o[0]),   # slab sides
        (b_[1], b_[2], o[2], o[1]),
        (b_[2], b_[3], o[3], o[2]),
        (b_[3], b_[0], o[0], o[3]),
        (b_[2], b_[1], b_[0], b_[3]),  # slab back
    ]
    if side < 0:
        F = [tuple(reversed(f)) for f in F]
    return _obj_va(root, name, m, V, F)


def band(root, name, m, x0, x1, y0, y1, z0, z1, ch=0.06):
    """Inset trim groove / storey separator."""
    return cbox(root, name, m, x0, x1, y0, y1, z0, z1, ch=ch)


def rib(root, name, m, x0, x1, y0, y1, z0, z1, lean=0.45):
    """Angled structural buttress: footprint at base, leaning inward toward the wall at top."""
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0 + lean * 0.35, y0 + (y1 - y0) * lean, z1), (x1 - lean * 0.35, y0 + (y1 - y0) * lean, z1),
         (x1 - lean * 0.35, y1, z1), (x0 + lean * 0.35, y1, z1)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return _obj_va(root, name, m, V, F)


def pad(root, name, m, cx, cy, sx, sy, z0, z1, ch=0.10):
    """Footing / bolt pad."""
    return cbox(root, name, m, cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z0, z1, ch=ch)


def housing(root, name, m_frame, m_glass, cx, cz, w, h, yface, depth=0.36, rim=0.22, sill=True):
    """Deep window reveal: frame ring sunk into the wall + glass plane + protruding sill/head."""
    w2, h2 = w / 2, h / 2
    xa, xb, za, zb = cx - w2, cx + w2, cz - h2, cz + h2
    yb = yface + depth if yface < 0 else yface - depth
    # reveal ring (4 quads) from face to glass plane
    V = [(xa, yface, za), (xb, yface, za), (xb, yface, zb), (xa, yface, zb),
         (xa, yb, za), (xb, yb, za), (xb, yb, zb), (xa, yb, zb)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if yface > 0:
        F = [tuple(reversed(f)) for f in F]
    _obj_va(root, name + "_reveal", m_frame, V, F)
    # glass pane slightly behind the reveal mouth
    gy = yb + (0.04 if yface < 0 else -0.04)
    gx0, gx1 = xa + rim * 0.45, xb - rim * 0.45
    gz0, gz1 = za + rim * 0.45, zb - rim * 0.45
    box(root, name + "_glass", m_glass, gx0, gx1, min(gy, gy + 0.05), max(gy, gy + 0.05), gz0, gz1)
    # outer bezel: proud frame around the opening
    o = 0.10
    for tag, (bx0, bx1, bz0, bz1) in {
        "sill": (xa - o, xb + o, za - 0.20, za + 0.02),
        "head": (xa - o, xb + o, zb - 0.02, zb + 0.18),
        "jambL": (xa - 0.16, xa + 0.02, za, zb),
        "jambR": (xb - 0.02, xb + 0.16, za, zb),
    }.items():
        yo = yface - (0.10 if yface < 0 else -0.10)
        cbox(root, name + "_" + tag, m_frame, bx0, bx1, min(yface, yo), max(yface, yo), bz0, bz1, ch=0.05)


def louvres(root, name, m, cx, cz, w, h, yface, n=6, depth=0.30, pitch_deg=32):
    """Angled ventilation slats with real occlusion, plus a surrounding frame."""
    yb = yface + depth if yface < 0 else yface - depth
    step = h / n
    for i in range(n):
        z = cz - h / 2 + step * (i + 0.5)
        # slat as a thin rotated plate
        ay = (yface + yb) / 2
        rbox(root, "%s_slat%d" % (name, i), m, cx, ay, z, w - 0.10, depth * 1.05, 0.11, rx=pitch_deg if yface < 0 else -pitch_deg)
    # frame
    t = 0.16
    yo = yface - (0.06 if yface < 0 else -0.06)
    for tag, (bx0, bx1, bz0, bz1) in {
        "bot": (cx - w / 2 - t, cx + w / 2 + t, cz - h / 2 - t, cz - h / 2),
        "top": (cx - w / 2 - t, cx + w / 2 + t, cz + h / 2, cz + h / 2 + t),
        "l": (cx - w / 2 - t, cx - w / 2, cz - h / 2, cz + h / 2),
        "r": (cx + w / 2, cx + w / 2 + t, cz - h / 2, cz + h / 2),
    }.items():
        cbox(root, "%s_%s" % (name, tag), m, bx0, bx1, min(yface, yo), max(yface, yo), bz0, bz1, ch=0.04)


def slit(root, name, m, x0, x1, yface, z0, z1, depth=0.06):
    """Narrow inset channel for hazard or light strips (integrated, never a flat slab)."""
    yo = yface - (depth if yface < 0 else -depth)
    box(root, name, m, x0, x1, min(yface, yo), max(yface, yo), z0, z1)


# ---------------------------------------------------------------- wall chassis
def wall_chassis(r, p, w=W, h=H, t=T, bays=3, bay_z0=1.45, bay_z1=None, recess_depth=0.11,
                 post_w=1.15, cap_h=0.75, hazard=True, glow=True, back_detail=True,
                 footing=True, cap=True, posts=True):
    """The shared quality baseline every wall piece sits on.

    Layer stack (front to back): hazard groove -> foundation skirt -> proud end posts ->
    recessed armour bays -> storey band -> capping stone -> glow channel.
    """
    t2 = t / 2
    bay_z1 = bay_z1 if bay_z1 is not None else h - cap_h - 0.35
    # --- foundation: skirt + footing pads (load-bearing read)
    if footing:
        cbox(r, p + "_skirt", "BK_Soil", -w / 2 - 0.18, w / 2 + 0.18, -t2 - 0.10, t2 + 0.10, 0, 1.32,
             ch=0.16, taper=0.10)
        for s in (-1, 1):
            pad(r, p + "_foot%d" % s, "BK_Soil", s * (w / 2 - 0.85), 0, 1.5, t + 0.52, 0, 1.62, ch=0.12)
    zc = 1.32 if footing else 0.0
    # --- structural core (thinner than the plates so armour stands proud)
    box(r, p + "_core", "BK_Frame", -w / 2 + 0.24, w / 2 - 0.24, -t2 + 0.16, t2 - 0.16, zc, h - cap_h)
    # --- proud end posts with chamfer: catch-light edges, real vertical hierarchy
    if posts:
        for s, tag in ((-1, "l"), (1, "r")):
            cbox(r, p + "_post" + tag, "BK_Frame", s * w / 2, s * (w / 2 - post_w), -t2 - 0.06, t2 + 0.06,
                 zc, h - 0.10, ch=0.13, taper=0.05)
            # post collar detail
            cbox(r, p + "_collar" + tag, "BK_Panel", s * w / 2, s * (w / 2 - post_w - 0.10),
                 -t2 - 0.11, t2 + 0.11, h - cap_h - 0.62, h - cap_h - 0.30, ch=0.05)
    # --- armour bays: recessed panels front and back, aligned to a real grid
    inner = w - (2 * post_w + 0.5 if posts else 0.5)
    bays = max(1, bays)
    seg = inner / bays
    x0 = -inner / 2
    bz0, bz1 = bay_z0, bay_z1
    bh = bz1 - bz0
    for i in range(bays):
        cx = x0 + seg * (i + 0.5)
        bw = seg - 0.16
        if bh > 0.5:
            recess(r, p + "_bay%d" % i, "BK_Panel", cx, (bz0 + bz1) / 2, bw, bh, -t2 - 0.06, -t2 + 0.16,
                   depth=recess_depth, rim=0.17, side=1)
            if back_detail:
                recess(r, p + "_bayb%d" % i, "BK_Panel", cx, (bz0 + bz1) / 2, bw, bh, t2 + 0.06, t2 - 0.16,
                       depth=recess_depth, rim=0.17, side=-1)
    # --- vertical seam pilasters between bays (structure, not decoration)
    for i in range(bays - 1):
        sx = x0 + seg * (i + 1)
        cbox(r, p + "_seam%d" % i, "BK_Frame", sx - 0.09, sx + 0.09, -t2 - 0.07, t2 + 0.07,
             zc + 0.10, bay_z1 + 0.10, ch=0.035)
    # --- storey band separating wall from cap
    band(r, p + "_band", "BK_Frame", -w / 2, w / 2, -t2 - 0.09, t2 + 0.09, h - cap_h - 0.30, h - cap_h, ch=0.05)
    # --- capping stone: overhangs and tapers -> strong top silhouette
    if cap:
        cbox(r, p + "_cap", "BK_Frame", -w / 2 - 0.06, w / 2 + 0.06, -t2 - 0.14, t2 + 0.14,
             h - cap_h, h, ch=0.12, taper=0.16)
        # drip lip under the cap overhang
        band(r, p + "_drip", "BK_Navy", -w / 2 - 0.02, w / 2 + 0.02, -t2 - 0.16, t2 + 0.16,
             h - cap_h - 0.11, h - cap_h - 0.02, ch=0.02)
    # --- hazard: narrow integrated channel in the skirt groove, both faces
    if hazard:
        for s in (-1, 1):
            yf = s * (t2 + 0.10)
            slit(r, p + "_hz%d" % s, "BK_Hazard", -w / 2 + 1.35, w / 2 - 1.35, yf, 0.52, 0.86, depth=0.05)
    # --- glow channel set under the storey band
    if glow:
        for s in (-1, 1):
            yf = s * (t2 + 0.09)
            slit(r, p + "_gl%d" % s, "BK_Glow", -w / 2 + 1.9, w / 2 - 1.9, yf,
                 h - cap_h - 0.25, h - cap_h - 0.15, depth=0.04)
    return zc, bay_z0, bay_z1


def door_opening(r, p, cx, w, z0, z1, yface, t=T, frame_w=0.30):
    """Armoured man-door: jamb posts, head beam, threshold plate, inset leaf."""
    t2 = t / 2
    for s in (-1, 1):
        xa = cx + s * w / 2
        cbox(r, "%s_jamb%d" % (p, s), "BK_Frame", xa, xa + s * frame_w, -t2 - 0.10, t2 + 0.10, z0, z1 + frame_w, ch=0.06)
    cbox(r, p + "_head", "BK_Frame", cx - w / 2 - frame_w, cx + w / 2 + frame_w,
         -t2 - 0.10, t2 + 0.10, z1, z1 + frame_w, ch=0.06)
    cbox(r, p + "_thresh", "BK_Soil", cx - w / 2 - frame_w, cx + w / 2 + frame_w,
         -t2 - 0.12, t2 + 0.12, z0 - 0.16, z0, ch=0.04)
    # leaf, sunk into the reveal
    ly = yface - 0.10 if yface < 0 else yface + 0.10
    box(r, p + "_leaf", "BK_Navy", cx - w / 2 + 0.05, cx + w / 2 - 0.05,
        min(ly, ly + 0.12), max(ly, ly + 0.12), z0 + 0.05, z1 - 0.05)
    # leaf stiffeners + handle
    for i in range(3):
        zz = z0 + (z1 - z0) * (i + 1) / 4.0
        box(r, p + "_stif%d" % i, "BK_Frame", cx - w / 2 + 0.12, cx + w / 2 - 0.12,
            min(ly, ly + 0.16) - 0.03, max(ly, ly + 0.16) + 0.03, zz - 0.06, zz + 0.06)
