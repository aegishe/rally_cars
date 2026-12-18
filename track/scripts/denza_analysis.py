"""腾势 Z 纽北车载实测：功率反推 + 与 SU7 Ultra / U9X 距离域全圈对照"""
import csv
import numpy as np

RHO, G0, CRR = 1.225, 9.81, 0.012


def load(path):
    ts, vs = [], []
    with open(path, encoding="utf-8-sig") as fh:
        r = csv.reader(fh)
        next(r)
        for row in r:
            try:
                ts.append(float(row[0]))
                vs.append(float(row[1]))
            except (ValueError, IndexError):
                continue
    return np.array(ts), np.array(vs)


def clean_jumps(t, v, thr=18):
    keep = np.ones(len(v), dtype=bool)
    for i in range(2, len(v) - 2):
        ref = (v[i - 2] + v[i - 1] + v[i + 1] + v[i + 2]) / 4
        if abs(v[i] - ref) > thr:
            keep[i] = False
    return t[keep], v[keep]


def moving_reg_slope(t, v, half=0.5):
    a = np.full(len(v), np.nan)
    for i in range(len(v)):
        m = (t >= t[i] - half) & (t <= t[i] + half)
        if m.sum() < 3:
            continue
        a[i] = np.polyfit(t[m], v[m] / 3.6, 1)[0]
    return a


def power_series(t, v, m, CdA):
    a = moving_reg_slope(t, v)
    vms = v / 3.6
    P = np.full(len(v), np.nan)
    ok = ~np.isnan(a)
    P[ok] = (m * a[ok] + 0.5 * RHO * CdA * vms[ok] ** 2 + CRR * m * G0) * vms[ok] / 1000.0
    return P, a


def dist_integral(t, v):
    s = np.zeros_like(t)
    s[1:] = np.cumsum((v[:-1] + v[1:]) / 2 / 3.6 * np.diff(t))
    return s


def analyze(name, t, v, m, CdA, book_kw):
    t, v = clean_jumps(t, v)
    order = np.argsort(t)
    t, v = t[order], v[order]
    P, a = power_series(t, v, m, CdA)
    ok = ~np.isnan(P)
    valid = ok & (P > 0)
    idx = np.where(valid)[0][np.argmax(P[valid])]
    print(f"\n[{name}] m={m} CdA={CdA} points={len(t)} t={t[0]:.2f}-{t[-1]:.2f}")
    print(f"  vmax={v.max():.0f} @ {t[v.argmax()]:.1f}s")
    print(f"  peak power={P[idx]:.0f} kW @ {t[idx]:.1f}s, v={v[idx]:.0f}, a={a[idx]:+.2f} m/s2 -> {P[idx]/book_kw*100:.0f}% of {book_kw}")
    topi = np.argsort(np.where(valid, P, -1e9))[-6:][::-1]
    for i in topi:
        print(f"    t={t[i]:6.1f} v={v[i]:4.0f} a={a[i]:+.2f} P={P[i]:5.0f}")
    # 前8点/平均
    print(f"  max accel {np.nanmax(a):+.2f} m/s2 ({np.nanmax(a)/G0:.2f}g), max decel {np.nanmin(a):.2f} m/s2 ({np.nanmin(a)/G0:.2f}g)")
    # positive power average over accelerating points
    pos = P[valid]
    print(f"  accel-point mean power {pos.mean():.0f} kW, total positive energy {np.trapezoid(np.where(P > 0, P, 0), t):.1f} kWh")
    s = dist_integral(t, v)
    print(f"  distance {s[-1]:.0f} m")
    return t, v, P, a, s


if __name__ == "__main__":
    td, vd = load("track/denza_5fps.csv")
    ts, vs = load("track/su7_5fps.csv")
    tu, vu = load("track/u9x_5fps.csv")

    denza = analyze("Denza Z Racing", td, vd, 2290 + 75, 0.50, 1180)
    su7 = analyze("SU7 Ultra", ts, vs, 2360 + 75, 0.47, 1138)
    u9x = analyze("U9X", tu, vu, 2480 + 75, 0.67, 2220)

    # save power csv
    t, v, P, a, s = denza
    with open("track/denza_5fps_power.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_s", "speed_kmh", "power_kW"])
        for i in range(len(t)):
            if not np.isnan(P[i]):
                w.writerow([f"{t[i]:.2f}", f"{v[i]:.1f}", f"{P[i]:.1f}"])
    print("\nsaved track/denza_5fps_power.csv")
