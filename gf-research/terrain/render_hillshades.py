import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from pathlib import Path

GRIDS = Path.home() / "galactic-force/gf-research/terrain/grids"
OUT = Path.home() / "galactic-force/gf-research/terrain/renders"
OUT.mkdir(exist_ok=True)
IDS = ["bfh"] + [f"fv{i}" for i in range(1, 10)]

ls = LightSource(azdeg=315, altdeg=45)
fig, axes = plt.subplots(2, 5, figsize=(24, 10))
for ax, fid in zip(axes.flat, IDS):
    h = np.load(GRIDS / f"{fid}.npy")
    hs = ls.hillshade(h, vert_exag=1.0)
    ax.imshow(hs, cmap="gray")
    ax.set_title(fid, fontsize=16)
    ax.axis("off")
    # individual render too
    plt.figure(figsize=(8, 8))
    plt.imshow(hs, cmap="gray")
    plt.axis("off")
    plt.tight_layout(pad=0)
    plt.savefig(OUT / f"{fid}_hillshade.png", dpi=110, bbox_inches="tight", pad_inches=0)
    plt.close()
plt.tight_layout()
plt.savefig(OUT / "contact_sheet.png", dpi=90)
print("renders written to", OUT)
