"""腾势 Z 车载图表：速度-距离对照 + 轮上功率"""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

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
            t.append(tt)
            v.append(vv)
    return np.array(t), np.array(v)


def dist(t, v):
    s = np.zeros_like(t)
    s[1:] = np.cumsum((v[:-1] + v[1:]) / 2 / 3.6 * np.diff(t))
    return s


td, vd = load("track/denza_5fps.csv")
ts, vs = load("track/su7_5fps.csv", 424.957)
tu, vu = load("track/u9x_5fps.csv", 419.157)
sd, ss, su = dist(td, vd), dist(ts, vs), dist(tu, vu)

grid = np.arange(0, 20500, 10.0)
vdg = np.interp(grid, sd, vd)
vsg = np.interp(grid, ss, vs)
vug = np.interp(grid, su, vu)
tint = lambda t, s: np.interp(grid, s, t)
tdg, tsg, tug = tint(td, sd), tint(ts, ss), tint(tu, su)

fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True, gridspec_kw={"height_ratios": [2, 1.1]})
ax = axes[0]
ax.plot(grid / 1000, vug, color="#7b3294", lw=1.2, label="U9X 6:59.157 (3019 hp / 2480 kg)")
ax.plot(grid / 1000, vsg, color="#1b7837", lw=1.2, label="SU7 Ultra 7:04.957 (1548 hp / 2360 kg)")
ax.plot(grid / 1000, vdg, color="#2166ac", lw=1.3, label="腾势 Z Racing 6:50.964 (1604 hp / 2290 kg)")
ax.set_ylabel("速度 (km/h)")
ax.set_title("纽北全圈速度-距离对照（5fps HUD OCR，距离域对齐）")
ax.grid(alpha=0.25)
ax.legend(loc="upper right", fontsize=9)
ax.set_ylim(40, 370)

ax = axes[1]
ax.axhline(0, color="k", lw=0.6)
ax.plot(grid / 1000, tdg - tsg, color="#1b7837", lw=1.2, label="腾势 − SU7（负=腾势更快）")
ax.plot(grid / 1000, tdg - tug, color="#7b3294", lw=1.2, label="腾势 − U9X（负=腾势更快）")
ax.set_xlabel("累计距离 (km)")
ax.set_ylabel("累计用时差 (s)")
ax.grid(alpha=0.25)
ax.legend(loc="lower left", fontsize=9)
fig.tight_layout()
fig.savefig("track/docs/assets/denza-speed-compare.png", dpi=160)
print("saved denza-speed-compare.png")

# power
tp, vp, pp = [], [], []
with open("track/denza_5fps_power.csv", encoding="utf-8-sig") as fh:
    r = csv.reader(fh)
    next(r)
    for row in r:
        tp.append(float(row[0])); vp.append(float(row[1])); pp.append(float(row[2]))
tp, vp, pp = np.array(tp), np.array(vp), np.array(pp)
ok = ~np.isnan(pp)
fig, ax = plt.subplots(figsize=(12, 4.2))
ax.plot(tp[ok], pp[ok], color="#2166ac", lw=0.9)
ax.fill_between(tp[ok], 0, np.clip(pp[ok], 0, None), color="#2166ac", alpha=0.18)
i = np.nanargmax(pp)
ax.annotate(f"峰值 {pp[i]:.0f} kW @ {tp[i]:.1f}s ({vp[i]:.0f} km/h)\n= 账面 1180 kW 的 {pp[i]/1180*100:.0f}%",
            xy=(tp[i], pp[i]), xytext=(tp[i] + 25, pp[i] - 40),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=9)
ax.axhline(0, color="k", lw=0.6)
ax.set_xlim(0, 411)
ax.set_ylim(-800, 1150)
ax.set_xlabel("圈时 (s)")
ax.set_ylabel("轮上功率 (kW)")
ax.set_title(f"腾势 Z Racing 轮上功率反推（m=2365 kg，CdA=0.50，Crr=0.012；峰值灵敏度 935–1010 kW，79–86%）")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig("track/docs/assets/denza-power.png", dpi=160)
print("saved denza-power.png")
