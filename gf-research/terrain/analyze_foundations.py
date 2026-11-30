# Full gameplay character analysis per foundation.
# Passability mirrors TerrainAnalysis.luau: slope gradient at ~40-stud resolution,
# passable = slope < 0.75 (~37deg infantry limit), flat-pad = slope < 0.22 and locally level.
import numpy as np
from pathlib import Path

GRIDS = Path.home() / "galactic-force/gf-research/terrain/grids"
IDS = ["bfh"] + [f"fv{i}" for i in range(1, 10)]
CELL = 4.0  # studs per sample at native resolution

def slope_grid(h, spacing):
    gz, gx = np.gradient(h, spacing)
    return np.sqrt(gx**2 + gz**2)

def connectivity(passable):
    # iterative flood fill, 4-connectivity, coarse grid so fine perf
    n = passable.shape[0]
    comp = np.zeros((n, n), dtype=np.int32)
    cur = 0
    sizes = {}
    for i in range(n):
        for j in range(n):
            if passable[i, j] and comp[i, j] == 0:
                cur += 1
                stack = [(i, j)]
                comp[i, j] = cur
                size = 0
                while stack:
                    a, b = stack.pop()
                    size += 1
                    for da, db in ((1,0),(-1,0),(0,1),(0,-1)):
                        na, nb = a+da, b+db
                        if 0 <= na < n and 0 <= nb < n and passable[na, nb] and comp[na, nb] == 0:
                            comp[na, nb] = cur
                            stack.append((na, nb))
                sizes[cur] = size
    total = int(passable.sum())
    largest = max(sizes.values()) if sizes else 0
    return total, largest, cur

results = {}
for fid in IDS:
    h = np.load(GRIDS / f"{fid}.npy")
    n = h.shape[0]

    # --- native resolution character ---
    sn = slope_grid(h, CELL)
    flat_frac_native = float((sn < 0.22).mean())
    passable_native = float((sn < 0.75).mean())
    steep = float((sn > 1.5).mean())

    # --- validation mirror: every 10th sample = 40-stud resolution ---
    step = 10
    hc = h[::step, ::step]
    sc = slope_grid(hc, CELL * step)
    passable = sc < 0.75
    total, largest, compcount = connectivity(passable)
    pass_frac = total / passable.size
    largest_frac = (largest / total) if total else 0

    # flat pads at coarse res: slope<0.22 and 3x3 within 3 studs (their site criteria)
    flat = np.zeros_like(passable)
    for i in range(1, hc.shape[0]-1):
        for j in range(1, hc.shape[1]-1):
            nb = hc[i-1:i+2, j-1:j+2]
            if sc[i, j] < 0.22 and (np.abs(nb - hc[i, j]) < 3).mean() > 0.66:
                flat[i, j] = True
    # pad clusters: count via connectivity on flat cells
    ftotal, flargest, fcount = connectivity(flat)

    # --- elevation structure ---
    p = np.percentile(h, [5, 25, 50, 75, 95])
    # valley character: fraction of cells in lowest quartile + how incised (p50-p5 vs p95-p50 asymmetry)
    lowspan = p[2] - p[0]
    highspan = p[4] - p[2]
    # openness proxy: mean horizontal distance to first cell 20+ studs higher (sightline blocker), sampled
    rng = np.random.default_rng(0)
    samples = rng.integers(20, n-20, size=(400, 2))
    dists = []
    for sx, sz in samples:
        best = 9999
        for ang in range(0, 360, 45):  # 8 compass rays, coarse
            dx, dz = np.cos(np.radians(ang)), np.sin(np.radians(ang))
            h0 = h[sx, sz]
            for step in range(2, 200, 4):
                x = int(sx + dx*step); z = int(sz + dz*step)
                if x < 0 or z < 0 or x >= n or z >= n: break
                if h[x, z] > h0 + 20:
                    best = min(best, step*CELL)
                    break
            else:
                best = min(best, 800)  # open beyond 800 studs
        dists.append(best)
    openness = float(np.mean(dists))

    results[fid] = dict(
        relief=float(h.max()-h.min()), mean=float(h.mean()), std=float(h.std()),
        p5=float(p[0]), p50=float(p[2]), p95=float(p[4]),
        flat_native=flat_frac_native, passable_native=passable_native, steep=steep,
        pass_frac=pass_frac, largest_frac=largest_frac, compcount=compcount,
        flatpad_cells=int(ftotal), flatpad_clusters=int(fcount),
        lowspan=float(lowspan), highspan=float(highspan), openness=openness,
    )
    r = results[fid]
    print(f"{fid}: pass% {r['pass_frac']:.2f} largest {r['largest_frac']:.2f} comps {compcount:3d} | "
          f"flat {flat_frac_native:.2f} steep {steep:.2f} | pads {ftotal:5d} in {fcount:3d} clusters | open {openness:.0f} studs")

import json
print(json.dumps(results, indent=1))
Path.home().joinpath("galactic-force/gf-research/terrain/foundation_stats.json").write_text(json.dumps(results, indent=1))
