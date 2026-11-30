"""
GALACTIC FORCE - shared vegetation library for the biome suites (Forest, Grassland, Arid, Tundra, Coastal).
Jungle (gen_jungle.py) stays untouched and reproducible; this lib is its budget-aware successor.

  * one mesh + ONE material + ONE shared 512x256 palette atlas per biome (all species of a biome share the image)
  * opaque real geometry only (no alpha cards); leaves/blades are double-sided because Roblox culls back faces
  * every species is built per-LOD from the SAME seed so pivots/silhouettes line up (b.lod 0..3)
  * triangle budgets from the production brief are enforced after modifiers: over budget -> VIOLATION + exit code 2
  * Z up in Blender (glTF exporter converts), origin at ground contact (bottom centre), 1 unit = 1 stud
"""
import bpy, bmesh, math, random, sys, os, zlib, json
from mathutils import Vector, Matrix, noise

Z = Vector((0, 0, 1))
NCOL, CW, TH = 16, 32, 256          # 512 x 256 atlas

# ------------------------------------------------------------------ budgets (brief section 5)
BUDGET = {
    "large_tree": [1200, 600, 200, 60], "medium_tree": [700, 350, 120, 40], "small_tree": [450, 220, 80, 24],
    "large_shrub": [350, 160, 60, 16], "small_shrub": [180, 80, 30, 12], "grass": [64, 32, 12, None],
    "ground": [120, 60, 20, None], "flower": [100, 48, 16, None], "log": [400, 180, 64, 24],
    "snag": [500, 240, 80, 24], "rock": [200, 96, 32, 12], "big_rock": [600, 280, 100, 32],
}
# per-LOD count multiplier (instances/tiers/blades) and side-count multiplier
LODQ = [1.0, 0.58, 0.32, 0.14]
LODS = [1.0, 0.75, 0.55, 0.45]


# ------------------------------------------------------------------ palette atlas
def make_palette(biome, cols):
    """cols: list of (name, dark_rgb, light_rgb, style). Returns (image, {name: index})."""
    assert len(cols) <= NCOL
    W, H = NCOL * CW, TH
    px = [0.0] * (W * H * 4)
    c = CW / 2 - 0.5
    idx = {}
    for ci, (name, d, l, style) in enumerate(cols):
        idx[name] = ci
        for y in range(H):
            t = y / (H - 1)
            for xi in range(CW):
                x = ci * CW + xi
                dx = abs(xi - c) / c
                tt, shade = t, 1.0
                if style == "bark":
                    s = 0.5 + 0.5 * noise.noise(Vector((xi * 0.85 + 3.1, y * 0.035, ci)))
                    s2 = noise.noise(Vector((xi * 2.3, y * 0.12, 1.7)))
                    shade = 0.80 + 0.36 * s + 0.10 * s2
                    if s < 0.28:
                        shade *= 0.66
                elif style == "birch":      # pale bark with dark horizontal scars
                    sc = noise.noise(Vector((xi * 0.15, y * 0.55, ci)))
                    shade = 0.92 + 0.10 * noise.noise(Vector((xi * 0.5, y * 0.1, 2.0)))
                    if sc > 0.34:
                        shade *= 0.38
                elif style == "leaf":
                    shade = 0.88 + 0.28 * (0.5 + 0.5 * noise.noise(Vector((xi * 0.35 + ci, y * 0.22, 3.0)))) - 0.18 * dx ** 2.5
                elif style == "needle":     # fine streaky needle mass
                    n1 = noise.noise(Vector((xi * 0.9 + ci * 3, y * 0.07, 4.0)))
                    n2 = noise.noise(Vector((xi * 0.25, y * 0.3, 5.0 + ci)))
                    shade = 0.80 + 0.26 * (0.5 + 0.5 * n1) + 0.18 * max(0.0, n2) - 0.12 * max(0.0, -n2)
                elif style == "mass":
                    b1 = noise.noise(Vector((xi * 0.30 + ci * 5.0, y * 0.16, 2.0)))
                    b2 = noise.noise(Vector((xi * 0.9, y * 0.45, 7.0 + ci)))
                    shade = 0.78 + 0.32 * (0.5 + 0.5 * b1) + 0.22 * max(0.0, b2) - 0.14 * max(0.0, -b2)
                elif style == "grass":
                    streak = 0.5 + 0.5 * noise.noise(Vector((xi * 1.2 + ci, y * 0.04, 6.0)))
                    shade = 0.82 + 0.28 * streak - 0.12 * dx ** 3
                elif style == "rings":
                    r = 0.5 + 0.5 * math.cos(t * math.pi * 2 * 7.0 + noise.noise(Vector((xi * 0.2, y * 0.05, 3.0))) * 1.6)
                    tt = 0.12 + 0.75 * r
                elif style == "logskin":
                    streak = 0.5 + 0.5 * noise.noise(Vector((xi * 0.9 + 9.0, y * 0.025, 6.0)))
                    fine = noise.noise(Vector((xi * 2.7, y * 0.2, 8.0)))
                    grain = 0.80 + 0.32 * streak + 0.10 * fine
                    if t < 0.30:
                        k = t / 0.30
                        rgb = [d[i] + (l[i] - d[i]) * 0.0 + (l[i] - d[i]) * (1 - k) * 0.0 for i in range(3)]
                        rgb = [(160 - 40 * k) * (0.9 + 0.1 * (i == 0)) for i in range(3)]
                        rgb = (150 - 34 * k, 138 - 36 * k, 118 - 38 * k)       # peeled / weathered grey wood
                    elif t < 0.62:
                        k = (t - 0.30) / 0.32
                        rgb = (122 - 16 * k, 100 - 14 * k, 72 - 10 * k)         # bark
                    else:
                        k = (t - 0.62) / 0.38
                        rgb = (50 + 32 * k, 70 + 70 * k, 32 + 10 * k)           # moss fading in
                        grain = 0.86 + 0.24 * (0.5 + 0.5 * noise.noise(Vector((xi * 0.6, y * 0.3, 11.0))))
                    i = (y * W + x) * 4
                    for q in range(3):
                        px[i + q] = max(0.0, min(1.0, rgb[q] * grain / 255.0))
                    px[i + 3] = 1.0
                    continue
                else:   # rock / ground / dead / sand / moss: soft mottle
                    n1 = noise.noise(Vector((xi * 0.22 + ci, y * 0.12, 5.0)))
                    shade = 0.80 + 0.32 * (0.5 + 0.5 * n1)
                i = (y * W + x) * 4
                for q in range(3):
                    px[i + q] = max(0.0, min(1.0, (d[q] + (l[q] - d[q]) * tt) * shade / 255.0))
                px[i + 3] = 1.0
    img = bpy.data.images.new("GF_%s_Palette" % biome, W, H, alpha=False)
    img.pixels = px
    img.pack()
    return img, idx


def make_material(biome, img):
    m = bpy.data.materials.new("GF_Veg_%s" % biome)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def newell(vs):
    n = Vector((0, 0, 0))
    for i in range(len(vs)):
        a, b = vs[i].co, vs[(i + 1) % len(vs)].co
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


# ------------------------------------------------------------------ builder
class B:
    def __init__(self, seed, lod=0, ncol=NCOL, hblend=0.35):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.rng = random.Random(seed)
        self.seed = seed % 997
        self.lod = lod
        self.q = LODQ[lod]
        self.sq = LODS[lod]
        self.rk = (1.0 / LODQ[lod]) ** 0.42      # plate radius growth so coarse LODs keep the silhouette
        self.ck = 1.0 - 0.35 * (1.0 - LODQ[lod])  # pull plates toward the trunk at coarse LODs
        self.uo, self.vp = {}, {}
        self.hblend = hblend

    # --- lod helpers
    def n(self, count, lo=1):
        """instance-count scaling (tiers, blades, blobs, branches)"""
        return max(lo, int(round(count * self.q)))

    def sd(self, sides, lo=3):
        return max(lo, int(round(sides * self.sq)))

    def nz(self, p, s=1.0):
        return noise.noise(Vector((p.x * s + self.seed, p.y * s + self.seed * 0.37, p.z * s)))

    def V(self, p, uo=0.5, vp=None):
        v = self.bm.verts.new(p)
        self.uo[v] = uo
        if vp is not None:
            self.vp[v] = vp
        return v

    def face(self, vs, mat, smooth=True):
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = mat
        f.smooth = smooth
        return f

    def facer(self, vs, ref, mat, smooth=False):
        n = newell(vs)
        cen = sum((v.co for v in vs), Vector((0, 0, 0))) / len(vs)
        if n.dot(cen - ref) < 0:
            vs = list(reversed(vs))
        return self.face(vs, mat, smooth)

    def dface(self, vs, mat, smooth=False):
        self.face(vs, mat, smooth)
        back = [self.V(v.co.copy(), self.uo.get(v, 0.5), self.vp.get(v)) for v in reversed(vs)]
        self.face(back, mat, smooth)

    # --- primitives
    def tube(self, pts, radii, sides, mat, cap_top=True, cap_bot=False, smooth=True, vps=None, wob=0.06):
        sides = max(3, sides)
        rings, dirs = [], []
        for i in range(len(pts)):
            d = (pts[i + 1] - pts[i]) if i < len(pts) - 1 else (pts[i] - pts[i - 1])
            dirs.append(d.normalized())
        ref = Vector((1, 0, 0)) if abs(dirs[0].x) < 0.9 else Vector((0, 1, 0))
        a = dirs[0].cross(ref).normalized()
        for i, p in enumerate(pts):
            d = dirs[i]
            a = a - d * a.dot(d)
            if a.length < 1e-5:
                a = d.cross(Vector((1, 0, 0)))
            a.normalize()
            bb = d.cross(a).normalized()
            ring = []
            for s in range(sides):
                ang = 2 * math.pi * s / sides
                w = 1.0 + wob * self.nz(p * 2.0 + Vector((s * 0.9, 0, 0)), 1.0)
                ring.append(self.V(p + (a * math.cos(ang) + bb * math.sin(ang)) * radii[i] * w,
                                   abs(2.0 * s / sides - 1.0), None if vps is None else vps[i]))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for s in range(sides):
                s2 = (s + 1) % sides
                self.face([rings[i][s], rings[i][s2], rings[i + 1][s2], rings[i + 1][s]], mat, smooth)
        if cap_top:
            tip = self.V(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.8, 0.5, None if vps is None else vps[-1])
            for s in range(sides):
                self.face([rings[-1][s], rings[-1][(s + 1) % sides], tip], mat, smooth)
        if cap_bot:
            c = self.V(pts[0] - (pts[1] - pts[0]).normalized() * radii[0] * 0.3, 0.5, None if vps is None else vps[0])
            for s in range(sides):
                self.face([rings[0][(s + 1) % sides], rings[0][s], c], mat, smooth)
        return rings

    def blob(self, c, rx, ry, rz, mat, sub=1, jag=0.22, smooth=True, yaw=0.0, droop=0.0, keep_under=True):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0)
        verts = res["verts"]
        cy, sy = math.cos(yaw), math.sin(yaw)
        for v in verts:
            u = v.co.copy()
            nn = self.nz(u * 1.6 + c, 1.0) * jag + self.nz(u * 3.8 + c, 1.0) * jag * 0.45
            s = 1.0 + nn
            x, y, z = u.x * rx * s, u.y * ry * s, u.z * rz * s
            if droop and z < 0:
                z *= 1.0 + droop
            v.co = Vector((c.x + x * cy - y * sy, c.y + x * sy + y * cy, c.z + z))
            self.uo[v] = 0.2 + 0.6 * (0.5 + 0.5 * self.nz(u * 2.0 + c, 1.0))
        for v in verts:
            for f in v.link_faces:
                f.material_index = mat
                f.smooth = smooth
        if not keep_under:      # LOD2+: drop the faces that only ever face the ground
            dead = [f for f in set(f for v in verts for f in v.link_faces if f.is_valid)
                    if f.calc_center_median().z < c.z - rz * 0.45]
            bmesh.ops.delete(self.bm, geom=dead, context="FACES_ONLY")
        return verts

    def tier(self, c, R, h, lobes, mat, droop=0.2, jag=0.28, yaw=0.0, under=True, mid_k=0.55, shear=None):
        """conifer skirt / flat foliage layer: jagged rim ring -> mid ring -> apex, optional dark underside.
        tris = lobes*3 (+lobes if under)"""
        rim, mid = [], []
        for i in range(lobes):
            a = yaw + 2 * math.pi * i / lobes + self.rng.uniform(-0.12, 0.12)
            ca, sa = math.cos(a), math.sin(a)
            alt = 1.0 + jag * (1.0 if i % 2 else -0.65) * self.rng.uniform(0.6, 1.0)
            rr = R * alt
            uo = 0.15 + 0.7 * (0.5 + 0.5 * self.nz(Vector((ca, sa, 0)) * 2.7 + c, 1.0))
            rim.append(self.V(c + Vector((ca * rr, sa * rr, -droop * R * self.rng.uniform(0.55, 1.0))), uo, 0.34))
            mid.append(self.V(c + Vector((ca * R * mid_k, sa * R * mid_k, h * 0.42 - droop * R * 0.25)), 1.0 - uo, 0.62))
        apex = self.V(c + Vector((0, 0, h)), 0.5, 1.0)
        for i in range(lobes):
            j = (i + 1) % lobes
            self.face([rim[i], rim[j], mid[j], mid[i]], mat, False)
            self.face([mid[i], mid[j], apex], mat, False)
        if under:
            cen = self.V(c + Vector((0, 0, -droop * R * 0.5)), 0.5, 0.02)
            ur = [self.V(v.co.copy(), 0.5, 0.02) for v in rim]
            for i in range(lobes):
                self.face([ur[(i + 1) % lobes], ur[i], cen], mat, False)

    def blade(self, base, yaw, L, W, mat, up_deg=78, curl=0.9, segs=2, wmax=0.35):
        """grass blade / strap leaf: tapered double-sided strip bending away from vertical. tris = 2*(2*(segs-1)+1)"""
        dh = Vector((math.cos(yaw), math.sin(yaw), 0))
        side = Vector((-math.sin(yaw), math.cos(yaw), 0))
        p = base.copy()
        up0 = math.radians(up_deg)
        rows = []
        for i in range(segs + 1):
            t = i / segs
            if i > 0:
                th = up0 - curl * ((i - 0.5) / segs) ** 1.3
                p = p + (dh * math.cos(th) + Z * math.sin(th)) * (L / segs)
            if i == segs:
                rows.append((self.V(p, 0.5, 0.97),))
            else:
                w = W * 0.5 * (1.0 - t ** 1.5 * 0.85) * (1.0 if i else 0.85)
                rows.append((self.V(p + side * w, 0.15, 0.05 + 0.85 * t), self.V(p - side * w, 0.85, 0.05 + 0.85 * t)))
        for i in range(segs - 1):
            a, c = rows[i], rows[i + 1]
            self.dface([a[0], a[1], c[1], c[0]], mat)
        a, tip = rows[segs - 1], rows[segs][0]
        self.dface([a[0], a[1], tip], mat)

    def card_leaf(self, c, yaw, R, mat, tilt=0.5, sides=6, cup=0.18):
        """round/heart-ish ground leaf: cupped fan, double-sided. tris = 2*sides"""
        out = Vector((math.cos(yaw), math.sin(yaw), 0))
        hub = self.V(c, 0.5, 0.15)
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            local = Vector((math.cos(a), math.sin(a), 0))
            p = c + out * R * 0.95 + local * R
            p.z += R * tilt * (local.dot(out) * 0.5 + 0.5) + R * cup * (1 - abs(local.x))
            ring.append(self.V(p, 0.5 + 0.35 * math.sin(a), 0.5 + 0.4 * math.cos(a) * 0.5))
        for i in range(sides):
            self.dface([hub, ring[i], ring[(i + 1) % sides]], mat)

    def frond(self, base, yaw, L, W, up0, droop, mat, nst=5, sweep=0.35, hang=0.4):
        """fern / pinnate card: single leaflet triangle per side per step sharing the rachis line. tris = 4*nst + 2"""
        dh = Vector((math.cos(yaw), math.sin(yaw), 0))
        side = Vector((-math.sin(yaw), math.cos(yaw), 0))
        pts, tans = [base.copy()], []
        p = base.copy()
        for i in range(nst + 1):
            t = (i + 0.5) / (nst + 1)
            th = up0 - droop * t ** 1.25
            tan = (dh * math.cos(th) + Z * math.sin(th)).normalized()
            tans.append(tan)
            p = p + tan * (L / (nst + 1))
            pts.append(p.copy())
        for k in range(1, nst + 1):
            t = k / (nst + 1)
            P, T = pts[k], tans[k - 1]
            taper = math.sin(math.pi * min(1.0, 0.16 + 0.84 * t)) ** 0.75
            ll = W * 0.5 * (0.25 + 0.75 * taper) * self.rng.uniform(0.9, 1.1)
            sp = L / (nst + 1) * 1.15
            for sgn in (1, -1):
                tip = P + side * sgn * ll + T * ll * sweep - Z * ll * hang * (0.6 + 0.4 * t)
                self.dface([self.V(P - T * sp * 0.5, 0.4, 0.05 + 0.5 * t), self.V(P + T * sp * 0.5, 0.6, 0.05 + 0.5 * t),
                            self.V(tip, 0.5, 0.92)], mat)
        tip = pts[-1] + tans[-1] * W * 0.30
        pl = pts[-2]
        self.dface([self.V(pl + side * W * 0.04, 0.3, 0.4), self.V(pl - side * W * 0.04, 0.7, 0.4), self.V(tip, 0.5, 0.95)], mat)

    def deform(self, fn):
        for v in self.bm.verts:
            v.co = fn(v.co)

    # --- finish
    def finish(self, name, material, center_xy=False):
        bm = self.bm
        bm.normal_update()
        zmin = min(v.co.z for v in bm.verts)
        zmax = max(v.co.z for v in bm.verts) - zmin
        if center_xy:
            xs = [v.co.x for v in bm.verts]
            ys = [v.co.y for v in bm.verts]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        else:
            cx = cy = 0.0
        for v in bm.verts:
            v.co.x -= cx
            v.co.y -= cy
            v.co.z -= zmin
        for f in bm.faces:
            col = f.material_index
            for l in f.loops:
                v = l.vert
                t = max(0.0, min(1.0, v.co.z / max(zmax, 1e-5)))
                if v in self.vp:
                    vv = self.vp[v] * (1.0 - self.hblend) + t * self.hblend
                else:
                    vv = 0.04 + 0.92 * t
                uu = self.uo.get(v, 0.5)
                l[self.uv].uv = ((col + 0.10 + 0.80 * uu) / NCOL, 0.03 + 0.94 * max(0.0, min(1.0, vv)))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(material)
        for p in me.polygons:
            p.material_index = 0
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


# ------------------------------------------------------------------ shared plant parts
def trunk(b, H, r_base, r_top, z_top, sides, mat, lean=0.0, nrings=5, bulge=0.0, wander=0.012, cap_top=False, flare=0.0):
    pts, radii = [], []
    for i in range(nrings):
        t = i / (nrings - 1)
        z = z_top * t
        px = lean * z_top * t * t + b.nz(Vector((1, 0, z)), 0.45) * H * wander
        py = b.nz(Vector((2, 0, z)), 0.45) * H * wander
        pts.append(Vector((px, py, z)))
        r = r_base + (r_top - r_base) * (t ** 0.8)
        r *= 1.0 + bulge * math.sin(t * math.pi)
        r *= 1.0 + flare * max(0.0, 1.0 - t * 5.0)
        radii.append(r)
    b.tube(pts, radii, sides, mat, cap_top=cap_top)
    return pts, radii


def branch(b, p0, p1, r0, r1, sides, mat, bend=0.0, cap=True):
    mid = (p0 + p1) * 0.5 + Vector((0, 0, bend))
    return b.tube([p0, mid, p1], [r0, (r0 + r1) * 0.5, r1], sides, mat, cap_top=cap)


# ------------------------------------------------------------------ rocks / forks
def slab(b, c, R, h, sides, mat, taper=0.92, jit=0.18, tilt=(0.0, 0.0), yaw=0.0, aspect=1.0, vlo=0.1, vhi=0.9, bottom=False):
    """irregular n-gon slab: bottom ring radius R, top ring R*taper (offset by tilt). tris = sides*3 (+sides w/ bottom)"""
    bot, top = [], []
    for i in range(sides):
        a = yaw + 2 * math.pi * i / sides + b.rng.uniform(-0.18, 0.18)
        rr = R * (1.0 + jit * (b.rng.random() * 2 - 1))
        x, y = math.cos(a) * rr, math.sin(a) * rr * aspect
        uo = 0.15 + 0.7 * (0.5 + 0.5 * b.nz(Vector((x, y, c.z)) * 0.3, 1.0))
        bot.append(b.V(Vector((c.x + x, c.y + y, c.z)), uo, vlo))
        rt = rr * taper * (1.0 + 0.10 * (b.rng.random() * 2 - 1))
        top.append(b.V(Vector((c.x + math.cos(a) * rt + tilt[0], c.y + math.sin(a) * rt * aspect + tilt[1], c.z + h)), 1.0 - uo, vhi))
    for i in range(sides):
        j = (i + 1) % sides
        b.face([bot[i], bot[j], top[j], top[i]], mat, False)
    cen = b.V(Vector((c.x + tilt[0], c.y + tilt[1], c.z + h * 1.03)), 0.5, vhi)
    for i in range(sides):
        b.face([top[i], top[(i + 1) % sides], cen], mat, False)
    if bottom:
        cb = b.V(c.copy(), 0.5, vlo)
        for i in range(sides):
            b.face([bot[(i + 1) % sides], bot[i], cb], mat, False)


def fork(b, p, d, ln, r, depth, mat, sides=3, spread=0.55, shrink=0.68, leaf=None, rng=None, up_bias=0.25):
    """recursive branching tube skeleton; leaf(p_tip, depth) callback at terminal tips"""
    rng = rng or b.rng
    d = d.normalized()
    p1 = p + d * ln
    mid = p + d * ln * 0.5 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * ln * 0.06
    if b.lod >= 2:
        b.tube([p, p1], [r, r * shrink], sides, mat, cap_top=(depth == 0), wob=0.0)
    else:
        b.tube([p, mid, p1], [r, r * 0.82, r * shrink], sides, mat, cap_top=(depth == 0), wob=0.0)
    if depth == 0:
        if leaf:
            leaf(p1, d)
        return
    for k in range(2):
        a = rng.uniform(0, 2 * math.pi) if depth > 1 else math.pi * k + rng.uniform(-0.4, 0.4)
        perp = d.cross(Vector((math.cos(a), math.sin(a), 0.3))).normalized()
        nd = (d + perp * spread * rng.uniform(0.7, 1.3) + Vector((0, 0, up_bias))).normalized()
        fork(b, p1, nd, ln * rng.uniform(0.65, 0.85), r * shrink, depth - 1, mat, sides, spread, shrink, leaf, rng, up_bias)


# ------------------------------------------------------------------ logs
def log_body(b, L, r0, r1, sides, N, mat_skin, mat_ring, bend=0.0, amp=0.07, jag_end=True, flat_start=True, rise_end=0.0, broken_len=0.0):
    rings, cx = [], []
    for i in range(N):
        t = i / (N - 1)
        x = -L / 2 + L * t
        r = r0 + (r1 - r0) * t
        yc = bend * math.sin(t * math.pi) + b.nz(Vector((t * 3, 1, 0)), 1.0) * r * 0.12
        zc = r * 0.95 + b.nz(Vector((t * 2.5, 4, 0)), 1.0) * r * 0.06 + rise_end * t * t
        cx.append(Vector((x, yc, zc)))
        ring = []
        for s in range(sides):
            ph = 2 * math.pi * s / sides
            rid = 1.0 + amp * math.sin(ph * 5 + t * 3) + 0.05 * b.nz(Vector((math.cos(ph) * 1.5, math.sin(ph) * 1.5, t * 4)), 1.0)
            rr = r * rid
            p = Vector((x, yc + math.cos(ph) * rr, zc + math.sin(ph) * rr * 0.92))
            up = max(0.0, math.sin(ph))
            n1 = b.nz(Vector((x * 0.55, p.y * 0.8, p.z * 0.8)), 1.0)
            sc = 0.50 + 0.40 * n1 + 0.40 * (up - 0.35)
            ring.append(b.V(p, abs(2.0 * s / sides - 1.0), max(0.02, min(0.98, sc))))
        rings.append(ring)
    if jag_end:
        for s, v in enumerate(rings[-1]):
            v.co.x += r1 * (0.15 + 0.95 * b.rng.random() * (1.0 if s % 2 else 0.35)) * (1.0 + broken_len)
        for s, v in enumerate(rings[-2]):
            v.co.x += r1 * 0.18 * b.rng.random()
    for i in range(N - 1):
        for s in range(sides):
            s2 = (s + 1) % sides
            b.facer([rings[i][s], rings[i][s2], rings[i + 1][s2], rings[i + 1][s]], cx[i], mat_skin, True)

    def cap(ring, centre, outward, concave):
        cr = [b.V(v.co.copy(), 0.5, 1.0) for v in ring]
        cv = b.V(centre + outward * concave, 0.5, 0.0)
        for s in range(len(cr)):
            b.facer([cr[s], cr[(s + 1) % len(cr)], cv], centre - outward * 5.0, mat_ring, False)

    if flat_start:
        cap(rings[0], cx[0], Vector((-1, 0, 0)), 0.0)
    cap(rings[-1], cx[-1], Vector((1, 0, 0)), -r1 * 0.2)
    return rings, cx


# ------------------------------------------------------------------ export / measure
def tri_count(ob):
    me = ob.data
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def export_one(ob, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.data.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_texcoords=True, export_normals=True,
                              export_materials="EXPORT", export_image_format="JPEG", export_jpeg_quality=88, export_cameras=False, export_lights=False)


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------ build driver
def build_suite(biome, species, mat, out_dir, only=None, lods=(0, 1, 2, 3)):
    """species: [(sid 'Canopy_A', nominal_height, fn(b,H), budget_category)]. returns (records, objects[sid][lod], violations)"""
    records, objs, violations = [], {}, []
    for sid, H, fn, cat in species:
        if only and sid not in only:
            continue
        bud = BUDGET[cat]
        objs[sid] = {}
        for lod in lods:
            if bud[lod] is None:
                continue
            name = "Veg_%s_%s" % (biome, sid) + ("" if lod == 0 else "_LOD%d" % lod)
            b = B(zlib.crc32(("Veg_%s_%s" % (biome, sid)).encode()), lod=lod)   # SAME seed across LODs
            fn(b, H)
            ob = b.finish(name, mat, center_xy=sid.startswith("Log"))
            tris = tri_count(ob)
            d = ob.dimensions
            sub = out_dir if lod == 0 else os.path.join(out_dir, "lod")
            path = os.path.join(sub, name + ".glb")
            export_one(ob, path)
            ok = tris <= bud[lod]
            if not ok:
                violations.append((name, tris, bud[lod]))
            records.append(dict(name=name, sid=sid, lod=lod, cat=cat, tris=tris, budget=bud[lod], ok=ok,
                                dims=[round(d.x, 2), round(d.y, 2), round(d.z, 2)], glb=os.path.getsize(path)))
            objs[sid][lod] = ob
    return records, objs, violations


def print_report(records, violations):
    print("SPECIES_REPORT")
    for r in records:
        print("  %-30s LOD%d  tris=%5d / %5d  %s  dims=%.2f x %.2f x %.2f  glb=%d B" % (
            r["name"], r["lod"], r["tris"], r["budget"], "ok " if r["ok"] else "OVER", r["dims"][0], r["dims"][1], r["dims"][2], r["glb"]))
    for v in violations:
        print("VIOLATION %s tris=%d budget=%d" % v)
    print("VIOLATIONS=%d" % len(violations))


# ------------------------------------------------------------------ shared entry point for biome generators
def fit(b, n, per, cat, lo=1):
    """count scaled by LOD, clamped so count*per stays inside the category budget at this LOD"""
    cap = BUDGET[cat][b.lod]
    return max(lo, min(b.n(n, lo=lo), (cap // per) if cap else lo))


def run_main(biome, cols, species, weights=None):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = argv[0] if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_" + biome.lower())
    only = set(argv[1:]) or None
    clear_scene()
    img, _ = make_palette(biome, cols)
    mat = make_material(biome, img)
    recs, objs, viol = build_suite(biome, species, mat, out, only)
    print_report(recs, viol)
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(recs, f, indent=1)
    img.filepath_raw = os.path.join(out, biome + "_Palette.png")
    img.file_format = "PNG"
    img.save()
    if os.environ.get("GF_REVIEW") == "1":
        import veg_review
        print("REVIEW engine:", veg_review.run(biome, objs, out, [s[0] for s in species], weights))
    sys.exit(2 if viol else 0)
