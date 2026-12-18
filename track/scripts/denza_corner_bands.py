"""弯心分档对比（项目口径：各车自己找谷点，按距离配对）"""
import csv
import numpy as np


def load(path, tmax=None):
    t, v = [], []
    with open(path, encoding="utf-8-sig") as fh:
        r = csv.reader(fh)
        next(r)
        for row in r:
            try:
                tt, vv = float(row[0]), float(row[1])
            except (ValueError, IndexError):
                continue
            if tmax is not None and tt > tmax + 0.05:
                continue
            t.append(tt); v.append(vv)
    return np.array(t), np.array(v)


def valleys(t, v):
    s = np.zeros_like(t)
    s[1:] = np.cumsum((v[:-1] + v[1:]) / 2 / 3.6 * np.diff(t))
    grid = np.arange(0, s[-1], 10.0)
    dg = np.interp(grid, s, v)
    sm = np.convolve(dg, np.ones(5) / 5, mode="same")
    idx = []
    for i in range(3, len(sm) - 3):
        if sm[i] <= sm[i - 1] and sm[i] <= sm[i - 2] and sm[i] <= sm[i + 1] and sm[i] <= sm[i + 2] and sm[i] < 300:
            if idx and grid[i] - grid[idx[-1]] < 160:
                if sm[i] < sm[idx[-1]]:
                    idx[-1] = i
            else:
                idx.append(i)
    return grid[idx], dg[idx]


td, vd = load("track/denza_5fps.csv")
ts, vs = load("track/su7_5fps.csv", 424.957)
tu, vu = load("track/u9x_5fps.csv", 419.157)
tp, vp = load("publish/assets/_p622/p622_5fps.csv", 382.1)
cars = {"SU7": (ts, vs), "U9X": (tu, vu), "P622": (tp, vp)}
sd, vd_v = valleys(td, vd)
print("Denza valleys", len(sd))
res = {}
for k, (t, v) in cars.items():
    sx, vx = valleys(t, v)
    pairs = []
    for d, dv in zip(sd, vd_v):
        cand = [(abs(x - d), vv) for x, vv in zip(sx, vx) if abs(x - d) < 80]
        if cand:
            pairs.append((d, dv, min(cand)[1]))
    res[k] = pairs
    print(k, "valleys", len(sx), "paired", len(pairs))
    for lo, hi in [(0, 100), (100, 150), (150, 200), (200, 400)]:
        m = [(r) for r in pairs if lo <= r[1] < hi]
        print(f"  {lo}-{hi}: n={len(m):2d} D={np.mean([r[1] for r in m]):5.1f} {k}={np.mean([r[2] for r in m]):5.1f} "
              f"diff={np.mean([r[1]-r[2] for r in m]):+5.1f} wins={sum(1 for r in m if r[1]>r[2])}/{len(m)}")
    print("  overall mean diff", round(np.mean([r[1]-r[2] for r in pairs]), 1))
