"""asc3_cleanup (v09): remove old-generator fins/emblem prongs that are NOT in the owner's reference sheet, in place on the 8 humanoid source meshes.
Reference trooper has no shoulder fins and no central chest spike (the 'A' insignia is painted in asc3_bake.post_process).
Rules (loose mesh islands, bmesh):
  UpperTorso : thin islands (<=12 faces) with |x|<0.08, y>0.10, 1.2<z<1.6   -> old pronged emblem
  *UpperArm  : islands <=12 faces, thickness<0.05, max extent>0.15                -> shoulder fins
  *Foot      : thin islands (<=20 faces, <0.04 thick) that reach z>0.17 (gen 'ankle armour wings') -> pointed ankle fins
Idempotent; run before baking, then save the .blend."""
import bpy, bmesh
HUM = ["Synth","Assault","Infiltrator","Support","Shield","Exo","Officer","Prime"]
def islands(bm):
    seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                w = e.other_vert(x)
                if w.index not in seen: seen.add(w.index); st.append(w)
        out.append(comp)
    return out
def cleanup():
    removed = {}
    for u in HUM:
        for o in bpy.data.collections["ASC3_" + u].all_objects:
            if o.type != "MESH" or "Glow" in o.name: continue
            kind = "torso" if o.name.endswith("|UpperTorso") else "arm" if o.name.endswith("UpperArm") else "foot" if o.name.endswith("Foot") else None
            if not kind: continue
            bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); kill = []
            for comp in islands(bm):
                xs = [v.co.x for v in comp]; ys = [v.co.y for v in comp]; zs = [v.co.z for v in comp]
                d = sorted([max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)])
                cx, cy, cz = sum(xs)/len(xs), sum(ys)/len(ys), sum(zs)/len(zs)
                nf = len({f.index for v in comp for f in v.link_faces})
                if kind == "torso" and nf <= 12 and abs(cx) < 0.08 and cy > 0.10 and 1.2 < cz < 1.6: kill += comp
                elif kind == "arm" and nf <= 12 and d[0] < 0.05 and d[2] > 0.15: kill += comp
                elif kind == "foot" and nf <= 20 and d[0] < 0.04 and max(zs) > 0.17 and min(zs) > 0.085: kill += comp
            if kill:
                bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(o.data); o.data.update()
                removed[o.name] = len(kill)
            bm.free()
    return removed
if __name__ == "__main__":
    print(cleanup())


# ---- v10 red-accent restraint (reference sheet: red only on pauldrons, visor, insignia, glow) ----
# slot indices follow the ASC3 material order: suit0 plate1 trim2 strap3 skin4 dark5
RED_RECLASS = {"UpperLeg": 5, "LowerLeg": 5, "LowerTorso": 5, "UpperTorso": 5, "TabardF": 1}


def redtone():
    import bpy
    moved = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or "|" not in o.name:
            continue
        key = o.name.split("|", 1)[1]
        key = key.replace("Left", "").replace("Right", "")
        if key not in RED_RECLASS:
            continue
        ti = [i for i, s in enumerate(o.material_slots) if s.material and "trim" in s.material.name]
        if not ti:
            continue
        n = 0
        for p in o.data.polygons:
            if p.material_index in ti:
                p.material_index = RED_RECLASS[key]
                n += 1
        o.data.update()
        moved[o.name] = n
    return moved


def flatten_pauldron_apex():
    """Pauldron lames converge on a thin apex (x~0.47, |y|<.06, z>1.55) that reads as a shoulder fin; push it down."""
    import bpy
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.endswith("UpperArm") or "|" not in o.name:
            continue
        for v in o.data.vertices:
            if abs(v.co.x) > 0.44 and abs(v.co.x) < 0.52 and abs(v.co.y) < 0.065 and v.co.z > 1.55:
                v.co.z = 1.53
                n += 1
        o.data.update()
    return n


def leg_and_pauldron_v12():
    """v12: thigh dark slivers->plate; pauldron islands x1.3 (+outward); delete small leg detail islands
    (ladder bars <=10 faces, thigh front slit <=14 faces, ankle strap <=24 faces low on shin) -> clean ceramic legs like the sheet."""
    import bpy, bmesh
    from mathutils import Vector
    H = ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime")

    def islands(bm):
        seen = set()
        for v in bm.verts:
            if v.index in seen:
                continue
            st = [v]; seen.add(v.index); c = []
            while st:
                x = st.pop(); c.append(x)
                for e in x.link_edges:
                    w = e.other_vert(x)
                    if w.index not in seen:
                        seen.add(w.index); st.append(w)
            yield c
    for o in bpy.data.objects:
        if o.type != "MESH" or "|" not in o.name or o.name.split("|")[0] not in H:
            continue
        nm = o.name.split("|")[1]
        if nm.endswith("UpperLeg"):
            for p in o.data.polygons:
                if p.material_index == 5 and p.area < 0.004:
                    p.material_index = 1
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); kill = []
        for c in islands(bm):
            nf = len({f.index for q in c for f in q.link_faces})
            cen = sum((q.co for q in c), Vector()) / len(c)
            if nm.endswith("UpperArm") and cen.z > 1.25 and len(c) > 20:
                for q in c:
                    q.co = cen + (q.co - cen) * 1.3 + Vector((0.04 * (1 if cen.x > 0 else -1), 0, 0.03))
            if nm.endswith("Leg") and nf <= 10:
                kill += c
            elif nm.endswith("UpperLeg") and nf <= 14 and cen.y > 0.1:
                kill += c
            elif nm.endswith("LowerLeg") and nf <= 24 and cen.z < 0.35 and cen.y > 0.1:
                kill += c
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(o.data); bm.free(); o.data.update()


def pauldron_ceramic():
    """v13: large suit/strap/dark faces on pauldron region (z>1.2) of *UpperArm -> plate (ceramic) so pauldrons read off-white with red inserts."""
    import bpy
    H = ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime")
    for o in bpy.data.objects:
        if o.type != "MESH" or "|" not in o.name or o.name.split("|")[0] not in H or not o.name.endswith("UpperArm"):
            continue
        for p in o.data.polygons:
            if p.center.z > 1.2 and p.material_index in (0, 3, 5) and p.area > 0.004:
                p.material_index = 1
        o.data.update()


def chamfer_v14():
    """v14 (after pauldron_ceramic): drop thigh inner strap + dark ankle wedges, flatten jagged shin-plate bottom
    (verts y>.06,z<.30 -> z=.30), then 12 mm chamfer on hard ceramic/trim edges (>35 deg, >4 cm) for the sheet's chunky chamfered plates."""
    import bpy, bmesh, math
    H = ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime")
    for o in bpy.data.objects:
        if o.type != "MESH" or "|" not in o.name or o.name.split("|")[0] not in H:
            continue
        nm = o.name.split("|")[1]
        bm = bmesh.new(); bm.from_mesh(o.data)
        kill = []
        for f in bm.faces:
            c = f.calc_center_median()
            if nm.endswith("LowerLeg") and f.material_index == 5 and c.z < 0.3 and c.y > 0.05:
                kill.append(f)
            if nm.endswith("UpperLeg") and f.material_index == 3 and abs(c.x) < 0.06 and c.z > 0.6:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
        if nm.endswith("LowerLeg"):
            for v in bm.verts:
                if v.co.y > 0.06 and v.co.z < 0.30 and v.co.z > 0.12:
                    v.co.z = 0.30
        if any(nm.endswith(k) for k in ("UpperTorso", "UpperArm", "LowerArm", "UpperLeg", "LowerLeg", "Head")):
            edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(35)
                     and all(f.material_index in (0, 1, 2) for f in e.link_faces) and e.calc_length() > 0.04]
            if edges:
                bmesh.ops.bevel(bm, geom=edges, offset=0.012, segments=1, affect='EDGES', profile=0.5, clamp_overlap=True)
        bm.to_mesh(o.data); bm.free(); o.data.update()


def foot_fins_v14():
    """v14: remove remaining ankle fin islands on every humanoid foot (18-face thin plate islands, x-extent<0.06, z 0.08-0.23)."""
    import bpy, bmesh
    H = ("Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime")
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or "|" not in o.name or o.name.split("|")[0] not in H or not o.name.endswith("Foot"):
            continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = set(); kill = []
        for v in bm.verts:
            if v.index in seen:
                continue
            st = [v]; seen.add(v.index); c = []
            while st:
                x = st.pop(); c.append(x)
                for e in x.link_edges:
                    w = e.other_vert(x)
                    if w.index not in seen:
                        seen.add(w.index); st.append(w)
            nf = len({f.index for q in c for f in q.link_faces})
            xs = [q.co.x for q in c]; zs = [q.co.z for q in c]
            if nf <= 20 and max(xs) - min(xs) < 0.06 and min(zs) > 0.07 and max(zs) < 0.30:
                kill += c; n += 1
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(o.data); bm.free(); o.data.update()
    return n
