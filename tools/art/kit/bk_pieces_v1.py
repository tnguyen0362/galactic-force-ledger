"""BASEKIT v1 piece builders (runs INSIDE Blender via exec, file basekit_v1.blend).

    exec(open(r"C:\\Users\\tnguy\\galactic-force\\tools\\art\\kit\\bk_pieces_v1.py").read())
    build_family("walls")        # or build_all()

Rules (same as v0 so bk_bake.py works unchanged):
- Units are studs. Module = W 14.28 x T 1.4 x H 10. Pivot (root empty origin) = bottom-centre, Z up, width along X.
- Every piece = one root EMPTY named exactly the piece name + cuboid/cylinder child meshes (parented, loc 0, verts in root space).
- Materials ONLY from: BK_Panel BK_Frame BK_Hazard BK_Navy BK_Glass BK_Soil BK_Glow BK_Cyan (bk_bake maps them to atlas strips).
- Part names containing 'vent'/'grille'/'louvre' get the VENT strip. Big BK_Panel faces (>=2.5 both ways) get plate cells.
- Footprints/pivots of variants equal their base piece. New pieces are laid out in rows at y<=-60 (v0 pieces live at y=0..600).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

W = 14.28; T = 1.4; H = 10.0
PIECES = {}      # name -> (family, fn, note)
LAYOUT = {}


def piece(family, name, note=""):
    def deco(fn):
        PIECES[name] = (family, fn, note)
        return fn
    return deco


def _col():
    return bpy.data.collections["BASEKIT"]


def box(root, name, m, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(name, me); _col().objects.link(o); o.parent = root
    return o


def cyl(root, name, m, cx, cy, z0, z1, r, axis="z", seg=12, r2=None):
    """Cylinder/cone. axis z: spans z0..z1 at (cx,cy). axis x: spans x0..x1 passed as z0,z1 at (y=cx,z=cy). axis y: y0..y1 at (x=cx,z=cy)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=abs(z1 - z0))
    d = abs(z1 - z0); mid = (z0 + z1) / 2
    for v in bm.verts:
        p = v.co
        if axis == "z":
            v.co = Vector((cx + p.x, cy + p.y, mid + p.z))
        elif axis == "x":
            v.co = Vector((mid + p.z, cx + p.x, cy + p.y))
        else:
            v.co = Vector((cx + p.x, mid + p.z, cy + p.y))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(name, me); _col().objects.link(o); o.parent = root
    return o


def rbox(root, name, m, cx, cy, cz, sx, sy, sz, rx=0, ry=0, rz=0):
    """box with rotation about its own centre (degrees), verts baked into root space."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    R = Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y") @ Matrix.Rotation(math.radians(rx), 3, "X")
    for v in bm.verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        v.co = R @ p + Vector((cx, cy, cz))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(name, me); _col().objects.link(o); o.parent = root
    return o


def make_root(name, x, y):
    old = bpy.data.objects.get(name)
    if old:
        for c in list(old.children_recursive):
            bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.objects.remove(old, do_unlink=True)
    r = bpy.data.objects.new(name, None)
    r.empty_display_type = "PLAIN_AXES"
    r.location = (x, y, 0)
    _col().objects.link(r)
    return r


# ---------------------------------------------------------------- shared sub-builders
def wall_body(r, p, w=W, h=H, tops=None, skip=(), n=None, posts=True, cap=True, hazard=True, glow=True, thick=T, rivets=True):
    """Standard wall: plinth, end posts, N panel segments (each can have its own top height / be skipped), cap, hazard, glow."""
    t2 = thick / 2
    box(r, p + "_plinth", "BK_Frame", -w / 2, w / 2, -t2, t2, 0, 1.5)
    inner = w - (2.3 if posts else 0)
    n = n or max(1, round(inner / 3.7))
    seg = inner / n
    x0 = -inner / 2
    if posts:
        box(r, p + "_post-1", "BK_Frame", -w / 2, -w / 2 + 1.15, -0.75, 0.75, 0, h)
        box(r, p + "_post1", "BK_Frame", w / 2 - 1.15, w / 2, -0.75, 0.75, 0, h)
    for i in range(n):
        if i in skip:
            continue
        top = (tops[i] if tops else h - 0.7)
        box(r, p + "_pl%d" % i, "BK_Panel", x0 + i * seg + 0.05, x0 + (i + 1) * seg - 0.05, -0.5, 0.5, 1.5, top)
        if i < n - 1 and (not tops or (tops[i] >= h - 0.7 and tops[i + 1] >= h - 0.7)):
            box(r, p + "_seam%d" % i, "BK_Frame", x0 + (i + 1) * seg - 0.05, x0 + (i + 1) * seg + 0.05, -0.53, 0.53, 1.5, h - 0.7)
    if cap:
        box(r, p + "_cap", "BK_Frame", -w / 2, w / 2, -t2, t2, h - 0.7, h)
    if hazard:
        for s in (-1, 1):
            box(r, p + "_haz%d" % s, "BK_Hazard", -w / 2 + 1.9, w / 2 - 1.9, s * (t2 + 0.025) - 0.025, s * (t2 + 0.025) + 0.025, 0.3, 1.24)
    if glow:
        box(r, p + "_light", "BK_Glow", -1.8, 1.8, -t2 - 0.06, -t2 + 0.06, h - 1.2, h - 0.92)
    if rivets:
        for sx in (-1, 1):
            for z in (1.9, h - 1.3):
                for sy in (-1, 1):
                    box(r, p + "_rv", "BK_Frame", sx * (w / 2 - 0.77) - 0.14, sx * (w / 2 - 0.77) + 0.14, sy * 0.79 - 0.16, sy * 0.79 + 0.16, z - 0.06, z + 0.06)


def rubble(r, p, cx, cy, n=5, spread=2.5, base=0.0, seed=1, big=1.0):
    import random
    rnd = random.Random(seed)
    for i in range(n):
        sx, sy, sz = rnd.uniform(0.5, 1.6) * big, rnd.uniform(0.5, 1.4) * big, rnd.uniform(0.3, 1.0) * big
        m = rnd.choice(["BK_Frame", "BK_Panel", "BK_Soil"])
        rbox(r, p + "_rub%d" % i, m, cx + rnd.uniform(-spread, spread), cy + rnd.uniform(-spread * 0.5, spread * 0.5), base + sz / 2, sx, sy, sz,
             rx=rnd.uniform(-15, 15), ry=rnd.uniform(-15, 15), rz=rnd.uniform(0, 90))


def rebar(r, p, cx, cy, z, n=4, span=2.5, length=2.2):
    for i in range(n):
        x = cx - span / 2 + i * span / max(1, n - 1)
        rbox(r, p + "_rebar%d" % i, "BK_Frame", x, cy, z + length / 2, 0.14, 0.14, length, rx=(i % 3 - 1) * 12, ry=(i % 2) * 14 - 7)


def window_cut(r, p, cx, w=3.4, z0=4.0, z1=7.6, glass=True):
    """window frame + glass pane laid over a panel position (panel still behind; glass proud of it)."""
    box(r, p + "_wfT", "BK_Frame", cx - w / 2 - 0.2, cx + w / 2 + 0.2, -0.62, 0.62, z1, z1 + 0.35)
    box(r, p + "_wfB", "BK_Frame", cx - w / 2 - 0.2, cx + w / 2 + 0.2, -0.62, 0.62, z0 - 0.35, z0)
    box(r, p + "_wfL", "BK_Frame", cx - w / 2 - 0.2, cx - w / 2, -0.62, 0.62, z0, z1)
    box(r, p + "_wfR", "BK_Frame", cx + w / 2, cx + w / 2 + 0.2, -0.62, 0.62, z0, z1)
    if glass:
        box(r, p + "_glass", "BK_Glass", cx - w / 2, cx + w / 2, -0.56, 0.56, z0, z1)


# ---------------------------------------------------------------- WALLS FAMILY
@piece("walls", "Wall_Half", "7.14 wide half wall")
def _(r):
    wall_body(r, "wh", w=W / 2, n=1, glow=True)


@piece("walls", "Wall_Low", "14.28 x 5 half-height wall")
def _(r):
    wall_body(r, "wl", h=5.0, glow=False)


@piece("walls", "Wall_End_Cap", "wall termination: half wall + thick end pylon")
def _(r):
    wall_body(r, "we", w=W / 2, n=1, glow=False)
    box(r, "we_pylon", "BK_Frame", W / 4 - 1.0, W / 4 + 0.6, -1.3, 1.3, 0, H + 0.6)
    box(r, "we_pcap", "BK_Frame", W / 4 - 1.2, W / 4 + 0.8, -1.5, 1.5, H + 0.6, H + 1.1)
    box(r, "we_light", "BK_Glow", W / 4 + 0.6, W / 4 + 0.72, -0.5, 0.5, 7.0, 7.3)


@piece("walls", "Wall_Corner_Outer", "L corner: post at origin, arms 7.14 along +X and +Y")
def _(r):
    a = W / 2
    box(r, "co_postbase", "BK_Frame", -1.6, 1.6, -1.6, 1.6, 0, 1.5)
    box(r, "co_post", "BK_Frame", -1.3, 1.3, -1.3, 1.3, 0, H)
    box(r, "co_cap", "BK_Frame", -1.7, 1.7, -1.7, 1.7, H - 0.7, H + 0.4)
    for ax in (0, 1):
        for i in range(2):
            d0 = 1.3 + i * 2.9; d1 = d0 + 2.8
            if ax == 0:
                box(r, "co_plx%d" % i, "BK_Panel", d0, d1, -0.5, 0.5, 1.5, H - 0.7)
            else:
                box(r, "co_ply%d" % i, "BK_Panel", -0.5, 0.5, d0, d1, 1.5, H - 0.7)
    box(r, "co_plinthx", "BK_Frame", 1.3, a, -0.7, 0.7, 0, 1.5)
    box(r, "co_plinthy", "BK_Frame", -0.7, 0.7, 1.3, a, 0, 1.5)
    box(r, "co_capx", "BK_Frame", 1.3, a, -0.7, 0.7, H - 0.7, H)
    box(r, "co_capy", "BK_Frame", -0.7, 0.7, 1.3, a, H - 0.7, H)
    box(r, "co_hz", "BK_Hazard", -1.31, 1.31, -1.335, -1.30, 0.3, 1.24)
    box(r, "co_glow0", "BK_Glow", 1.0, 1.1, -1.36, -1.3, 2.0, 8.0)
    box(r, "co_glow1", "BK_Glow", -1.36, -1.3, 1.0, 1.1, 2.0, 8.0)


@piece("walls", "Wall_Corner_Inner", "inside corner, thick buttress post")
def _(r):
    a = W / 2
    box(r, "ci_post", "BK_Frame", -1.0, 1.9, -1.0, 1.9, 0, H)
    box(r, "ci_buttress", "BK_Panel", 1.9, 2.9, 1.9, 2.9, 0, 6.5)
    box(r, "ci_cap", "BK_Frame", -1.1, 2.0, -1.1, 2.0, H - 0.7, H + 0.3)
    box(r, "ci_base", "BK_Frame", -1.4, 2.3, -1.4, 2.3, 0, 1.5)
    for i in range(2):
        box(r, "ci_plx%d" % i, "BK_Panel", 1.9 + i * 2.9, 4.7 + i * 2.9, -0.5, 0.5, 1.5, H - 0.7)
        box(r, "ci_ply%d" % i, "BK_Panel", -0.5, 0.5, 1.9 + i * 2.9, 4.7 + i * 2.9, 1.5, H - 0.7)
    box(r, "ci_plinthx", "BK_Frame", 1.9, a, -0.7, 0.7, 0, 1.5)
    box(r, "ci_plinthy", "BK_Frame", -0.7, 0.7, 1.9, a, 0, 1.5)
    box(r, "ci_capx", "BK_Frame", 1.9, a, -0.7, 0.7, H - 0.7, H)
    box(r, "ci_capy", "BK_Frame", -0.7, 0.7, 1.9, a, H - 0.7, H)
    box(r, "ci_glow", "BK_Glow", 1.3, 1.5, -1.05, -0.95, 6.5, 6.8)


@piece("walls", "Wall_Window_Wide", "W x H wall with wide horizontal window")
def _(r):
    wall_body(r, "ww", n=3, glow=False)
    window_cut(r, "ww", 0, w=7.0, z0=4.4, z1=7.4)
    box(r, "ww_mullion", "BK_Frame", -0.1, 0.1, -0.65, 0.65, 4.4, 7.4)


@piece("walls", "Wall_Window_Slit", "firing slit wall")
def _(r):
    wall_body(r, "wsl", n=3, glow=False)
    for x in (-3.7, 0, 3.7):
        window_cut(r, "wsl%d" % x, x, w=0.9, z0=4.0, z1=7.4)


@piece("walls", "Wall_Door_Small", "wall with man-door + light")
def _(r):
    wall_body(r, "wd", n=3, glow=False)
    box(r, "wd_frameT", "BK_Frame", -1.6, 1.6, -0.75, 0.75, 6.4, 7.0)
    box(r, "wd_frameL", "BK_Frame", -1.6, -1.3, -0.75, 0.75, 1.5, 6.4)
    box(r, "wd_frameR", "BK_Frame", 1.3, 1.6, -0.75, 0.75, 1.5, 6.4)
    box(r, "wd_leaf", "BK_Navy", -1.3, 1.3, -0.35, 0.35, 1.5, 6.4)
    box(r, "wd_handle", "BK_Frame", 0.8, 1.1, -0.5, -0.35, 3.4, 4.0)
    box(r, "wd_lamp", "BK_Glow", -0.4, 0.4, -0.8, -0.7, 7.3, 7.6)


@piece("walls", "Wall_Pipes", "wall with exterior pipe run")
def _(r):
    wall_body(r, "wp", glow=False)
    for i, z in enumerate((3.2, 4.4, 7.4)):
        cyl(r, "wp_pipe%d" % i, "BK_Frame", -0.95, z, -6.6, 6.6, 0.3, axis="x", seg=10)
    for x in (-5.5, -1.8, 1.8, 5.5):
        box(r, "wp_clamp", "BK_Frame", x - 0.2, x + 0.2, -0.95, -0.55, 2.8, 7.9)


@piece("walls", "Wall_Sign", "wall with hazard warning plate and glowing number")
def _(r):
    wall_body(r, "wsg", glow=False)
    box(r, "wsg_plate", "BK_Hazard", -2.5, 2.5, -0.58, -0.52, 5.2, 7.4)
    box(r, "wsg_num", "BK_Glow", -0.8, 0.8, -0.62, -0.58, 5.8, 6.8)
    box(r, "wsg_frame", "BK_Frame", -2.7, 2.7, -0.6, -0.5, 7.4, 7.6)


@piece("walls", "Wall_Buttress", "wall with two external buttress ribs")
def _(r):
    wall_body(r, "wb")
    for s in (-1, 1):
        box(r, "wb_rib", "BK_Frame", s * 3.2 - 0.6, s * 3.2 + 0.6, -2.2, -0.7, 0, 8.0)
        box(r, "wb_ribcap", "BK_Frame", s * 3.2 - 0.8, s * 3.2 + 0.8, -2.4, -0.7, 8.0, 8.5)
        rbox(r, "wb_brace", "BK_Frame", s * 3.2, -1.5, 5.0, 0.5, 0.35, 6.4, rx=-18)


@piece("walls", "Wall_Pilaster", "wall with 3 inset pilasters")
def _(r):
    wall_body(r, "wpi", glow=False)
    for x in (-4.2, 0, 4.2):
        box(r, "wpi_col", "BK_Frame", x - 0.6, x + 0.6, -0.9, 0.9, 1.5, H - 0.7)
        box(r, "wpi_glow", "BK_Glow", x - 0.05, x + 0.05, -0.95, -0.9, 3.0, 7.5)


@piece("walls", "Wall_Gate_Arch", "square gate portal: two heavy posts + lintel; clear opening 6 wide")
def _(r):
    for s in (-1, 1):
        box(r, "ga_post", "BK_Frame", (3.0 if s > 0 else -4.6), (4.6 if s > 0 else -3.0), -1.0, 1.0, 0, H)
    box(r, "ga_lintel", "BK_Frame", -W / 2, W / 2, -1.0, 1.0, 7.4, H)
    box(r, "ga_panelL", "BK_Panel", -W / 2 + 0.2, -3.0, -0.5, 0.5, 1.5, 7.4)
    box(r, "ga_panelR", "BK_Panel", 3.0, W / 2 - 0.2, -0.5, 0.5, 1.5, 7.4)
    box(r, "ga_plinth", "BK_Frame", -W / 2, -3.0, -0.7, 0.7, 0, 1.5)
    box(r, "ga_plinth2", "BK_Frame", 3.0, W / 2, -0.7, 0.7, 0, 1.5)
    box(r, "ga_hz", "BK_Hazard", -3.0, 3.0, -1.03, -0.98, 7.5, 8.4)
    box(r, "ga_light", "BK_Glow", -2.0, 2.0, -1.05, -0.95, 9.0, 9.3)


@piece("walls", "Wall_Vent_Big", "wall with large louvre bank")
def _(r):
    wall_body(r, "wvb", n=3, glow=False)
    box(r, "wvb_frame", "BK_Frame", -3.2, 3.2, -0.62, 0.62, 3.6, 7.8)
    for i in range(8):
        box(r, "wvb_louvre%d" % i, "BK_Navy", -3.0, 3.0, -0.78, 0.2, 3.9 + i * 0.48, 4.2 + i * 0.48)


# ---------------------------------------------------------------- DAMAGE VARIANTS (footprint = base piece)
@piece("damage", "Wall_Solid_Breach", "Wall_Solid with blown hole + rebar + rubble")
def _(r):
    wall_body(r, "wsb", n=3, skip=(1,), tops=[H - 0.7, 0, H - 2.5], cap=False, glow=False)
    box(r, "wsb_capL", "BK_Frame", -W / 2, -2.0, -0.7, 0.7, H - 0.7, H)
    box(r, "wsb_lintel", "BK_Frame", -2.0, 2.0, -0.7, 0.7, 8.2, 8.9)
    rebar(r, "wsb", 0, 0, 8.2, n=4, span=3.0, length=-1.6)
    rubble(r, "wsb", 0, -0.8, n=7, spread=3.2, base=1.5, seed=3)


@piece("damage", "Wall_Solid_Cracked", "Wall_Solid with stepped broken top")
def _(r):
    wall_body(r, "wsc", n=3, tops=[H - 0.7, H - 3.2, H - 1.8], cap=False, glow=False)
    box(r, "wsc_capL", "BK_Frame", -W / 2, -W / 2 + 4.0, -0.7, 0.7, H - 0.7, H)
    rebar(r, "wsc", 0.0, 0, H - 3.2, n=3, span=2.0, length=1.6)
    rubble(r, "wsc", 1.0, -1.1, n=4, spread=2.5, base=0, seed=5)


@piece("damage", "Wall_Solid_Scorched", "Wall_Solid with blast scorch (dark patches) and torn cap")
def _(r):
    wall_body(r, "wss", glow=False)
    for x, z, w_, h_ in ((-2.5, 5.5, 3.4, 4.0), (3.0, 3.2, 2.2, 2.6)):
        box(r, "wss_burn", "BK_Navy", x - w_ / 2, x + w_ / 2, -0.56, -0.5, z - h_ / 2, z + h_ / 2)
    rubble(r, "wss", -3.0, -1.0, n=2, spread=1.5, seed=9, big=0.6)


@piece("damage", "Wall_Window_Broken", "Wall_Window with shattered glass frame")
def _(r):
    wall_body(r, "wwb", n=3, glow=False)
    window_cut(r, "wwb", 0, w=3.6, z0=3.8, z1=7.6, glass=False)
    box(r, "wwb_shardA", "BK_Glass", -1.8, -0.7, -0.2, 0.2, 3.8, 5.6)
    box(r, "wwb_shardB", "BK_Glass", 0.9, 1.8, -0.2, 0.2, 6.0, 7.6)
    rubble(r, "wwb", 0, -0.9, n=3, spread=1.8, seed=11, big=0.5)


@piece("damage", "Wall_Vent_Breach", "vent wall with hanging grille")
def _(r):
    wall_body(r, "wvbr", n=3, glow=False)
    box(r, "wvbr_frame", "BK_Frame", -2.6, 2.6, -0.62, 0.62, 3.6, 7.4)
    for i in range(4):
        rbox(r, "wvbr_louvre%d" % i, "BK_Navy", 0, -0.7, 4.0 + i * 0.5 + i * 0.1, 5.0, 0.7, 0.3, rx=-20 * (i % 2))
    rubble(r, "wvbr", 1.5, -1.0, n=3, spread=1.5, seed=13, big=0.5)


@piece("damage", "Door_Frame_Broken", "Door_Frame, buckled lintel, one post stub")
def _(r):
    box(r, "dfb_plinth", "BK_Frame", -W / 2, W / 2, -0.9, 0.9, 0, 1.2)
    box(r, "dfb_postL", "BK_Frame", -W / 2, -W / 2 + 1.5, -0.95, 0.95, 1.2, H)
    box(r, "dfb_postR", "BK_Frame", W / 2 - 1.5, W / 2, -0.95, 0.95, 1.2, 4.2)
    rbox(r, "dfb_lintel", "BK_Frame", -2.5, 0, 9.0, 9.6, 1.5, 1.1, ry=-6)
    rebar(r, "dfb", W / 2 - 0.75, 0, 4.2, n=3, span=1.0, length=1.8)
    rubble(r, "dfb", 3.0, -1.2, n=5, spread=3.5, base=1.2, seed=17)


@piece("damage", "Corner_Column_Broken", "Corner_Column snapped mid-shaft")
def _(r):
    box(r, "ccb_base", "BK_Frame", -1.6, 1.6, -1.6, 1.6, 0, 1.5)
    box(r, "ccb_shaft", "BK_Frame", -1.3, 1.3, -1.3, 1.3, 1.5, 5.0)
    box(r, "ccb_plate", "BK_Panel", -0.07 + 1.3, 1.37, -0.8, 0.8, 1.9, 4.6)
    rebar(r, "ccb", 0, 0, 5.0, n=4, span=1.6, length=2.0)
    rubble(r, "ccb", 1.0, -1.5, n=5, spread=2.0, seed=19)


@piece("damage", "Corner_Column_Scorched", "Corner_Column intact, blackened")
def _(r):
    box(r, "ccs_base", "BK_Frame", -1.6, 1.6, -1.6, 1.6, 0, 1.5)
    box(r, "ccs_shaft", "BK_Frame", -1.3, 1.3, -1.3, 1.3, 1.5, 9.3)
    box(r, "ccs_cap", "BK_Frame", -1.7, 1.7, -1.7, 1.7, 9.3, 10.0)
    box(r, "ccs_burn", "BK_Navy", -1.34, 1.34, -1.34, 1.34, 3.0, 6.5)
    box(r, "ccs_glowdead", "BK_Navy", -0.05, 0.05, -1.36, -1.3, 2.0, 8.0)


@piece("damage", "Roof_Slab_Hole", "Roof_Slab with blown hole (4 panels + frame)")
def _(r):
    s = 16.8
    box(r, "rsh_W", "BK_Navy", -s, -3.0, -s, s, 0, 1.0)
    box(r, "rsh_E", "BK_Navy", 3.0, s, -s, s, 0, 1.0)
    box(r, "rsh_S", "BK_Navy", -3.0, 3.0, -s, -3.0, 0, 1.0)
    box(r, "rsh_N", "BK_Navy", -3.0, 3.0, 3.0, s, 0, 1.0)
    box(r, "rsh_ringN", "BK_Frame", -3.0, 3.0, 2.6, 3.2, 0.9, 1.4)
    box(r, "rsh_ringS", "BK_Frame", -3.0, 3.0, -3.2, -2.6, 0.9, 1.4)
    box(r, "rsh_ringE", "BK_Frame", 2.6, 3.2, -2.6, 2.6, 0.9, 1.4)
    box(r, "rsh_ringW", "BK_Frame", -3.2, -2.6, -2.6, 2.6, 0.9, 1.4)
    rebar(r, "rsh", 0, 0, 0.9, n=4, span=4.0, length=1.2)


@piece("damage", "Roof_Slab_Cracked", "Roof_Slab with tilted broken plate")
def _(r):
    s = 16.8
    box(r, "rsc_a", "BK_Navy", -s, 0, -s, s, 0, 1.0)
    rbox(r, "rsc_b", "BK_Navy", s / 2, 0, 1.4, s, 2 * s, 1.0, ry=-6)
    box(r, "rsc_rim", "BK_Frame", -s, s, -s, -s + 0.8, 0, 1.4)
    rebar(r, "rsc", 0.0, 0.0, 1.0, n=3, span=5.0, length=1.4)


@piece("damage", "Container_Open", "Container with doors swung open")
def _(r):
    L, Wd, Ht = 21.9, 7.8, 7.6
    box(r, "cop_floor", "BK_Frame", -L / 2, L / 2, -Wd / 2, Wd / 2, 0, 0.5)
    box(r, "cop_roof", "BK_Navy", -L / 2, L / 2, -Wd / 2, Wd / 2, Ht - 0.4, Ht)
    box(r, "cop_wallN", "BK_Navy", -L / 2, L / 2, Wd / 2 - 0.3, Wd / 2, 0.5, Ht - 0.4)
    box(r, "cop_wallS", "BK_Navy", -L / 2, L / 2, -Wd / 2, -Wd / 2 + 0.3, 0.5, Ht - 0.4)
    box(r, "cop_back", "BK_Navy", -L / 2, -L / 2 + 0.3, -Wd / 2, Wd / 2, 0.5, Ht - 0.4)
    for s in (-1, 1):
        rbox(r, "cop_door", "BK_Navy", L / 2 + 1.6, s * (Wd / 2 + 2.6), Ht / 2, 3.8, 0.35, Ht - 0.4, rz=s * 70)
    box(r, "cop_corner", "BK_Frame", L / 2 - 0.4, L / 2, -Wd / 2, Wd / 2, Ht - 0.4, Ht)
    box(r, "cop_glow", "BK_Glow", -L / 2 + 0.6, -L / 2 + 2.2, -0.6, 0.6, Ht - 0.8, Ht - 0.55)


@piece("damage", "Container_Damaged", "Container dented, crushed corner, torn door")
def _(r):
    L, Wd, Ht = 21.9, 7.8, 7.6
    box(r, "cdm_body", "BK_Navy", -L / 2, L / 2 - 4.0, -Wd / 2, Wd / 2, 0, Ht)
    rbox(r, "cdm_crush", "BK_Navy", L / 2 - 2.0, 0, 3.4, 4.2, Wd, 6.8, ry=-4, rz=3)
    box(r, "cdm_rib", "BK_Frame", -L / 2, L / 2, -Wd / 2 - 0.1, -Wd / 2 + 0.1, 0, 0.5)
    box(r, "cdm_rib2", "BK_Frame", -L / 2, L / 2, Wd / 2 - 0.1, Wd / 2 + 0.1, 0, 0.5)
    rbox(r, "cdm_tear", "BK_Frame", 3.0, -Wd / 2 - 0.2, 5.0, 3.4, 0.3, 2.2, rz=0, ry=14)


@piece("damage", "Blast_Door_Open", "Blast_Door slid open, leaves in pockets")
def _(r):
    box(r, "bdo_frameT", "BK_Frame", -W / 2, W / 2, -0.8, 0.8, 8.4, H)
    box(r, "bdo_postL", "BK_Frame", -W / 2, -W / 2 + 1.3, -0.85, 0.85, 0, 8.4)
    box(r, "bdo_postR", "BK_Frame", W / 2 - 1.3, W / 2, -0.85, 0.85, 0, 8.4)
    box(r, "bdo_leafL", "BK_Panel", -W / 2 + 1.3, -W / 2 + 3.8, -0.4, 0.4, 0.4, 8.2)
    box(r, "bdo_leafR", "BK_Panel", W / 2 - 3.8, W / 2 - 1.3, -0.4, 0.4, 0.4, 8.2)
    box(r, "bdo_rail", "BK_Frame", -W / 2 + 1.3, W / 2 - 1.3, -0.6, 0.6, 0, 0.4)
    box(r, "bdo_hz", "BK_Hazard", -W / 2 + 1.3, W / 2 - 1.3, -0.86, -0.82, 8.5, 9.4)
    box(r, "bdo_light", "BK_Glow", -1.0, 1.0, -0.88, -0.8, 9.5, 9.8)


@piece("damage", "Blast_Door_Damaged", "Blast_Door jammed half open, bent leaf")
def _(r):
    box(r, "bdd_frameT", "BK_Frame", -W / 2, W / 2, -0.8, 0.8, 8.4, H)
    box(r, "bdd_postL", "BK_Frame", -W / 2, -W / 2 + 1.3, -0.85, 0.85, 0, 8.4)
    box(r, "bdd_postR", "BK_Frame", W / 2 - 1.3, W / 2, -0.85, 0.85, 0, 8.4)
    box(r, "bdd_leafL", "BK_Panel", -W / 2 + 1.3, 0.3, -0.4, 0.4, 0.4, 8.2)
    rbox(r, "bdd_leafR", "BK_Panel", 3.8, 0.2, 4.0, 5.2, 0.8, 8.0, rz=8, ry=-4)
    rubble(r, "bdd", 2.0, -1.2, n=3, spread=2.5, seed=23, big=0.6)
    box(r, "bdd_hz", "BK_Hazard", -W / 2 + 1.3, W / 2 - 1.3, -0.86, -0.82, 8.5, 9.4)


@piece("damage", "Wall_Half_Breach", "half wall with jagged top")
def _(r):
    wall_body(r, "whb", w=W / 2, n=1, tops=[H - 4.0], cap=False, glow=False)
    rebar(r, "whb", 0.0, 0, H - 4.0, n=3, span=2.0, length=1.8)
    rubble(r, "whb", 0.5, -1.0, n=3, spread=1.5, seed=29)


@piece("damage", "Wall_Low_Breach", "low wall with gap")
def _(r):
    wall_body(r, "wlb", h=5.0, n=3, skip=(1,), tops=[4.3, 0, 3.2], cap=False, glow=False)
    rubble(r, "wlb", 0, -0.8, n=5, spread=2.4, base=1.5, seed=31, big=0.8)
    rebar(r, "wlb", 0, 0, 1.5, n=3, span=3.0, length=1.6)


# ---------------------------------------------------------------- build driver
def _layout(fam_names, row, step=26):
    for i, n in enumerate(fam_names):
        LAYOUT[n] = (i * step - 150, -60 - row * 60)


FAM_ROWS = {"walls": 0, "damage": 1, "circulation": 2, "utility": 3, "defence": 4, "rubble": 5, "misc": 6}


def build_family(fam):
    names = [n for n, (f, _, _) in PIECES.items() if f == fam]
    row = FAM_ROWS[fam]
    cols = 8
    for i, n in enumerate(names):
        x = (i % cols) * 40 - 150
        y = -60 - (row * 3 + i // cols) * 45
        r = make_root(n, x, y)
        PIECES[n][1](r)
    print("built", fam, len(names), "pieces:", names)
    return names


def build_all():
    out = []
    for fam in FAM_ROWS:
        if any(f == fam for f, _, _ in PIECES.values()):
            out += build_family(fam)
    return out
