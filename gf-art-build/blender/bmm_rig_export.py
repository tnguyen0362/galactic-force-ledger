"""BMM rig + Roblox export. Run headless:
  blender -b hero_wip/bmm_bastion_missile_mech_v4.blend --python bmm_rig_export.py -- <outdir> [<save_rig.blend>]
Takes collection BMM_MECH (faces -Y, mech R = -X), rotates it 180deg about Z (-> faces +Y, R = +X, same convention as the
crimson mech so BastionCrimsonRig-style runtime logic carries over), assigns every part to a rigid bone segment, builds
a lean armature (BMM_Rig), joins parts per (bone, atlas|glow) with palette-atlas UVs, and exports:
  <outdir>/bmm_missile_mech_RBX.glb   unskinned rigid parts named after their bone (+ _glow)
  <outdir>/bmm_rbx_data.json          bone hierarchy/heads in Roblox axes (x, z, -y), part->bone map + bbox centres
  <outdir>/bmm_palette.png            16x16 palette atlas (4x4 swatches of 4x4 px)
"""
import bpy, bmesh, sys, os, re, json, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else r"C:\Users\tnguy\gf-art-build\blender\out"
SAVE = argv[1] if len(argv) > 1 else ""
os.makedirs(OUT, exist_ok=True)
V = Vector
RZ = Matrix.Rotation(math.pi, 4, 'Z')

# ------------------------------------------------------------------ bone table (BMM coords: faces -Y, L = +X)
# name, parent, pivot (BMM space).  {s} = +1 for L (+X), -1 for R (-X)
H = V((0.68, 0, 2.6)); KN = V((1.06, -0.16, 1.55)); AN = V((1.42, 0.06, 0.52))
S = V((1.5, 0, 3.9))
E_R = V((-1.84, -0.14, 3.22)); E_L = V((1.9, -0.12, 3.15))
D_R = V((-0.5, -0.5, -0.72)).normalized(); D_L = V((0.1, -0.5, -0.86)).normalized()


def sx(v, s):
    return V((v.x * s, v.y, v.z))


BONES = [("root", None, V((0, 0, 0))),
         ("pelvis", "root", V((0, 0, 2.65))),
         ("chest", "pelvis", V((0, 0, 3.0))),
         ("head", "chest", V((0, -0.3, 4.55))),
         ("antenna", "chest", V((0.0, 0.55, 5.0)))]  # refined from AntennaBase bbox below
for s, suf in ((1, "L"), (-1, "R")):
    BONES += [("thigh." + suf, "pelvis", sx(H, s)), ("shin." + suf, "thigh." + suf, sx(KN, s)), ("foot." + suf, "shin." + suf, sx(AN, s)),
              ("upperarm." + suf, "chest", sx(S, s)), ("pauldron." + suf, "chest", sx(S, s) + V((s * 0.1, 0, 0.4))),
              ("rack." + suf, "chest", V((s * 0.78, 0.9, 4.6)))]  # rack pivot refined from rack bbox below
BONES += [("forearm.R", "upperarm.R", E_R), ("cannon_recoil.R", "forearm.R", E_R + D_R * 1.3),
          ("forearm.L", "upperarm.L", E_L), ("pod.L", "forearm.L", E_L + D_L * 0.9)]

# ordered rules: regex on object base-name -> bone base ("X" gets the side suffix)
RULES = [
    (r"^Foot_", "foot.X"), (r"^Ankle", "shin.X"),
    (r"^(Shin|Calf|KneeCap|KneeCapInner|KneeBolt|KneeBrow|KneeSide)", "shin.X"),
    (r"^(KneeJoint|KneeCore|Thigh|Hip)", "thigh.X"),
    (r"^(Pelvis|Codpiece|WaistSleeve|WaistRing|WaistPiston)", "pelvis"),
    (r"^Antenna", "antenna"), (r"^Head", "head"), (r"^Paul", "pauldron.X"),
    (r"^(RackPiston|RackStrut)", "chest"), (r"^Rack", "rack.X"),
    (r"^(UpperArm|ElbowJoint|ElbowCap)", "upperarm.X"),
    (r"^(BreechCollar|Shroud|Barrel|Muzzle)", "cannon_recoil.R"),
    (r"^(PodTube|PodFaceBlock|PodWarhead)", "pod.L"),
    (r"^(Forearm|Ammo|PodForearm|PodA|PodB|PodC|PodD|PodCuff|PodHand|PodTopBox|PodTopSlat)", "forearm.X"),
    (r"^(Abdomen|AbdFront|Chest|Pec|Flank|Louver|UpperDeck|NeckShroud|BackPack|BackPlate|Reactor|Exhaust|Shoulder)", "chest"),
]
GLOW = {"BMM_Orange", "BMM_Red", "BMM_Amber"}


def side_of(name):
    m = re.search(r"_(L|R)(?=_|$|\d|\.)", name)
    return m.group(1) if m else None


def bone_for(o):
    base = re.sub(r"\.\d+$", "", o.name)
    for pat, tgt in RULES:
        if re.search(pat, base):
            if tgt.endswith(".X"):
                sd = side_of(base)
                if sd is None:
                    return None
                return tgt[:-1] + sd
            return tgt
    return None


col = bpy.data.collections["BMM_MECH"]
objs = [o for o in col.objects if o.type == "MESH"]
amap = {}
unmapped = []
PISTON_RE = r"^(RackPiston|RackStrut|BarrelPiston)"
pist_objs = [o for o in objs if re.search(PISTON_RE, re.sub(r"\.\d+$", "", o.name))]
objs = [o for o in objs if o not in pist_objs]  # cross-joint pistons are rebuilt at runtime as stretching cylinders
for o in objs:
    b = bone_for(o)
    if b is None:
        unmapped.append(o.name)
    else:
        amap.setdefault(b, []).append(o)
bnames = {b[0] for b in BONES}
bad = [b for b in amap if b not in bnames]
print("parts", len(objs), "unmapped", len(unmapped), unmapped[:20], "unknown bones", bad)
assert not unmapped and not bad
for b, v in sorted(amap.items()):
    print("  %-18s %4d parts %6d tris" % (b, len(v), sum(len(o.data.polygons) for o in v)))


# ------------------------------------------------------------------ refine pivots from geometry (BMM space)
def bbox(parts):
    pts = [o.matrix_world @ v.co for o in parts for v in o.data.vertices]
    mn = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


piv = {n: p.copy() for n, _, p in BONES}
ab = [o for o in objs if o.name.startswith("AntennaBase")][0]
mn, mx = bbox([ab]); piv["antenna"] = V(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
hd = [o for o in objs if o.name == "Head"][0]
mn, mx = bbox([hd]); piv["head"] = V(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z + 0.05))
for suf in ("L", "R"):
    mn, mx = bbox(amap["rack." + suf])
    piv["rack." + suf] = V(((mn.x + mx.x) / 2, mx.y - 0.12, mn.z + 0.12))
parent = {n: p for n, p, _ in BONES}
print("pivots(BMM):", {k: tuple(round(c, 2) for c in v) for k, v in piv.items() if k in ("antenna", "head", "rack.L", "rack.R")})

# ------------------------------------------------------------------ palette atlas
def lin2srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


mats = sorted({m.name for o in objs for m in o.data.materials})
assert len(mats) <= 16, mats
SW = {}
px = [0.0] * (16 * 16 * 4)
for i, mn_ in enumerate(mats):
    m = bpy.data.materials[mn_]
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = tuple(bsdf.inputs["Base Color"].default_value)[:3]
    srgb = [lin2srgb(c) for c in rgb]
    gx, gy = i % 4, i // 4
    SW[mn_] = ((gx * 4 + 2) / 16.0, (gy * 4 + 2) / 16.0)
    for yy in range(4):
        for xx in range(4):
            idx = ((gy * 4 + yy) * 16 + gx * 4 + xx) * 4
            px[idx:idx + 4] = [srgb[0], srgb[1], srgb[2], 1.0]
img = bpy.data.images.get("BMM_palette") or bpy.data.images.new("BMM_palette", 16, 16, alpha=False)
img.pixels = px
img.filepath_raw = os.path.join(OUT, "bmm_palette.png"); img.file_format = "PNG"; img.save()
img.pack()
print("palette", {k: tuple(round(c, 3) for c in v) for k, v in SW.items()})


def atlas_mat(name, glow):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Closest"
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    bs.inputs["Roughness"].default_value = 0.6; bs.inputs["Metallic"].default_value = 0.2
    if glow:
        nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 2.0
    return m


MATA = atlas_mat("BMM_Atlas", False); MATG = atlas_mat("BMM_AtlasGlow", True)


# ------------------------------------------------------------------ join per (bone, kind) with UVs, geometry rotated 180deg about Z
def rbx(v):
    return [round(v.x, 5), round(v.z, 5), round(-v.y, 5)]


joined = {}
for b, parts in amap.items():
    for kind in ("atlas", "glow"):
        sel = [o for o in parts if (o.data.materials[0].name in GLOW) == (kind == "glow")]
        if not sel:
            continue
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new("UVMap")
        for o in sel:
            mw = RZ @ o.matrix_world
            uv = SW[o.data.materials[0].name]
            vm = {}
            for v in o.data.vertices:
                vm[v.index] = bm.verts.new(mw @ v.co)
            for p in o.data.polygons:
                try:
                    f = bm.faces.new([vm[i] for i in p.vertices])
                except ValueError:
                    continue
                f.smooth = False
                for l in f.loops:
                    l[uvl].uv = uv
        bm.normal_update()
        nm = b.replace(".", "_") + ("_glow" if kind == "glow" else "")
        me = bpy.data.meshes.new(nm + "_src"); bm.to_mesh(me); bm.free()
        me.materials.append(MATG if kind == "glow" else MATA)
        ob = bpy.data.objects.new(nm + "_src", me)
        joined[(b, kind)] = ob
tot = sum(len(o.data.polygons) for o in joined.values())
print("joined parts", len(joined), "tris(polys, quads counted as polys)", tot)
big = sorted(((len(o.data.polygons), k) for k, o in joined.items()), reverse=True)[:6]
print("largest", big)

# ------------------------------------------------------------------ Blender armature (lean: hierarchy + pivots; motion is driven in Luau)
for n in ("BMM_Rig",):
    if n in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
rc = bpy.data.collections.get("BMM_RIG") or bpy.data.collections.new("BMM_RIG")
if rc.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(rc)
ad = bpy.data.armatures.new("BMM_Rig"); arm = bpy.data.objects.new("BMM_Rig", ad); rc.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
for n, p, _ in BONES:
    eb = ad.edit_bones.new(n)
    h = RZ @ piv[n]
    eb.head = h
    eb.tail = h + V((0, 0, 0.25))
    if p:
        eb.parent = ad.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")
for (b, kind), ob in joined.items():
    rc.objects.link(ob)
    ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = b
    bn = ad.bones[b]
    ob.matrix_parent_inverse = (arm.matrix_world @ bn.matrix_local @ Matrix.Translation((0, bn.length, 0))).inverted()
bpy.context.view_layer.update()

# ------------------------------------------------------------------ sanity: R side must be +X after rotation (cannon)
cx = sum((joined[("cannon_recoil.R", "atlas")].matrix_world @ v.co).x for v in joined[("cannon_recoil.R", "atlas")].data.vertices) / len(joined[("cannon_recoil.R", "atlas")].data.vertices)
print("cannon_recoil.R mean x =", round(cx, 3))
assert cx > 0.5, "L/R flipped"

# ------------------------------------------------------------------ export GLB (unskinned copies) + json
bpy.ops.object.select_all(action="DESELECT")
tmp = []
partmap = {}
for (b, kind), ob in joined.items():
    cn = ob.name[:-4]
    me = ob.data.copy(); me.name = cn
    c = bpy.data.objects.new(cn, me)
    bpy.context.scene.collection.objects.link(c)
    pts = [v.co for v in me.vertices]
    mn_ = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx_ = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    partmap[cn] = dict(bone=b, center=rbx((mn_ + mx_) / 2), size=rbx(mx_ - mn_), tris=sum(len(p.vertices) - 2 for p in me.polygons))
    tmp.append(c)
# hide originals during export
for o in bpy.data.objects:
    o.select_set(False)
for c in tmp:
    c.select_set(True)
bpy.context.view_layer.objects.active = tmp[0]
glb = os.path.join(OUT, "bmm_missile_mech_RBX.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
                          export_animations=False, export_skins=False, export_def_bones=False)
for c in tmp:
    me = c.data
    bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.meshes.remove(me)
def piston_info(o):
    pts = [RZ @ (o.matrix_world @ v.co) for v in o.data.vertices]
    c = sum(pts, V((0, 0, 0))) / len(pts)
    p0 = max(pts, key=lambda p: (p - c).length)
    p1 = max(pts, key=lambda p: (p - p0).length)
    ax = (p1 - p0).normalized()
    rad = sorted(((p - p0) - ax * (p - p0).dot(ax)).length for p in pts)[len(pts) // 2]
    # end points = axis extremes of the vertex cloud
    ts = [(p - p0).dot(ax) for p in pts]
    a = p0 + ax * min(ts); b = p0 + ax * max(ts)
    return dict(name=re.sub(r"\.\d+$", "", o.name), a=rbx(a), b=rbx(b), radius=round(rad * 1.0, 4))


pistons = [piston_info(o) for o in pist_objs]
print("pistons", pistons)
bones = {n: dict(parent=parent[n], head=rbx(RZ @ piv[n]), tail=rbx(RZ @ piv[n] + V((0, 0, 0.25)))) for n, _, _ in BONES}
json.dump(dict(bones=bones, parts=partmap, pistons=pistons, palette={k: list(v) for k, v in SW.items()}), open(os.path.join(OUT, "bmm_rbx_data.json"), "w"))
print("exported", len(tmp), "parts,", len(bones), "bones ->", glb, os.path.getsize(glb), "bytes; tris", sum(p["tris"] for p in partmap.values()))
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE, copy=True)
    print("saved", SAVE)
