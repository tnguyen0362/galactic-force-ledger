"""asc3_mobile: downscale each unit's 2048 BC/N/RM to 1024 mobile variants (PIL, box/Lanczos).
Usage: python asc3_mobile.py   (from out_asc3/tex -> tex1024/)
"""
import os
from PIL import Image

TEX = r"C:\Users\tnguy\gf-art-build\blender\out_asc3\tex"
OUT = os.path.join(os.path.dirname(TEX), "tex1024")
ARCHES = ["Synth", "Assault", "Infiltrator", "Support", "Shield", "Exo", "Officer", "Prime", "Hound", "Drone", "Walker"]

os.makedirs(OUT, exist_ok=True)
for a in ARCHES:
    for suf in ("BC", "N", "RM"):
        src = os.path.join(TEX, f"GF_Asc3_{a}_{suf}.png")
        if not os.path.exists(src):
            print("MISSING", src); continue
        im = Image.open(src)
        im2 = im.resize((1024, 1024), Image.LANCZOS)
        dst = os.path.join(OUT, f"GF_Asc3_{a}_{suf}_1024.png")
        im2.save(dst)
        print("MOBILE", dst, os.path.getsize(dst))
print("MOBILEALLDONE")
