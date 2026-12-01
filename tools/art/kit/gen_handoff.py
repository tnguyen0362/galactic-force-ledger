import re, os
D = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in ("bk_pieces_v1.py", "bk_pieces_v1b.py"):
    for m in re.finditer(r'@piece\("(\w+)",\s*"(\w+)",\s*"([^"]*)"\)', open(os.path.join(D, f), encoding="utf-8").read()):
        rows.append(m.groups())
fam = {}
for f, n, d in rows:
    fam.setdefault(f, []).append((n, d))
K = r"C:\Users\tnguy\galactic-force\tools\art\kit"
out = ["# BASEKIT v1 handoff\n",
       r"Blend: `C:\Users\tnguy\gf-art-build\blender\basekit\basekit_v1.blend` (rollback: basekit_v0.blend, 23 pieces).",
       f"Total: 23 original + {len(rows)} new = {23 + len(rows)} Kit_BK pieces. New pieces are blockout-grade (cuboid/cylinder), exported to out_kit as GF_BK_<name>.glb, NOT yet uploaded to Roblox or installed.\n",
       "## Rules (do not break)",
       "- Module: W 14.28 (X) x T 1.4 (Y) x H 10 (Z). Fractions allowed (half 7.14, half-height 5). Pivot = bottom-centre at the root EMPTY origin. Do not change footprints/pivots: damage/variant pieces must match their base piece footprint.",
       "- Each piece = root EMPTY named exactly the piece name, with parented cuboid/cylinder meshes (loc 0, verts in root space).",
       "- Materials: BK_Panel=PLATE, BK_Frame=FRAME, BK_Hazard=HAZARD, BK_Navy=ROOF, BK_Glass=GLASS, BK_Soil=CONCRETE strips; BK_Glow/BK_Cyan -> separate Glow object (Neon). Part names containing vent/grille/louvre get the VENT strip.",
       "- Atlas ids: BC_v3 70699179471119, N 77699624816558, R 122940078634629, M 92499342026501.\n",
       "## Commands (live Blender via MCP only, never blender -b)",
       "```python",
       f"exec(open(r'{K}\\bk_pieces_v1.py').read())",
       f"exec(open(r'{K}\\bk_pieces_v1b.py').read())",
       "build_family('walls')   # rebuilds that family's roots",
       f"exec(open(r'{K}\\bk_bake.py').read())",
       "build_piece('Wall_Half'); export_piece('Wall_Half')   # -> out_kit/GF_BK_<name>.glb",
       f"exec(open(r'{K}\\bk_shot.py').read())",
       "shot(['Wall_Half','Wall_Low'], out_png)   # contact-sheet preview",
       "```",
       "Next: heavy polish (detail, atlas cells), upload GLBs, extend bk_manifest.csv, run install_bk.luau into both places' ServerStorage.GF.Art.\n",
       "## Pieces"]
for f, l in fam.items():
    out.append(f"\n### {f} ({len(l)})")
    for n, d in l:
        out.append(f"- `{n}` - {d}")
open(os.path.join(D, "BASEKIT_V1_HANDOFF.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(rows))
