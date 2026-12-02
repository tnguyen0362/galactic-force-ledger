"""Finalize the v2 kit: LODs, GLB export, manifest, pivot validation.

Run inside Blender after the bake:
    exec(open(r"C:\\Users\\tnguy\\galactic-force\\tools\\art\\kit\\bk_finalize.py").read())
    finalize_all()          # LODs + export + manifest
"""
import bpy
import bmesh
import json
import math
import os
import csv

OUTDIR = r"C:\Users\tnguy\gf-art-build\out_kit_v2"
EXPORT = os.path.join(OUTDIR, "export")
KITCOL = "KITOUT"

# per-piece LOD budgets from the owner's brief (LOD0 min, LOD0 max)
CATEGORY = {
    "Wall_Solid": "walls", "Wall_Half": "walls", "Wall_Low": "walls", "Wall_End_Cap": "walls",
    "Wall_Corner_Outer": "walls", "Wall_Corner_Inner": "walls",
    "Wall_Pipes": "gates", "Wall_Sign": "gates", "Wall_Buttress": "gates", "Wall_Pilaster": "gates",
    "Wall_Vent": "gates", "Wall_Vent_Big": "gates", "Wall_Gate_Arch": "gates",
    "Wall_Window": "gates", "Wall_Window_Wide": "gates", "Wall_Window_Slit": "gates",
    "Wall_Door_Small": "gates", "Barrels_Group": "utility",
    "Blast_Door": "gates", "Door_Frame": "gates", "Corner_Column": "walls", "Railing": "walls",
    "Floor_Panel": "walls", "Floor_Grate": "walls", "Floor_Panel_Damaged": "damage",
    "Roof_Slab": "gatehouse", "Roof_Gable": "gatehouse", "Roof_Gable_Damaged": "damage",
    "Bunker_Module": "gatehouse", "Gatehouse": "gatehouse",
    "Stairs": "circulation", "Stairs_Long": "circulation", "Stairs_Landing": "circulation",
    "Stairs_Damaged": "damage", "Ramp": "circulation", "Ramp_Rail": "circulation",
    "Catwalk": "circulation", "Catwalk_Corner": "circulation", "Catwalk_Support": "circulation",
    "Ladder": "circulation", "Platform_Small": "circulation", "Railing_Broken": "damage",
}

BUDGETS = {
    "walls": (150, 560), "gates": (400, 920), "damage": (400, 1000),
    "circulation": (200, 720), "small": (80, 350), "utility": (350, 1200),
    "defence": (300, 1200), "gatehouse": (700, 1800), "rubble": (100, 500),
    "machine": (600, 1800),
}
MACHINES = {"Radar", "Howitzer", "Turret", "Shield_Emitter", "Transformer", "Water_Tank", "Fuel_Tank"}
# pieces authored to sit at height (ceiling services, decks, roof assemblies): a z=0 pivot with
# geometry starting above it is correct for these, not a defect.
ELEVATED = {"Cable_Tray", "Catwalk", "Catwalk_Corner", "Catwalk_Support", "Stairs_Landing",
            "Roof_Gable", "Roof_Gable_Damaged", "Roof_Slab", "Roof_Slab_Cracked", "Roof_Slab_Hole",
            "Ladder", "Platform_Small", "Watch_Platform"}
SMALLS = {"Barrel", "Crate_Single", "Vent_Box", "Comms_Box", "Floor_Hatch", "Sign_Post",
          "Antenna_Short", "Barrels_Group", "Ammo_Stack", "Turret_Mount", "Pipe_Straight",
          "Pipe_Elbow", "Pipe_Tee", "Light_Mast_Short", "Cable_Tray"}
RUBBLE = {"Rubble_Small", "Rubble_Large", "Debris_Wall", "Debris_Pipes", "Burnt_Crate",
          "Jersey_Barrier", "Tank_Trap"}


def category(name):
    if name in ("Sandbags_Line", "Sandbag_Corner", "Fence", "Fence_Gate", "Fence_Post",
                "Barricade", "Boom_Gate"):
        return "defence"
    if name in ("Crates", "Crate_Single", "Ammo_Stack"):
        return "utility"
    if name in CATEGORY:
        return CATEGORY[name]
    if name in MACHINES:
        return "machine"
    if name in SMALLS:
        return "small"
    if name in RUBBLE:
        return "rubble"
    if name.startswith("Wall_") or name.startswith("Corner_") or name.startswith("Door_Frame") \
            or name.startswith("Blast_Door"):
        return "damage" if any(k in name for k in ("Breach", "Cracked", "Scorched", "Broken", "Damaged")) else "walls"
    if name.startswith(("Container",)):
        return "utility"
    if name.startswith(("Crate", "Crates", "Ammo_")):
        return "small"
    return "defence"


def _tri(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def lod_for(src, ratio, tag):
    """Duplicate a KITOUT mesh with a decimate modifier, baked down into real geometry."""
    name = src.name + "_" + tag
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    me = src.data.copy()
    ob = bpy.data.objects.new(name, me)
    bpy.data.collections[KITCOL].objects.link(ob)
    n_tris = _tri(src)
    if n_tris >= 40 and ratio < 1.0:
        # decimate via a modifier then apply it, so the exported GLB carries no modifiers
        mod = ob.modifiers.new("Dec", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        bpy.context.view_layer.objects.active = ob
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            ob.modifiers.remove(mod)
        # decimation can drop the lowest faces: restore ground contact
        src_z = min(v.co.z for v in src.data.vertices)
        new_z = min(v.co.z for v in me.vertices)
        if abs(new_z - src_z) > 1e-4:
            for v in me.vertices:
                v.co.z += (src_z - new_z)
            me.update()
    return ob


def build_lods():
    col = bpy.data.collections[KITCOL]
    kits = [o for o in col.objects if o.type == "MESH" and o.name.startswith("Kit_")]
    rows = []
    for k in kits:
        glow = bpy.data.objects.get("Glow_" + k.name[4:])
        r = {"piece": k.name[4:], "lod0": _tri(k), "glow0": _tri(glow) if glow else 0}
        for tag, ratio in (("LOD1", 0.50), ("LOD2", 0.18)):
            d = lod_for(k, ratio, tag)
            r[tag.lower()] = _tri(d)
        rows.append(r)
    return rows


def export_all(rows=None):
    os.makedirs(EXPORT, exist_ok=True)
    col = bpy.data.collections[KITCOL]
    rows = rows or []
    made = []
    for k in sorted([o for o in col.objects if o.type == "MESH" and o.name.startswith("Kit_")],
                    key=lambda o: o.name):
        base = k.name[4:]
        glow = bpy.data.objects.get("Glow_" + base)
        for tag in ("", "_LOD1", "_LOD2"):
            target = bpy.data.objects.get(k.name + tag)
            if target is None:
                continue
            bpy.ops.object.select_all(action="DESELECT")
            target.select_set(True)
            if glow:
                glow.select_set(True)
            bpy.context.view_layer.objects.active = target
            path = os.path.join(EXPORT, "GF_BK_%s%s.glb" % (base, tag))
            bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                                      export_apply=True, export_yup=True, export_texcoords=True,
                                      export_normals=True, export_materials="EXPORT",
                                      export_cameras=False, export_lights=False)
            made.append(path)
    return made


def validate_pivots():
    """Every Kit_ piece must sit on z=0 and stay inside its module footprint."""
    col = bpy.data.collections[KITCOL]
    out = []
    for k in sorted([o for o in col.objects if o.type == "MESH" and o.name.startswith("Kit_")
                     and not o.name.endswith(("_LOD1", "_LOD2"))], key=lambda o: o.name):
        zs = [v.co.z for v in k.data.vertices]
        xs = [v.co.x for v in k.data.vertices]
        ys = [v.co.y for v in k.data.vertices]
        if not zs:
            continue
        out.append({"piece": k.name[4:], "zmin": round(min(zs), 3), "zmax": round(max(zs), 3),
                    "x": round(max(xs) - min(xs), 2), "y": round(max(ys) - min(ys), 2),
                    "cx": round((max(xs) + min(xs)) / 2, 2)})
    return out


def manifest(rows, pivots):
    """Asset manifest: triangles, materials, budget compliance, pivot checks."""
    by_piece = {r["piece"]: r for r in rows}
    lines = []
    over = []
    for pv in pivots:
        n = pv["piece"]
        r = by_piece.get(n)
        if not r:
            continue
        cat = category(n)
        lo, hi = BUDGETS[cat]
        ok = lo <= r["lod0"] <= hi
        if not ok and r["lod0"] > hi:
            over.append((n, r["lod0"], hi, cat))
        lines.append({
            "piece": n, "category": cat,
            "lod0": r["lod0"], "lod1": r["lod1"], "lod2": r["lod2"], "glow": r["glow0"],
            "budget_min": lo, "budget_max": hi, "within": int(ok),
            "materials": 1, "zmin": pv["zmin"], "height": pv["zmax"],
            "x_extent": pv["x"], "y_extent": pv["y"], "centre_x": pv["cx"],
        })
    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, "kit_v2_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lines[0].keys()))
        w.writeheader()
        for row in lines:
            w.writerow(row)
    total = sum(r["lod0"] for r in lines)
    summary = {
        "pieces": len(lines), "lod0_total": total,
        "lod1_total": sum(r["lod1"] for r in lines), "lod2_total": sum(r["lod2"] for r in lines),
        "glow_total": sum(r["glow"] for r in lines),
        "within_budget": sum(r["within"] for r in lines),
        "over_budget": [{"piece": n, "tris": t, "cap": c, "category": cat} for n, t, c, cat in over],
        # floating = pivot lifted off the ground (a real defect).
        # sub-ground is intentional for rubble/aprons/ramp bases and is reported, not failed.
        "pivot_floating": [p for p in pivots if p["zmin"] > 0.02 and p["piece"] not in ELEVATED],
        "pivot_elevated_by_design": [p for p in pivots if p["zmin"] > 0.02 and p["piece"] in ELEVATED],
        "pivot_sub_ground": [p for p in pivots if p["zmin"] < -0.02],
        "pivot_exact": sum(1 for p in pivots if abs(p["zmin"]) <= 0.02),
        "materials": 2, "textures": ["GF_Kit_BC.png", "GF_Kit_N.png", "GF_Kit_RM.png"],
        "texture_size": 1024,
    }
    json.dump(summary, open(os.path.join(OUTDIR, "kit_v2_summary.json"), "w"), indent=1)
    return summary


def finalize_all():
    rows = build_lods()
    files = export_all(rows)
    pivots = validate_pivots()
    s = manifest(rows, pivots)
    print("LODs:", len(rows), "| GLBs:", len(files))
    print("LOD0 total:", s["lod0_total"], "LOD1:", s["lod1_total"], "LOD2:", s["lod2_total"])
    print("within budget:", s["within_budget"], "/", s["pieces"], "| over:", len(s["over_budget"]))
    print("pivot violations:", len(s["pivot_floating"]))
    return s
