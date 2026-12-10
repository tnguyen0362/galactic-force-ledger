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
