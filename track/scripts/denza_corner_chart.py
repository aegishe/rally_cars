"""腾势 Z vs SU7 / U9X 弯心速度差分档图（角区 ±100m 内各车自己的最低速）"""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from scipy.signal import find_peaks

for f in ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]:
    if any(f in x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [f]
        break
plt.rcParams["axes.unicode_minus"] = False

# 数据用 denza_corner_window.py 生成的口径重算
from denza_corner_window import rows  # noqa: E402

X = np.array([r[0] for r in rows])
D = np.array([r[1] for r in rows])
S = np.array([r[2] for r in rows])
U = np.array([r[3] for r in rows])
colors = []
for d in D:
    colors.append("#2166ac" if d < 100 else ("#5e81b5" if d < 150 else ("#e08214" if d < 200 else "#b2182b")))

fig, ax = plt.subplots(figsize=(11, 5.5))
ax.axhline(0, color="k", lw=0.7)
ax.scatter(D, D - S, color=colors, s=45, zorder=3)
ax.scatter(D, D - U, color=colors, s=22, marker="x", zorder=2)
ann = [(3890, "Aremberg\n86 vs 97"), (7420, "Wehrseifen\n67 vs 71"), (2350, "Flugplatz\n184 vs 170"),
       (3580, "Schwedenkreuz\n214 vs 204"), (9890, "fast left\n223 vs 238"), (12500, "12.5 km\n187 vs 175"),
       (5230, "Adenauer Forst\n84 vs 77")]
for xd, label in ann:
    j = np.argmin(np.abs(X - xd))
    if abs(X[j] - xd) < 60:
        off = (-110, 18) if label.startswith("fast left") else (8, 10 if D[j] - S[j] > 0 else -26)
        ax.annotate(label, (D[j], D[j] - S[j]), textcoords="offset points", xytext=off,
                    fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6, color="gray"))
ax.set_xlabel("腾势弯心速度 (km/h，角区 ±100 m 内最低速)")
ax.set_ylabel("弯心速度差 (km/h，正=腾势更快)")
ax.set_title("纽北全圈 38 个弯心：腾势 Z Racing vs SU7 Ultra / U9X（点色按腾势弯速分档）")
ax.grid(alpha=0.25)
proxies = [Line2D([0], [0], marker="o", color="w", markerfacecolor=c, markersize=8, label=l)
           for c, l in [("#2166ac", "<100 km/h"), ("#5e81b5", "100–150"), ("#e08214", "150–200"), ("#b2182b", ">200")]]
proxies += [Line2D([0], [0], marker="o", color="w", markerfacecolor="gray", markersize=8, label="圆点：vs SU7"),
            Line2D([0], [0], marker="x", color="gray", linestyle="", markersize=8, label="叉号：vs U9X")]
ax.legend(handles=proxies, loc="upper left", fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig("track/docs/assets/denza-corner-speed-diff.png", dpi=160)
print("saved denza-corner-speed-diff.png")
