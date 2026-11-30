# Driver: tactical profile of candidate objective sites across all 12 foundations.
import numpy as np, json, time, sys
sys.path.insert(0, r'C:\Users\tnguy\galactic-force\gf-research\terrain')
from decode_foundations import decode_grid
from tactical_analysis import tactical_profile
from scipy.ndimage import uniform_filter

def downsample(h, target=250):
    n = h.shape[0]; f = n // target
    return h[:target*f, :target*f].reshape(target, f, target, f).mean(axis=(1,3)), f

def flat_pads(h, cell):
    """Find flat low-slope pads like TerrainAnalysis does; return top candidate centers."""
    gz, gx = np.gradient(h, cell)
    slope = np.sqrt(gx**2 + gz**2)
    flat = uniform_filter((slope < 0.22).astype(float), size=5)
    cand = []
    n = h.shape[0]
    for z in range(8, n-8, 8):
        for x in range(8, n-8, 8):
            if flat[z, x] > 0.6:
                # prefer interior (game prefers inner sites)
                edge = min(x, z, n-x, n-z) / (n/2)
                cand.append((flat[z,x] * (0.5 + 0.5*edge), x, z))
    cand.sort(reverse=True)
    # dedupe by separation
    picked = []
    for score, x, z in cand:
        if all((x-px)**2 + (z-pz)**2 > (40)**2 for _, px, pz in picked):
            picked.append((score, x, z))
        if len(picked) >= 12: break
    return picked

results = {}
t0 = time.time()
for fid in ["fv1","fv2","fv3","fv4","fv5","fv6","fv7","fv8","fv9","fv10","fv11","fv12"]:
    hf = decode_grid(fid)
    h, factor = downsample(hf, 250)
    cell = 4.0 * factor  # studs per downsampled cell
    pads = flat_pads(h, cell)
    profs = []
    for score, x, z in pads:
        p = tactical_profile(h, x, z, cell=cell)
        p['x'], p['z'] = int(x*factor), int(z*factor)  # full-res coords for mapping
        profs.append(p)
    arr = lambda k: [p[k] for p in profs]
    results[fid] = dict(
        sites=len(profs),
        exposure_mean=float(np.mean(arr('exposure'))),
        exposure_min=float(np.min(arr('exposure'))),
        overwatch_mean=float(np.mean(arr('overwatch'))),
        overwatch_max=int(np.max(arr('overwatch'))),
        lanes_mean=float(np.mean(arr('lanes'))),
        lanes_min=int(np.min(arr('lanes'))),
        pen_mean=float(np.mean(arr('penetration'))),
        profiles=profs[:6],
    )
    print(f"{fid}: {len(profs)} pads | exposure {results[fid]['exposure_mean']:.2f} (min {results[fid]['exposure_min']:.2f}) | overwatch {results[fid]['overwatch_mean']:.0f} (max {results[fid]['overwatch_max']}) | lanes {results[fid]['lanes_mean']:.1f} | pen {results[fid]['pen_mean']:.2f}  [{time.time()-t0:.0f}s]")

json.dump(results, open(r'C:\Users\tnguy\galactic-force\gf-research\terrain\tactical_stats.json','w'), indent=1)
print("saved tactical_stats.json")
