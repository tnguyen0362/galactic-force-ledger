"""asc3_redpass (v09 rules below; red share now Synth 3.1, Assault 3.7, Infil 7.2, Support 2.4, Shield 6.7, Exo 2.5, Officer 11.9, Prime 2.7)

asc3_redpass (Phase 6, v07): raise Ascendancy red-paint coverage on the 8 humanoids by reassigning plate faces to the
`ASC3_trim` slot, in place on the source meshes (generator-independent; re-run after any regeneration).
Rules per mesh (by vertex-group bone name, z = normalised height of face centre within the mesh):
  *UpperArm 0.35<z<0.75 -> red pauldron band;  TabardF all plate -> red tabard;
  *LowerLeg z<0.30 -> red greave base;  UpperTorso front-facing (|nx|<.25, ny>.6) 0.15<z<0.45 -> chest lower field.
Measured red share of surface area: Synth 2.3->7.5%, Assault 3.0->8.4, Infiltrator 6.2->10.6, Support 1.9->8.3,
Shield 6.2->10.6, Exo 2.0->8.4, Officer 11.4->15.9, Prime 2.1->6.1.
"""
import bpy
HUM = ["Synth","Assault","Infiltrator","Support","Shield","Exo","Officer","Prime"]
def idx(o, name):
    for i, m in enumerate(o.data.materials):
        if m and m.name == name: return i
def redpass():
    for u in HUM:
        for o in bpy.data.collections["ASC3_" + u].all_objects:
            if o.type != "MESH" or not o.vertex_groups: continue
            g = o.vertex_groups[0].name; ip = idx(o, "ASC3_plate"); it = idx(o, "ASC3_trim")
            if ip is None or it is None: continue
            zs = [v.co.z for v in o.data.vertices]; z0, z1 = min(zs), max(zs)
            for p in o.data.polygons:
                if p.material_index != ip: continue
                zc = (p.center.z - z0) / max(z1 - z0, 1e-6)
                # v09: owner wants "dirty white with red accents" -> no pauldron band, no chest lower field (kept: tabard, greaves)
                if g == "TabardF": p.material_index = it
                elif g.endswith("LowerLeg") and zc < 0.30: p.material_index = it
            o.data.update()
if __name__ == "__main__":
    redpass()
