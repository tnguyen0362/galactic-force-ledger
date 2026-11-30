# Offline approximation of GeographyService.validateSpec for candidate screening.
# Gates (from GeographyService.luau): lz-obj dist 450..1500, obj-ext dist 450..1800,
# route indirectness caps, passableFraction >= 0.45, largestComponent >= 0.75, sites >= 120.
# Anchors: flat pads in the largest connected component; routes: A* on 40-stud passable grid.
import numpy as np, heapq, json
from pathlib import Path

CELL = 4.0
STEP = 10          # 10 native cells = 40-stud validation resolution
PASS_SLOPE = 0.75  # ~37deg infantry limit (TerrainAnalysis.luau)
PAD_SLOPE = 0.22

def slope_grid(h, spacing):
    gz, gx = np.gradient(h, spacing)
    return np.sqrt(gx**2 + gz**2)

def connectivity(passable):
    n = passable.shape[0]
    comp = np.zeros((n, n), dtype=np.int32)
    cur = 0; sizes = {}
    for i in range(n):
        for j in range(n):
            if passable[i, j] and comp[i, j] == 0:
                cur += 1
                stack = [(i, j)]; comp[i, j] = cur; size = 0
                while stack:
                    a, b = stack.pop(); size += 1
                    for da, db in ((1,0),(-1,0),(0,1),(0,-1)):
                        na, nb = a+da, b+db
                        if 0 <= na < n and 0 <= nb < n and passable[na, nb] and comp[na, nb] == 0:
                            comp[na, nb] = cur; stack.append((na, nb))
                sizes[cur] = size
    largest_id = max(sizes, key=sizes.get) if sizes else 0
    return comp, largest_id, sizes.get(largest_id, 0), cur

def astar(passable, start, goal):
    # 4-dir A*, cost 1 per step, diagonal-free (conservative; matches flood-fill connectivity)
    n = passable.shape[0]
    def h(a): return abs(a[0]-goal[0]) + abs(a[1]-goal[1])
    openh = [(h(start), 0, start)]
    dist = {start: 0}
    while openh:
        _, g, cur = heapq.heappop(openh)
        if cur == goal:
            return g
        if g > dist.get(cur, 1e9): continue
        for da, db in ((1,0),(-1,0),(0,1),(0,-1)):
            na, nb = cur[0]+da, cur[1]+db
            if 0 <= na < n and 0 <= nb < n and passable[na, nb]:
                ng = g + 1
                if ng < dist.get((na, nb), 1e9):
                    dist[(na, nb)] = ng
                    heapq.heappush(openh, (ng + h((na, nb)), ng, (na, nb)))
    return None

def validate(grid, label=""):
    n = grid.shape[0]
    hc = grid[::STEP, ::STEP]
    sc = slope_grid(hc, CELL * STEP)
    passable = sc < PASS_SLOPE
    comp, largest_id, largest_size, compcount = connectivity(passable)
    pass_frac = float(passable.mean())
    total_pass = int(passable.sum())
    largest_frac = largest_size / total_pass if total_pass else 0

    # flat pads: slope < PAD_SLOPE and 3x3 locally level, in largest component
    pads = []
    for i in range(1, hc.shape[0]-1):
        for j in range(1, hc.shape[1]-1):
            if sc[i, j] < PAD_SLOPE and comp[i, j] == largest_id:
                nb = hc[i-1:i+2, j-1:j+2]
                if (np.abs(nb - hc[i, j]) < 3).mean() > 0.66:
                    pads.append((i, j))
    studs = CELL * STEP  # 40 studs per coarse cell

    reasons = []
    if pass_frac < 0.45: reasons.append(f"low_traversable_area:{pass_frac:.2f}")
    if largest_frac < 0.75: reasons.append(f"fragmented_traversal:{largest_frac:.2f}")
    if len(pads) < 120: reasons.append(f"few_sites:{len(pads)}")

    best = None
    if len(pads) >= 3:
        # candidate anchors: spread pads across the map — sample diverse subset
        arr = np.array(pads)
        # pick up to 60 well-spread pads (grid-cells subsample) for tractable search
        if len(arr) > 60:
            sel = np.linspace(0, len(arr)-1, 60).astype(int)
            arr = arr[sel]
        pts = [tuple(p) for p in arr]
        # triplet robustness: sample anchor triplets, measure what fraction satisfy ALL
        # route gates. The in-game picker is deterministic but complex; terrain that only
        # passes for one lucky triplet is marginal regardless of picker. >=0.6 robust is
        # the screening bar; <0.3 is a reject; between is a risk flag.
        import random
        random.seed(7)
        tested, passed = 0, 0
        besttuple, bestroutes = None, None
        combos = []
        for a in pts[::2]:
            for b in pts:
                d1 = direct(a, b, studs)
                if not (450 <= d1 <= 1500): continue
                for c in pts:
                    d2 = direct(b, c, studs)
                    if not (450 <= d2 <= 1800): continue
                    if direct(a, c, studs) < 300: continue
                    combos.append((a, b, c, d1, d2))
        random.shuffle(combos)
        for a, b, c, d1, d2 in combos[:40]:
            tested += 1
            r1 = astar(passable, a, b)
            r2 = astar(passable, b, c)
            ok1 = r1 is not None and r1*studs <= max(1400, d1*1.8)
            ok2 = r2 is not None and r2*studs <= max(2000, d2*1.65)
            if ok1 and ok2:
                passed += 1
                if besttuple is None:
                    besttuple = (a, b, c, d1, d2)
                    bestroutes = ((r1 or 0)*studs, (r2 or 0)*studs)
        robust = (passed / tested) if tested else 0
        if tested == 0:
            reasons.append("no_connected_mission_anchors")
        elif robust < 0.3:
            reasons.append(f"fragile_anchors:{robust:.2f}")
        elif robust < 0.6:
            reasons.append(f"risky_anchors:{robust:.2f}")
        if besttuple:
            a, b, c, d1, d2 = besttuple
            best = dict(lz=a, obj=b, ext=c, d1=d1, d2=d2,
                        r1=bestroutes[0], r2=bestroutes[1], robust=robust)
    else:
        reasons.append("no_connected_mission_anchors")

    return dict(label=label, pass_frac=pass_frac, largest_frac=largest_frac,
                components=compcount, pads=len(pads), anchors=best,
                reasons=reasons, valid=len(reasons) == 0)

def direct(a, b, studs):
    return float(np.hypot(a[0]-b[0], a[1]-b[1]) * studs)

if __name__ == "__main__":
    import sys
    g = np.load(sys.argv[1])
    r = validate(g, sys.argv[1])
    print(json.dumps(r, indent=1, default=str))
