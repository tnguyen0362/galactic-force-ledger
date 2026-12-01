"""GF Kit_BK v2 build driver. Import after the piece modules.

    import sys, importlib
    sys.path.insert(0, r"C:\\Users\\tnguy\\galactic-force\\tools\\art\\kit")
    import gfkit_build as B; importlib.reload(B)
    B.build_family("walls")
"""
import bpy
import re
import os
import json

import gfkit_v2 as C
import gfkit_v2_walls
import gfkit_v2_walls_b
import gfkit_v2_circ
import gfkit_v2_util
import gfkit_v2_def

W, T, H = C.W, C.T, C.H
PIECES = C.PIECES
BUDGET = C.BUDGET
FAM_ROWS = C.FAM_ROWS


def _base(n):
    return re.sub(r"\.\d{3}$", "", n)


def make_root(name, x=0.0, y=0.0):
    """Remove any existing root(s) of this name (and children), then create a fresh EMPTY."""
    col = bpy.data.collections["BASEKIT"]
    snapshot = list(col.objects)
    doomed = [o for o in snapshot if _base(o.name) == name]
    for o in doomed:
        for k in [c for c in snapshot if c.parent is o]:
            bpy.data.objects.remove(k, do_unlink=True)
        bpy.data.objects.remove(o, do_unlink=True)
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 2.0
    e.location = (x, y, 0.0)
    col.objects.link(e)
    return e


def tri_count(root):
    bpy.context.view_layer.update()
    n = 0
    for o in root.children:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            n += len(o.data.loop_triangles)
    return n


def build_piece(name, x=None, y=None):
    fam = PIECES[name][0]
    if x is None or y is None:
        row = FAM_ROWS.get(fam, 7)
        names = sorted(n for n, (f, _, _) in PIECES.items() if f == fam)
        i = names.index(name)
        x = (i % 8) * 40 - 150
        y = -60 - (row * 3 + i // 8) * 45
    r = make_root(name, x, y)
    PIECES[name][1](r)
    return r


def build_family(fam):
    names = sorted(n for n, (f, _, _) in PIECES.items() if f == fam)
    for n in names:
        build_piece(n)
    print("built %s: %d pieces" % (fam, len(names)))
    return names


def build_all():
    for fam in FAM_ROWS:
        if any(f == fam for f, _, _ in PIECES.values()):
            build_family(fam)
    return len(PIECES)


def measure(names=None):
    names = names or sorted(PIECES)
    out = {}
    for n in names:
        r = bpy.data.objects.get(n)
        if r is None:
            continue
        out[n] = tri_count(r)
    return out


def report(names=None):
    m = measure(names)
    over = []
    for n, t in sorted(m.items()):
        lo, hi = BUDGET.get(n, (0, 10 ** 9))
        flag = "" if t <= hi else "  OVER (budget %d)" % hi
        if t > hi:
            over.append((n, t, hi))
        print("%-24s %5d  [%d-%d]%s" % (n, t, lo, hi, flag))
    print("pieces:", len(m), "| total:", sum(m.values()), "| over budget:", len(over))
    return over


def export_piece(name, outdir=None):
    outdir = outdir or os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_kit_v2")
    os.makedirs(outdir, exist_ok=True)
    r = bpy.data.objects.get(name)
    for o in bpy.data.objects:
        o.select_set(False)
    r.select_set(True)
    for k in r.children:
        k.select_set(True)
    bpy.context.view_layer.objects.active = r
    path = os.path.join(outdir, "GF_BK_%s.glb" % name)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_texcoords=True,
                              export_normals=True, export_materials="EXPORT",
                              export_cameras=False, export_lights=False)
    return path


# ---------------------------------------------------------------- preview
def shot(names, out, az=-32, el=22, res=(1600, 900), pad=1.10, bg=0.045):
    """Render selected pieces isolated, framed to their combined bbox."""
    import math
    from mathutils import Vector
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    roots = [bpy.data.objects[n] for n in names if n in bpy.data.objects]
    keep = set()
    for r in roots:
        keep.add(r.name)
        for k in r.children:
            keep.add(k.name)
    for o in bpy.data.objects:
        if o.type in ("MESH", "EMPTY"):
            o.hide_render = o.name not in keep
    pts = []
    for r in roots:
        for k in r.children:
            if k.type == "MESH":
                for v in k.data.vertices:
                    pts.append(k.matrix_world @ v.co)
    if not pts:
        return None
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (mn + mx) / 2
    size = max((mx - mn).x, (mx - mn).z, 2.0) * pad
    cam = bpy.data.objects.get("GF_V2_CAM")
    if cam is None:
        cd = bpy.data.cameras.new("GF_V2_CAM")
        cam = bpy.data.objects.new("GF_V2_CAM", cd)
        scene.collection.objects.link(cam)
    cam.parent = None
    for con in list(cam.constraints):
        cam.constraints.remove(con)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = size
    a, e = math.radians(az), math.radians(el)
    d = 60.0
    cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d
    direction = (ctr - cam.location).normalized()
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.film_transparent = False
    scene.world = scene.world or bpy.data.worlds.new("W")
    scene.world.use_nodes = True
    bgn = scene.world.node_tree.nodes.get("Background")
    if bgn:
        bgn.inputs[0].default_value = (bg, bg + 0.006, bg + 0.012, 1)
        bgn.inputs[1].default_value = 1.0
    for tag, energy, ang, color in (("key", 4.0, (52, 0, 34), (1.0, 0.97, 0.92)),
                                    ("fill", 1.4, (62, 0, -105), (0.72, 0.82, 1.0)),
                                    ("rim", 2.6, (28, 0, 196), (0.85, 0.93, 1.0))):
        nm = "v2light_" + tag
        lo = bpy.data.objects.get(nm)
        if lo is None:
            ld = bpy.data.lights.new(nm, "SUN")
            lo = bpy.data.objects.new(nm, ld)
            scene.collection.objects.link(lo)
        lo.data.energy = energy
        lo.data.color = color
        lo.rotation_euler = tuple(math.radians(v) for v in ang)
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects:
        if o.type in ("MESH", "EMPTY"):
            o.hide_render = False
    return out


def render_singles(names, outdir, az=-30, el=18, res=(420, 340)):
    """One framed render per piece, for tiled contact sheets."""
    os.makedirs(outdir, exist_ok=True)
    made = []
    for n in names:
        p = os.path.join(outdir, n + ".png")
        try:
            shot([n], p, az=az, el=el, res=res, pad=1.16)
            made.append(p)
        except Exception as ex:
            print("render failed", n, ex)
    print("rendered", len(made), "of", len(names))
    return made
