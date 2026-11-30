# Tactical geometry analysis: what the geographic inventory doesn't measure.
# Per foundation: exposure fields, overwatch positions, approach lanes, dead ground.
# Grid units: studs (game scale, 4 studs/cell).
import numpy as np
from scipy.ndimage import maximum_filter, label

def los_blocked(h, x0, z0, x1, z1, eye=1.7):
    """True if line of sight between two points is blocked by terrain.
    Coordinates in grid cells. eye height in studs / CELL converted by caller."""
    n = int(max(abs(x1-x0), abs(z1-z0))) + 1
    if n < 2: return False
    xs = np.linspace(x0, x1, n); zs = np.linspace(z0, z1, n)
    xi = np.clip(np.round(xs).astype(int), 0, h.shape[1]-1)
    zi = np.clip(np.round(zs).astype(int), 0, h.shape[0]-1)
    hs = h[zi, xi]
    h0 = h[int(round(z0)), int(round(x0))] + eye
    h1 = h[int(round(z1)), int(round(x1))] + eye
    line = np.linspace(h0, h1, n)
    # blocked if interior terrain rises above the sight line (skip endpoints)
    return bool(np.any(hs[1:-1] > line[1:-1] + 0.5))

def sightline_exposure(h, px, pz, rings=((50, 8), (100, 12), (200, 16)), cell=4.0):
    """Fraction of sample positions on radius rings (studs) with clear LOS to (px,pz)."""
    vis, tot = 0, 0
    for radius_studs, count in rings:
        r = radius_studs / cell
        for k in range(count):
            a = 2*np.pi*k/count
            x1 = np.clip(px + r*np.cos(a), 0, h.shape[1]-1)
            z1 = np.clip(pz + r*np.sin(a), 0, h.shape[0]-1)
            tot += 1
            if not los_blocked(h, px, pz, x1, z1):
                vis += 1
    return vis / max(tot, 1)

def overwatch_positions(h, px, pz, min_elev=15.0, radius_studs=400.0, cell=4.0):
    """Count of positions within radius that are >=min_elev above target with clear LOS."""
    r = int(radius_studs / cell)
    z0, z1 = max(0, int(pz-r)), min(h.shape[0], int(pz+r+1))
    x0, x1 = max(0, int(px-r)), min(h.shape[1], int(px+r+1))
    count = 0
    target_h = h[int(round(pz)), int(round(px))]
    step = 2  # sample every other cell for speed
    for zz in range(z0, z1, step):
        for xx in range(x0, x1, step):
            if h[zz, xx] - target_h >= min_elev:
                if not los_blocked(h, px, pz, xx, zz):
                    count += 1
    return count

def approach_lanes(h, px, pz, max_r_studs=600.0, cell=4.0, slope_limit=0.75, directions=32):
    """Cast rays outward; measure distance until sustained impassable slope. Returns
    (mean penetration fraction, number of open corridors after 60% threshold)."""
    open_count = 0
    pens = []
    for k in range(directions):
        a = 2*np.pi*k/directions
        steps = int(max_r_studs / cell / 2)
        blocked_at = steps
        for s in range(1, steps):
            x = px + 2*s*np.cos(a); z = pz + 2*s*np.sin(a)
            xi, zi = int(round(x)), int(round(z))
            if xi < 1 or zi < 1 or xi >= h.shape[1]-1 or zi >= h.shape[0]-1:
                blocked_at = s; break
            # local slope estimate
            gx = (h[zi, xi+1] - h[zi, xi-1]) / (2*cell)
            gz = (h[zi+1, xi] - h[zi-1, xi]) / (2*cell)
            if (gx*gx + gz*gz) ** 0.5 > slope_limit:
                # confirm sustained: check next sample too
                x2 = px + 2*(s+1)*np.cos(a); z2 = pz + 2*(s+1)*np.sin(a)
                xi2, zi2 = int(round(x2)), int(round(z2))
                if 1 <= xi2 < h.shape[1]-1 and 1 <= zi2 < h.shape[0]-1:
                    gx2 = (h[zi2, xi2+1] - h[zi2, xi2-1]) / (2*cell)
                    gz2 = (h[zi2+1, xi2] - h[zi2-1, xi2]) / (2*cell)
                    if (gx2*gx2 + gz2*gz2) ** 0.5 > slope_limit:
                        blocked_at = s; break
        pen = blocked_at / steps
        pens.append(pen)
        if pen >= 0.6: open_count += 1
    return float(np.mean(pens)), open_count

def tactical_profile(h, px, pz, cell=4.0):
    exp200 = sightline_exposure(h, px, pz, rings=((200, 16),), cell=cell)
    ow = overwatch_positions(h, px, pz, cell=cell)
    pen, lanes = approach_lanes(h, px, pz, cell=cell)
    return dict(exposure=exp200, overwatch=ow, penetration=pen, lanes=lanes)
