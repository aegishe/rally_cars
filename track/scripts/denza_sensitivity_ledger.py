"""腾势 Z 车载：功率灵敏度 + 全圈减速段账本（与 SU7/U9X 同口径）"""
import csv
import numpy as np

RHO, G0, CRR = 1.225, 9.81, 0.012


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


def clean(t, v, thr=18):
    keep = np.ones(len(v), dtype=bool)
    for i in range(2, len(v) - 2):
        ref = (v[i - 2] + v[i - 1] + v[i + 1] + v[i + 2]) / 4
        if abs(v[i] - ref) > thr:
            keep[i] = False
    return t[keep], v[keep]


def slope(t, v, half):
    a = np.full(len(v), np.nan)
    for i in range(len(v)):
        m = (t >= t[i] - half) & (t <= t[i] + half)
        if m.sum() >= 3:
            a[i] = np.polyfit(t[m], v[m] / 3.6, 1)[0]
    return a


def power(t, v, m, CdA, half=0.5):
    a = slope(t, v, half)
    vms = v / 3.6
    P = (m * a + 0.5 * RHO * CdA * vms ** 2 + CRR * m * G0) * vms / 1000.0
    return P, a


def cumd(t, v):
    s = np.zeros_like(t)
    s[1:] = np.cumsum((v[:-1] + v[1:]) / 2 / 3.6 * np.diff(t))
    return s


td, vd = load("track/denza_5fps.csv")
td, vd = clean(td, vd)

print("=== 功率峰值灵敏度 ===")
for m in (2290, 2365):
    for cda in (0.40, 0.50, 0.60):
        for half in (0.3, 0.5):
            P, a = power(td, vd, m, cda, half)
            i = np.nanargmax(P)
            print(f"m={m} CdA={cda} half={half}: {np.nanmax(P):.0f} kW @t={td[i]:.1f}s v={vd[i]:.0f} "
                  f"a={a[i]:+.2f} -> {np.nanmax(P)/1180*100:.0f}%")

P, a = power(td, vd, 2365, 0.50)
print("\n=== 功率最高的点 ===")
idx = np.argsort(np.where(np.isnan(P), -1e9, P))[-12:][::-1]
for i in idx:
    print(f"t={td[i]:6.1f} v={vd[i]:4.0f} a={a[i]:+.2f} P={P[i]:5.0f}")

ok = ~np.isnan(P)
pos = P[ok & (P > 0)]
print(f"\naccel points: {len(pos)}/{ok.sum()} ({len(pos)/ok.sum()*100:.0f}%) mean {pos.mean():.0f} kW")
print(f"positive wheel energy {np.trapezoid(np.where(P > 0, P, 0), td)/3600:.1f} kWh")
print(f"max accel {np.nanmax(a):.2f} m/s2 ({np.nanmax(a)/G0:.2f}g) @t={td[np.nanargmax(a)]:.1f}s v={vd[np.nanargmax(a)]:.0f}")
print(f"max decel {np.nanmin(a):.2f} m/s2 ({np.nanmin(a)/G0:.2f}g) @t={td[np.nanargmin(a)]:.1f}s v={vd[np.nanargmin(a)]:.0f}")

# 全圈减速段账本（与 full_lap_5fps.py 同法）
def extrema(t, v):
    k = np.ones(5) / 5.0
    vsm = np.convolve(v, k, mode="same")
    pts = []
    for i in range(3, len(vsm) - 3):
        is_p = vsm[i] >= np.max(vsm[i - 3:i + 4]) and vsm[i] > vsm[i - 1] and vsm[i] > vsm[i + 1]
        is_v = vsm[i] <= np.min(vsm[i - 3:i + 4]) and vsm[i] < vsm[i - 1] and vsm[i] < vsm[i + 1]
        if not (is_p or is_v):
            continue
        kind = "P" if is_p else "V"
        if pts and pts[-1][0] == kind:
            j = pts[-1][1]
            if (kind == "P" and v[i] > v[j]) or (kind == "V" and v[i] < v[j]):
                pts[-1] = (kind, i)
        else:
            pts.append((kind, i))
    return pts


def decel_segs(t, v, s):
    ext = extrema(t, v)
    segs = []
    for k in range(len(ext) - 1):
        if ext[k][0] == "P" and ext[k + 1][0] == "V":
            i1, i2 = ext[k][1], ext[k + 1][1]
            d = s[i2] - s[i1]
            if d < 30:
                continue
            g = (v[i1] ** 2 - v[i2] ** 2) / (2 * d * 12.96) / 9.81
            segs.append({"s": (s[i1] + s[i2]) / 2, "d": d, "g": g, "vp": v[i1], "vv": v[i2]})
    return segs


ts, vs = load("track/su7_5fps.csv", 424.957)
tu, vu = load("track/u9x_5fps.csv", 419.157)
ds = decel_segs(td, vd, cumd(td, vd))
ss = decel_segs(ts, vs, cumd(ts, vs))
us = decel_segs(tu, vu, cumd(tu, vu))
print(f"\n=== 减速段账本 ===\nDenza {len(ds)} 段, 平均 {np.mean([x['g'] for x in ds]):.2f}g")
print(f"SU7 {len(ss)} 段, 平均 {np.mean([x['g'] for x in ss]):.2f}g")
print(f"U9X {len(us)} 段, 平均 {np.mean([x['g'] for x in us]):.2f}g")

for nm, other in [("SU7", ss), ("U9X", us)]:
    pairs = []
    for a1 in ds:
        best = None
        for b in other:
            if abs(a1["s"] - b["s"]) < 120:
                if best is None or abs(a1["s"] - b["s"]) < abs(a1["s"] - best["s"]):
                    best = b
        if best:
            pairs.append((a1, best))
    print(f"\n配对 {nm}: {len(pairs)} 段")
    da = [p[0]["g"] for p in pairs]
    db = [p[1]["g"] for p in pairs]
    print(f"  Denza {np.mean(da):.2f}g vs {nm} {np.mean(db):.2f}g")
    for lo, hi in [(0, 100), (100, 150), (150, 200), (200, 400)]:
        sel = [p for p in pairs if lo <= p[0]["vv"] < hi]
        if sel:
            print(f"    {lo}-{hi}: n={len(sel)} D={np.mean([p[0]['g'] for p in sel]):.2f}g "
                  f"{nm}={np.mean([p[1]['g'] for p in sel]):.2f}g "
                  f"D><={sum(1 for p in sel if p[0]['g'] > p[1]['g']*1.2)}/{len(sel)}")
