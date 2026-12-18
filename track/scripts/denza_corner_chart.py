"""腾势 Z vs SU7 / U9X 弯心速度差分档图"""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy.signal import find_peaks

for f in ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]:
    if any(f in x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [f]
        break
plt.rcParams["axes.unicode_minus"] = False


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


def dist(t, v):
    s = np.zeros_like(t)
    s[1:] = np.cumsum((v[:-1] + v[1:]) / 2 / 3.6 * np.diff(t))
    return s


td, vd = load("track/denza_5fps.csv")
ts, vs = load("track/su7_5fps.csv", 424.957)
tu, vu = load("track/u9x_5fps.csv", 419.157)
sd, ss, su = dist(td, vd), dist(ts, vs), dist(tu, vu)
grid = np.arange(0, min(sd[-1], ss[-1], su[-1]), 10.0)
dg = np.interp(grid, sd, vd)
sg = np.interp(grid, ss, vs)
ug = np.interp(grid, su, vu)
sm = np.convolve(dg, np.ones(5) / 5, mode="same")
idx, _ = find_peaks(-sm, prominence=8, distance=12)
idx = [i for i in idx if 5 < i < len(grid) - 5]

D = np.array([dg[i] for i in idx])
S = np.array([sg[i] for i in idx])
U = np.array([ug[i] for i in idx])
X = np.array([grid[i] for i in idx])

colors = []
for d in D:
    colors.append("#2166ac" if d < 100 else ("#5e81b5" if d < 150 else ("#e08214" if d < 200 else "#b2182b")))

fig, ax = plt.subplots(figsize=(11, 5.5))
ax.axhline(0, color="k", lw=0.7)
ax.scatter(D, D - S, color=colors, s=45, label="腾势 − SU7 Ultra", zorder=3)
ax.scatter(D, D - U, color=colors, s=22, marker="x", label="腾势 − U9X", zorder=2)
for d, ds, du, x, c in zip(D, D - S, D - U, X, colors):
    pass
ann = [(3.89, "Aremberg\n86 vs 97"), (7.42, "Wehrseifen\n67 vs 75"), (2.35, "Flugplatz\n185 vs 176"),
       (3.58, "Schwedenkreuz\n214 vs 205"), (9.89, "fast left\n223 vs 246"), (12.50, "12.5 km\n188 vs 175")]
for xd, label in ann:
    j = np.argmin(np.abs(X - xd * 1000))
    if abs(X[j] - xd * 1000) < 60:
        off = (-110, 18) if label.startswith("fast left") else (8, 10 if D[j] - S[j] > 0 else -26)
        ax.annotate(label, (D[j], D[j] - S[j]), textcoords="offset points", xytext=off,
                    fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6, color="gray"))
ax.set_xlabel("腾势弯心速度 (km/h)")
ax.set_ylabel("弯心速度差 (km/h，正=腾势更快)")
ax.set_title("纽北全圈 38 个弯心：腾势 Z Racing vs SU7 Ultra / U9X（点色按腾势弯速分档）")
ax.grid(alpha=0.25)
# legend proxies
from matplotlib.lines import Line2D
proxies = [Line2D([0], [0], marker="o", color="w", markerfacecolor=c, markersize=8, label=l)
           for c, l in [("#2166ac", "<100 km/h"), ("#5e81b5", "100–150"), ("#e08214", "150–200"), ("#b2182b", ">200")]]
proxies += [Line2D([0], [0], marker="o", color="w", markerfacecolor="gray", markersize=8, label="圆点：vs SU7"),
            Line2D([0], [0], marker="x", color="gray", linestyle="", markersize=8, label="叉号：vs U9X")]
ax.legend(handles=proxies, loc="upper left", fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig("track/docs/assets/denza-corner-speed-diff.png", dpi=160)
print("saved denza-corner-speed-diff.png")

# band table print
for lo, hi in [(0, 100), (100, 150), (150, 200), (200, 400)]:
    m = (D >= lo) & (D < hi)
    print(f"{lo}-{hi}: n={m.sum()} D={D[m].mean():.1f} S={S[m].mean():.1f} U={U[m].mean():.1f} "
          f"D-S={np.mean(D[m]-S[m]):+.1f} D-U={np.mean(D[m]-U[m]):+.1f} wins_vs_S={sum(D[m]>S[m])}/{m.sum()}")
