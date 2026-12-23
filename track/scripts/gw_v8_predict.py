"""
长城 V8 超跑（GF 架构）纽北圈速：44 车对数回归预测与敏感性表

数据口径：与 track/scripts/ring_regression.py 的 44 车回归一致（2026-08 定稿）
模型：ln(圈速) = a + b_hp*ln(hp) + b_kg*ln(kg) + g_EV*EV + g_PHEV*PHEV + g_SUV*SUV + g_sedan*四门
长城车：两门（SUV=0, 四门=0），插混（PHEV=1）
纯属账面推演；残差（= 账面外的功夫）单独做场景。

运行：python track/scripts/gw_v8_predict.py
"""
import numpy as np
from sklearn.linear_model import LinearRegression

# 与 ring_regression.py 一致：[hp, kg, lap_s, is_ev, is_phev, is_suv, is_sedan, name]
DATA = [
    [1063, 1720, 389.1, 0, 1, 0, 0, 'AMG ONE'],
    [700, 1440, 403.3, 0, 0, 0, 0, '911 GT2 RS Manthey'],
    [525, 1450, 405.4, 0, 0, 0, 0, '911 GT3 RS Manthey 992.2'],
    [730, 1637, 408.0, 0, 0, 0, 0, 'AMG GT Black Series'],
    [525, 1480, 409.3, 0, 0, 0, 0, '911 GT3 RS 992'],
    [510, 1473, 410.9, 0, 0, 0, 0, '911 GT3 Manthey 992.2'],
    [800, 1600, 412.1, 0, 0, 0, 0, 'Mustang GTD'],
    [510, 1456, 416.3, 0, 0, 0, 0, '911 GT3 992'],
    [887, 1671, 417.0, 0, 1, 0, 0, '918 Spyder'],
    [830, 1621, 418.7, 0, 1, 0, 0, 'Ferrari 296 GTB'],
    [3019, 2480, 419.2, 1, 0, 0, 0, '仰望 U9'],
    [720, 1476, 420.0, 0, 0, 0, 0, 'Ferrari 488 Pista'],
    [654, 1542, 421.3, 0, 0, 0, 0, 'Viper ACR'],
    [500, 1445, 423.1, 0, 0, 0, 0, '718 GT4 RS Manthey'],
    [650, 1650, 423.9, 0, 0, 0, 0, '911 Turbo S 992'],
    [1914, 2150, 425.3, 1, 0, 0, 0, 'Rimac Nevera'],
    [720, 1429, 428.0, 0, 0, 0, 0, 'McLaren 720S'],
    [500, 1449, 429.3, 0, 0, 0, 0, '718 GT4 RS'],
    [770, 1718, 405.0, 0, 0, 0, 0, 'Aventador SVJ'],
    [551, 1619, 438.1, 0, 0, 0, 1, 'M4 CSL'],
    [600, 1801, 443.2, 0, 0, 0, 1, 'XE SV Project 8'],
    [530, 1694, 445.5, 0, 0, 0, 1, 'M2 CS'],
    [551, 1760, 448.8, 0, 0, 0, 1, 'M3 CS'],
    [635, 1848, 449.6, 0, 0, 0, 1, 'M5 CS'],
    [550, 1844, 449.5, 0, 0, 0, 1, 'M3 CS Touring'],
    [400, 1611, 453.1, 0, 0, 0, 1, 'RS 3'],
    [330, 1429, 464.9, 0, 0, 0, 1, 'Civic Type R'],
    [325, 1401, 464.5, 0, 0, 0, 1, 'Golf GTI Ed.50'],
    [333, 1524, 473.2, 0, 0, 0, 1, 'Golf R 20 Years'],
    [843, 2370, 448.0, 0, 1, 0, 1, 'GT63 S E Performance'],
    [1093, 2250, 415.5, 1, 0, 0, 1, 'Taycan GT Manthey'],
    [1548, 2360, 424.9, 1, 0, 0, 1, 'SU7 Ultra'],
    [1093, 2250, 427.6, 1, 0, 0, 1, 'Taycan GT Weissach'],
    [1020, 2190, 455.6, 1, 0, 0, 1, 'Model S Plaid'],
    [1020, 2190, 445.2, 1, 0, 0, 1, 'Model S Plaid TP'],
    [650, 2231, 455.4, 1, 0, 0, 1, 'Ioniq 6 N'],
    [1548, 1900, 406.9, 1, 0, 0, 1, 'SU7 Ultra 原型'],
    [1003, 2460, 442.8, 1, 0, 1, 0, 'YU7 GT Track Pkg'],
    [640, 2290, 456.7, 0, 0, 1, 0, 'RS Q8 Performance'],
    [640, 2247, 458.9, 0, 0, 1, 0, 'Cayenne Turbo GT'],
    [600, 2270, 462.3, 0, 0, 1, 0, 'RS Q8'],
    [510, 2015, 469.4, 0, 0, 1, 0, 'GLC 63 S'],
    [510, 1932, 471.7, 0, 0, 1, 0, 'Stelvio QV'],
    [570, 2250, 479.7, 0, 0, 1, 0, 'Cayenne Turbo S'],
]

arr = np.array([[d[0], d[1], d[2], d[3], d[4], d[5], d[6]] for d in DATA])
names = [d[7] for d in DATA]
y = np.log(arr[:, 2])
X = np.column_stack([
    np.log(arr[:, 0]), np.log(arr[:, 1]),
    arr[:, 3], arr[:, 4], arr[:, 5], arr[:, 6],
])
m = LinearRegression().fit(X, y)
res = y - m.predict(X)
a = m.intercept_
b_hp, b_kg, g_ev, g_phev, g_suv, g_sedan = m.coef_

def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"

def base(hp, kg, phev=1):
    x = np.array([[np.log(hp), np.log(kg), 0.0, float(phev), 0.0, 0.0]])
    return float(np.exp(m.predict(x)[0]))

print("=" * 72)
print(f"N={len(DATA)}  R2={m.score(X, y):.4f}  a={a:.4f}")
print(f"b_hp={b_hp:.4f}  b_kg={b_kg:.4f}  g_EV={g_ev:.4f}  g_PHEV={g_phev:.4f}  "
      f"g_SUV={g_suv:.4f}  g_4door={g_sedan:.4f}")
print(f"重量惩罚比 = {abs(b_kg / b_hp):.2f}")

print("\n[中置混动两门参照的残差]")
for i in range(len(DATA)):
    if arr[i, 4] == 1 and arr[i, 5] == 0 and arr[i, 6] == 0:
        print(f"  {names[i]:<16} {arr[i, 0]:4.0f}hp/{arr[i, 1]:4.0f}kg  "
              f"{fmt(arr[i, 2])}  预测 {fmt(np.exp(m.predict(X[i:i+1])[0]))}  残差 {res[i]*100:+.2f}%")

print("\n[两门超跑残差分布]（供选残差区间）")
c = [i for i in range(len(DATA)) if arr[i, 5] == 0 and arr[i, 6] == 0]
print(f"  N={len(c)}  平均 {res[c].mean()*100:+.2f}%  中位 {np.median(res[c])*100:+.2f}%  "
      f"min {res[c].min()*100:+.2f}%  max {res[c].max()*100:+.2f}%")

print("\n[长城 1200ps 两门插混：账面基准（残差=0）]")
for kg in [1700, 1750, 1800, 1850, 1900, 1950, 2000]:
    t = base(1200, kg)
    print(f"  1200ps/{kg}kg -> {fmt(t)}  ({t:.1f}s)")

print("\n[口径敏感性：马力/重量]")
for hp, kg in [(1000, 1850), (1100, 1850), (1200, 1800), (1200, 1850), (1200, 1900),
               (1250, 1750), (1250, 1800), (1300, 1700)]:
    print(f"  {hp}ps/{kg}kg -> {fmt(base(hp, kg))}")

print("\n[残差场景：基准 × exp(残差)]")
for hp, kg in [(1200, 1850), (1200, 1800), (1250, 1750)]:
    b = base(hp, kg)
    row = "  ".join(f"{r:+d}%→{fmt(b*np.exp(r/100))}" for r in [-2, -1, 0, 1, 2, 3, 4, 5])
    print(f"  {hp}ps/{kg}kg 基准 {fmt(b)}: {row}")

print("\n[反推：要跑出目标成绩，需要多少马力（残差=0，重量 1800kg）]")
for target in [395.0, 400.0, 405.0, 410.0]:
    hp_need = np.exp((a + b_kg * np.log(1800) + g_phev - np.log(target)) / (-b_hp))
    print(f"  {fmt(target)} -> 需 {hp_need:.0f}ps")

print("\n[反推：1200ps/1850kg 下，目标成绩对应的残差]")
b = base(1200, 1850)
for target in [389.0, 395.0, 400.0, 405.0, 410.0, 415.0]:
    print(f"  {fmt(target)} -> 残差 {np.log(target/b)*100:+.2f}%")

print("\n[对标：竞品账面基准]")
for nm, hp, kg, phev in [('SF90 Stradale', 1000, 1570, 1), ('SF90 Stradale(整备1745)',
                          1000, 1745, 1), ('296 GTB', 830, 1621, 1), ('918 Spyder', 887, 1671, 1),
                          ('AMG ONE', 1063, 1720, 1)]:
    print(f"  {nm:<26} {hp}ps/{kg}kg -> {fmt(base(hp, kg, phev))}")
