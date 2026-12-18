"""腾势 Z 车载 vs SU7 Ultra / U9X：距离域全圈对照 + 44 车回归定位"""
import csv
import numpy as np
from scipy.signal import find_peaks

OFFICIAL = {"denza": 410.964, "su7": 424.957, "u9x": 419.157}


def load(path, tmax=None):
    ts, vs = [], []
    with open(path, encoding="utf-8-sig") as fh:
        r = csv.reader(fh)
        next(r)
        for row in r:
            try:
                t, v = float(row[0]), float(row[1])
            except (ValueError, IndexError):
                continue
            if tmax is not None and t > tmax + 0.05:
                continue
            ts.append(t)
            vs.append(v)
    return np.array(ts), np.array(vs)


def dist(t, v):
    s = np.zeros_like(t)
    s[1:] = np.cumsum((v[:-1] + v[1:]) / 2 / 3.6 * np.diff(t))
    return s


td, vd = load("track/denza_5fps.csv")
ts, vs = load("track/su7_5fps.csv", OFFICIAL["su7"])
tu, vu = load("track/u9x_5fps.csv", OFFICIAL["u9x"])
sd, ss, su = dist(td, vd), dist(ts, vs), dist(tu, vu)

print("=== 基本盘 ===")
for name, t, v, s in [("Denza", td, vd, sd), ("SU7", ts, vs, ss), ("U9X", tu, vu, su)]:
    print(f"{name}: n={len(t)} t={t[0]:.2f}..{t[-1]:.2f}s v=[{v.min():.0f},{v.max():.0f}] "
          f"vmax@ {t[v.argmax()]:.1f}s s={s[-1]:.0f}m")

# 距离域公共网格
grid = np.arange(0, min(sd[-1], ss[-1], su[-1]), 10.0)
tt = {}
for name, t, s in [("Denza", td, sd), ("SU7", ts, ss), ("U9X", tu, su)]:
    tt[name] = np.interp(grid, s, t)
    print(f"{name} grid end {grid[-1]:.0f} m, t={tt[name][-1]:.2f}")

print("\n=== 累计时间曲线（负=腾势更快） ===")
print(f"{'distance':>8} {'Denza':>8} {'SU7':>8} {'U9X':>8} {'D-SU7':>8} {'D-U9X':>8}")
for d0 in [2634, 4000, 5000, 7000, 8000, 9000, 10000, 12000, 14000, 15000, 16000, 17000, 18000, 19000, 20000, 20500]:
    i = int(round(d0 / 10))
    if i >= len(grid):
        continue
    print(f"{grid[i]:8.0f} {tt['Denza'][i]:8.2f} {tt['SU7'][i]:8.2f} {tt['U9X'][i]:8.2f} "
          f"{tt['Denza'][i]-tt['SU7'][i]:+8.2f} {tt['Denza'][i]-tt['U9X'][i]:+8.2f}")

# 时间拆段
print("\n=== 分段用时（Denza 领先量） ===")
segs = [(0, 3000), (3000, 8000), (8000, 13000), (13000, 17000), (17000, 20000), (20000, int(grid[-1]))]
for a0, a1 in segs:
    i0, i1 = int(a0 / 10), min(int(a1 / 10), len(grid) - 1)
    dtD = tt["Denza"][i1] - tt["Denza"][i0]
    dtS = tt["SU7"][i1] - tt["SU7"][i0]
    dtU = tt["U9X"][i1] - tt["U9X"][i0]
    print(f"{a0:5d}-{a1:5d}m: Denza {dtD:6.2f}  SU7 {dtS:6.2f}  U9X {dtU:6.2f}  "
          f"D-SU7 {dtD-dtS:+6.2f}  D-U9X {dtD-dtU:+6.2f}")

# 速度插值到网格
vd_g = np.interp(grid, sd, vd)
vs_g = np.interp(grid, ss, vs)
vu_g = np.interp(grid, su, vu)

# 弯心（速度谷点）检测： prominence 8 km/h, 间距 > 120 m
def valleys(v):
    sm = np.convolve(v, np.ones(5) / 5, mode="same")
    idx, props = find_peaks(-sm, prominence=8, distance=12)
    return idx


iv_d = valleys(vd_g)
print(f"\n=== 弯心速度（Denza 检出 {len(iv_d)} 个谷点） ===")
pairs = []
for i in iv_d:
    if i < 5 or i > len(grid) - 5:
        continue
    idx_s = np.argmin(np.abs(ss - grid[i]))
    idx_u = np.argmin(np.abs(su - grid[i]))
    pairs.append((grid[i], vd_g[i], vs_g[i], vu_g[i]))
if pairs:
    a = np.array(pairs)
    print(f"平均弯心速度: Denza {a[:,1].mean():.1f}  SU7 {a[:,2].mean():.1f}  U9X {a[:,3].mean():.1f}")
    print(f"Denza-SU7 平均 {np.mean(a[:,1]-a[:,2]):+.1f}  Denza-U9X 平均 {np.mean(a[:,1]-a[:,3]):+.1f}")

# 分档（按 Denza 弯心速度）
print("\n分档:")
for lo, hi in [(0, 100), (100, 150), (150, 200), (200, 400)]:
    m = (a[:, 1] >= lo) & (a[:, 1] < hi)
    if m.sum():
        print(f"  {lo}-{hi}: n={m.sum()}  D={a[m,1].mean():.1f}  SU7={a[m,2].mean():.1f}  "
              f"U9X={a[m,3].mean():.1f}  D-SU7={np.mean(a[m,1]-a[m,2]):+.1f}  D-U9X={np.mean(a[m,1]-a[m,3]):+.1f}")

# 极速与直道
print("\n=== 极速 / 尾段 ===")
for name, v in [("Denza", vd), ("SU7", vs), ("U9X", vu)]:
    i = v.argmax()
    print(f"{name}: vmax {v[i]:.0f} km/h")

# 末尾 2 km 用时
i0 = int(18000 / 10)
print(f"\n18-20km 用时: Denza {tt['Denza'][-1]-tt['Denza'][i0]:.2f} SU7 {tt['SU7'][-1]-tt['SU7'][i0]:.2f} U9X {tt['U9X'][-1]-tt['U9X'][i0]:.2f}")

# 44 车回归定位
def pred(hp, kg, ev=1, phev=0, suv=0, sedan=0):
    return np.exp(5.6232 - 0.0673 * np.log(hp) + 0.1155 * np.log(kg) - 0.0015 * ev
                  - 0.0086 * phev + 0.0584 * suv + 0.0426 * sedan)


print("\n=== 44 车回归定位（α=5.6232 口径） ===")
for hp, kg, lap in [(1604, 2290, 410.964), (1604, 2240, 410.964), (1180 * 1.34102, 2290, 410.964)]:
    p = pred(hp, kg)
    print(f"hp={hp:.0f} kg={kg}: 预测 {p:.2f}s ({int(p//60)}:{p%60:06.3f}) 实际 410.96s 残差 {(lap/p-1)*100:+.2f}%")
# 排名
res = [(-5.6, "Taycan GT Manthey"), (-4.2, "AMG ONE"), (-3.4, "SU7 Ultra 原型"),
       (-1.5, "SU7 Ultra 量产"), (0.0, "Denza Z Racing"), (5.3, "U9X"), (5.3, "Rimac Nevera")]
print("已公布残差对照:", res)
