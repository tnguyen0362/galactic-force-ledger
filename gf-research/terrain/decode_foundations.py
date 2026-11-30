# Geogen foundation inventory: decode the baked heightfields offline and measure what they are.
# Mirrors the Luau decode in GeographyService.luau exactly: custom base85, big-endian u32 groups,
# row-major grid with col0 absolute uint16LE then signed byte deltas (escape 127 = absolute next).
import re, struct, sys
import numpy as np
from pathlib import Path

DATA = Path.home() / "galactic-force/game-mirror/playtest1_current/ServerScriptService/GF/Bake/Data"
B85 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~"
REV = {c: i for i, c in enumerate(B85)}
N = 1250
BASE, QUANT, CELL = 24.0, 0.25, 4.0

def load_payload(prefix):
    parts = []
    for i in range(36):
        f = DATA / f"{prefix}_d{i:02d}.luau"
        m = re.search(r'return "([^"]+)"', f.read_text(encoding="utf-8"), re.S)
        if not m:
            raise ValueError(f"no payload in {f}")
        parts.append(m.group(1))
    return "".join(parts)

def b85decode(s):
    out = bytearray()
    for i in range(0, len(s) - 4, 5):
        v = 0
        for c in s[i:i+5]:
            v = v * 85 + REV[c]
        out += struct.pack(">I", v & 0xFFFFFFFF)
    return bytes(out)

def decode_grid(prefix):
    packed = b85decode(load_payload(prefix))
    grid = np.zeros((N, N), dtype=np.uint16)
    pp = 0
    for r in range(N):
        row = np.zeros(N, dtype=np.uint16)
        prev = 0
        for c in range(N):
            if c == 0:
                v = struct.unpack_from("<H", packed, pp)[0]; pp += 2
            else:
                b = packed[pp]; pp += 1
                if b == 127:
                    v = struct.unpack_from("<H", packed, pp)[0]; pp += 2
                else:
                    d = b if b < 128 else b - 256
                    v = (prev + d) & 0xFFFF
            row[c] = v
            prev = v
        grid[r] = row
    return BASE + grid.astype(np.float32) * QUANT

if __name__ == "__main__":
    ids = sys.argv[1:] or ["bfh"] + [f"fv{i}" for i in range(1, 10)]
    out = Path.home() / "galactic-force/gf-research/terrain/grids"
    out.mkdir(parents=True, exist_ok=True)
    for fid in ids:
        try:
            h = decode_grid(fid)
            np.save(out / f"{fid}.npy", h)
            print(f"{fid}: decoded {h.shape} elev range {h.min():.1f}..{h.max():.1f}")
        except FileNotFoundError as e:
            print(f"{fid}: MISSING ({e})")
