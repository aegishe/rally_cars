"""弯心速度：每车在角区 ±100m 内的最低速（修正旧版在腾势谷点位置直接插值的偏置）"""
import csv
import numpy as np
from scipy.signal import find_peaks

WIN = 10  # ±10 * 10m = ±100m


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


def grid_of(t, v):
    s = np.zeros_like(t)
    s[1:] = np.cumsum((v[:-1] + v[1:]) / 2 / 3.6 * np.diff(t))
    grid = np.arange(0, s[-1], 10.0)
    return grid, np.interp(grid, s, v)


td, vd = load("track/denza_5fps.csv")
ts, vs = load("track/su7_5fps.csv", 424.957)
tu, vu = load("track/u9x_5fps.csv", 419.157)
gd, gvd = grid_of(td, vd); gs, gvs = grid_of(ts, vs); gu, gvu = grid_of(tu, vu)
end = min(gd[-1], gs[-1], gu[-1])
grid = np.arange(0, end, 10.0)
D = np.interp(grid, gd, gvd); S = np.interp(grid, gs, gvs); U = np.interp(grid, gu, gvu)
sm = np.convolve(D, np.ones(5) / 5, mode="same")
idx, _ = find_peaks(-sm, prominence=8, distance=12)
idx = [i for i in idx if 5 < i < len(grid) - 5]

rows = []
for i in idx:
    a, b = max(0, i - WIN), min(len(grid), i + WIN + 1)
    d, s, u = D[a:b].min(), S[a:b].min(), U[a:b].min()
    band = "<100" if d < 100 else ("100-150" if d < 150 else ("150-200" if d < 200 else ">200"))
    rows.append((grid[i], d, s, u, band))

with open("track/denza_corner_speeds.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["s_m", "Denza", "SU7", "U9X", "band"])
    for r in rows:
        w.writerow([f"{r[0]:.0f}", f"{r[1]:.0f}", f"{r[2]:.0f}", f"{r[3]:.0f}", r[4]])

for band in ["<100", "100-150", "150-200", ">200"]:
    rr = [r for r in rows if r[4] == band]
    dd = [r[1] for r in rr]; ss = [r[2] for r in rr]; uu = [r[3] for r in rr]
    print(f"{band}: n={len(rr)} D={np.mean(dd):.1f} SU7={np.mean(ss):.1f} U9X={np.mean(uu):.1f} "
          f"D-S={np.mean(np.array(dd)-ss):+.1f} D-U={np.mean(np.array(dd)-uu):+.1f} winsS={sum(1 for a,b in zip(dd,ss) if a>b)}/{len(rr)}")
print("total", len(rows))
