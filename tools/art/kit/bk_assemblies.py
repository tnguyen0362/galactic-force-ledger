"""Assembly verification: rebuilds the five shipped recipes with the v2 kit, in Blender.

Mirrors tools/art/kit/build_assemblies.luau (same ring/tower/roof grammar, same placements)
so the assembled look can be inspected before upload. Roblox yaw 0 = front toward -Z;
in Blender the wall front faces -Y, so Blender Y plays the role of Roblox Z.
"""
import bpy
import math

KITCOL = "KITOUT"
ASSEM = "GF_ASSEMBLIES"
W, H = 14.28, 10.0


def _coll():
    c = bpy.data.collections.get(ASSEM)
    if c is None:
        c = bpy.data.collections.new(ASSEM)
        bpy.context.scene.collection.children.link(c)
    return c


def clear():
    c = bpy.data.collections.get(ASSEM)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)


def put(parent, name, x, y, z, yaw=0.0, scale=None):
    """Clone Kit_<name> (+ Glow_<name>) and place it. y is the ground-plane second axis."""
    src = bpy.data.objects.get("Kit_" + name)
    if src is None:
        print("missing piece:", name)
        return None
    ob = src.copy()
    ob.data = src.data
    ob.name = "%s@%d_%d" % (name, int(x), int(y))
    _coll().objects.link(ob)
    ob.parent = parent
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, yaw)
    if scale and abs(scale - 1.0) > 1e-6:
        ob.scale = (scale, scale, scale)
    g = bpy.data.objects.get("Glow_" + name)
    if g is not None:
        go = g.copy()
        go.data = g.data
        go.name = ob.name + "_glow"
        _coll().objects.link(go)
        go.parent = ob
        go.location = (0, 0, 0)
        go.rotation_euler = (0, 0, 0)
    return ob


def ring(parent, ox, oy, nx, nz, y, kind, gap=None):
    hx, hz = nx * W / 2, nz * W / 2
    for i in range(1, nx + 1):
        x = ox - hx + (i - 0.5) * W
        if gap == i:
            put(parent, "Door_Frame", x, oy - hz, y, 0)
        else:
            put(parent, kind("S", i, nx), x, oy - hz, y, 0)
        put(parent, kind("N", i, nx), x, oy + hz, y, math.pi)
    for j in range(1, nz + 1):
        zz = oy - hz + (j - 0.5) * W
        put(parent, kind("W", j, nz), ox - hx, zz, y, math.pi / 2)
        put(parent, kind("E", j, nz), ox + hx, zz, y, -math.pi / 2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            put(parent, "Corner_Column", ox + sx * hx, oy + sz * hz, y, 0)


def roof(parent, cx, cy, size, y):
    return put(parent, "Roof_Slab", cx, cy, y, 0, size / 33.6)


def tower(parent, cx, cy, top):
    ring(parent, cx, cy, 1, 1, 0, lambda s, i, n: "Wall_Solid")
    roof(parent, cx, cy, 15.6, H)
    y2 = H + 0.7
    ring(parent, cx, cy, 1, 1, y2, lambda s, i, n: "Wall_Window")
    roof(parent, cx, cy, 15.6, y2 + H)
    yt = y2 + H + 0.7
    if top == "Turret":
        put(parent, "Turret", cx, cy, yt, 0)
    elif top == "Mast":
        put(parent, "Light_Mast", cx, cy, yt, 0)
    elif top == "Antenna":
        put(parent, "Antenna", cx, cy, yt, 0)


def mix(side, i, n):
    if i % 3 == 0:
        return "Wall_Window"
    if i % 3 == 2 and side == "N":
        return "Wall_Vent"
    return "Wall_Solid"


def windows(side, i, n):
    return "Wall_Window" if i % 2 == 0 else "Wall_Solid"


def _model(name):
    c = _coll()
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    return root


def build_all():
    clear()
    out = {}
    # 1) GUARD POST
    p = _model("GuardPost")
    ring(p, 0, 0, 1, 1, 0, mix)
    roof(p, 0, 0, 16.6, H)
    ring(p, 0, 0, 1, 1, H + 0.75, windows)
    roof(p, 0, 0, 16.6, 2 * H + 0.75)
    put(p, "Light_Mast", 6, 4, 2 * H + 1.5, 0, 0.7)
    put(p, "Barricade", -13, -14, 0, 0.2)
    put(p, "Barricade", 14, -14, 0, -0.2)
    put(p, "Crates", 14, 3, 0, 0.3)
    put(p, "Railing", -7, -8, H + 0.75, 0)
    out["GuardPost"] = p

    # 2) CHECKPOINT
    p = _model("Checkpoint")
    for sx in (-1, 1):
        tower(p, sx * 28, 0, "Turret")
        for k in (1, 2):
            put(p, "Wall_Solid", sx * (28 + k * W), 0, 0, 0)
        put(p, "Barricade", sx * 12, -20, 0, sx * 0.25)
    for sx in (-1, 1):
        for sz in (-1, 1):
            put(p, "Corner_Column", sx * 15, sz * 7, 0, 0)
    roof(p, 0, 0, 33.6, H)
    put(p, "Boom_Gate", -7.5, -9, 0, 0)
    put(p, "Boom_Gate", 7.5, -9, 0, math.pi)
    put(p, "Light_Mast", 0, 8, H + 1.5, 0, 0.6)
    put(p, "Generator", 36, 12, 0, 0)
    put(p, "Crates", -40, 12, 0, 0.4)
    out["Checkpoint"] = p

    # 3) SUPPLY DEPOT
    p = _model("SupplyDepot")
    for x in (-21, 0, 21):
        for z in (-14, 14):
            put(p, "Corner_Column", x, z, 0, 0)
    put(p, "Roof_Gable", 0, 0, H, 0)
    for i in (-1, 0, 1):
        put(p, "Wall_Solid", i * W, 15.2, 0, math.pi)
    put(p, "Wall_Vent", -21.6, 0, 0, math.pi / 2)
    put(p, "Wall_Solid", 21.6, 0, 0, -math.pi / 2)
    put(p, "Crates", -12, 7, 0, 0.1)
    put(p, "Crates", -3, 8, 0, -0.1)
    put(p, "Generator", 10, 8, 0, math.pi)
    put(p, "Crates", 14, -4, 0, 0.5)
    put(p, "Container", -40, 6, 0, 0)
    put(p, "Container", -40, -6, 0, 0.05)
    put(p, "Container", -40, 0, 7.6, 0)
    put(p, "Fuel_Tank", 40, 6, 0, 0)
    put(p, "Fuel_Tank", 54, 6, 0, 0)
    put(p, "Fuel_Tank", 47, -8, 0, 0)
    put(p, "Light_Mast", 33, -16, 0, 0)
    put(p, "Light_Mast", -30, -20, 0, 0)
    put(p, "Barricade", 0, -24, 0, 0)
    out["SupplyDepot"] = p

    # 4) FORTIFIED COMPOUND
    p = _model("Compound")
    nx, nz = 5, 4
    ring(p, 0, 0, nx, nz, 0, mix, 3)
    hx, hz = nx * W / 2, nz * W / 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            tower(p, sx * (hx + W / 2), sz * (hz + W / 2), "Turret" if sz < 0 else "Mast")
    bz = hz - W - 1.2
    ring(p, 0, bz, 2, 2, 0, windows, 1)
    roof(p, 0, bz, 28.6, H)
    put(p, "Radar", 6, bz + 4, H + 0.7, 0, 0.8)
    put(p, "Howitzer", -22, -12, 0, 0.3, 0.8)
    put(p, "Howitzer", 22, -12, 0, -0.3, 0.8)
    put(p, "Generator", -27, 12, 0, 0)
    put(p, "Fuel_Tank", 28, 14, 0, 0, 0.8)
    put(p, "Crates", -28, 0, 0, 0.2)
    put(p, "Container", 29, -1, 0, math.pi / 2, 0.9)
    put(p, "Boom_Gate", 0, -hz + 7, 0, 0)
    put(p, "Light_Mast", -14, -18, 0, 0, 0.8)
    put(p, "Light_Mast", 14, -18, 0, 0, 0.8)
    put(p, "Turret", -12, -hz - 6, 0, 0)
    put(p, "Turret", 12, -hz - 6, 0, 0)
    put(p, "Barricade", -18, -hz - 12, 0, 0.15)
    put(p, "Barricade", 18, -hz - 12, 0, -0.15)
    out["Compound"] = p

    # 5) PRIMARY STRONGHOLD
    p = _model("Stronghold")
    nx, nz = 7, 5
    ring(p, 0, 0, nx, nz, 0, mix, 4)
    hx, hz = nx * W / 2, nz * W / 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            tower(p, sx * (hx + W / 2), sz * (hz + W / 2), "Turret")
    kz = 8
    ring(p, 0, kz, 3, 3, 0, windows, 2)
    roof(p, 0, kz, 3 * W + 2.4, H)
    y1 = H + 1.9
    ring(p, 0, kz, 2, 2, y1, windows)
    roof(p, 0, kz, 2 * W + 2.2, y1 + H)
    y2 = y1 + H + 1.3
    ring(p, 0, kz, 1, 1, y2, windows)
    roof(p, 0, kz, W + 2, y2 + H)
    y3 = y2 + H + 0.7
    put(p, "Antenna", 0, kz, y3, 0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            put(p, "Shield_Emitter", sx * 6, kz + sz * 6, y3, 0, 0.7)
    put(p, "Howitzer", -38, -6, 0, 0.3)
    put(p, "Howitzer", 38, -6, 0, -0.3)
    put(p, "Radar", -42, 22, 0, 0.5, 0.9)
    put(p, "Generator", 40, 22, 0, 0)
    put(p, "Fuel_Tank", 32, -20, 0, 0, 0.8)
    put(p, "Container", -34, -24, 0, 0, 0.9)
    put(p, "Crates", 44, 8, 0, 0.3)
    put(p, "Boom_Gate", W / 2 - 0.3, -hz + 7, 0, 0)
    for sx in (-1, 1):
        put(p, "Light_Mast", sx * 8, -hz - 8, 0, 0, 0.9)
        put(p, "Turret", sx * 20, -hz - 8, 0, 0)
        put(p, "Barricade", sx * 30, -hz - 16, 0, sx * 0.2)
    out["Stronghold"] = p
    return out
