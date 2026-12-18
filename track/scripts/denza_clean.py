"""腾势 Z 纽北车载 HUD OCR -> 干净 5fps 速度/圈时序列

输入: track/denza_hud_ocr.jsonl (每帧 [文本, 置信度] 列表)
输出: track/denza_5fps.csv (t_s, speed_kmh)
      track/denza_5fps_raw.csv (带原始帧号/未清洗速度/圈时)
"""
import csv
import json
import re
import statistics

SRC = "track/denza_hud_ocr.jsonl"
OUT = "track/denza_5fps.csv"
RAW = "track/denza_5fps_raw.csv"

TIME_RE = re.compile(r"^(\d{1,2}):(\d{2})[:.](\d{2})$")
NUM_RE = re.compile(r"^\d{2,3}$")


def parse_lap(s):
    m = TIME_RE.match(s)
    if not m:
        return None
    return int(m.group(1)) * 60 + int(m.group(2)) + int(m.group(3)) / 100.0


recs = []
with open(SRC, encoding="utf-8") as fh:
    for line in fh:
        r = json.loads(line)
        items = [it[0].strip() for it in r["items"]]
        lap = speed = None
        # 按标签定位
        for idx, txt in enumerate(items):
            if txt.lower() == "speed" or txt == "Speed":
                for nxt in items[idx + 1:]:
                    n = nxt.strip()
                    if NUM_RE.match(n) and not TIME_RE.match(n):
                        speed = int(n)
                        break
            if txt.lower().startswith("lap"):
                for nxt in items[idx + 1:]:
                    t = parse_lap(nxt.strip())
                    if t is not None:
                        lap = t
                        break
        # 兜底：任意时间 / 数字
        if lap is None:
            for txt in items:
                t = parse_lap(txt)
                if t is not None:
                    lap = t
                    break
        if speed is None:
            for txt in items:
                if NUM_RE.match(txt) and not TIME_RE.match(txt):
                    v = int(txt)
                    if 0 <= v <= 400:
                        speed = v
                        break
        recs.append({"i": r["i"], "t_video": r["t"], "lap": lap, "speed": speed})

valid = [r for r in recs if r["lap"] is not None and r["speed"] is not None]
print("total frames", len(recs), "valid", len(valid))

# 只保留圈内 0 <= lap <= 411.2
valid = [r for r in valid if -0.1 <= r["lap"] <= 411.3]

# 排序、去重时间（保留先出现的）
valid.sort(key=lambda r: (r["lap"], r["i"]))
dedup = []
for r in valid:
    if dedup and abs(r["lap"] - dedup[-1]["lap"]) < 1e-6:
        continue
    dedup.append(r)

# 时间连续性检查
gaps = [(dedup[k]["lap"] - dedup[k - 1]["lap"]) for k in range(1, len(dedup))]
print("lap range", dedup[0]["lap"], dedup[-1]["lap"])
print("sample interval median", statistics.median(gaps), "max gap", max(gaps))

# 离群速度检测（与邻域中位数差 > 40 km/h 视为 OCR 错误，剔除）
clean = []
for k, r in enumerate(dedup):
    lo = max(0, k - 4)
    hi = min(len(dedup), k + 5)
    neigh = sorted(x["speed"] for x in dedup[lo:hi])
    med = statistics.median(neigh)
    if abs(r["speed"] - med) > 40:
        continue
    clean.append(r)

print("clean points", len(clean))

with open(RAW, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["frame_i", "t_video_s", "lap_s", "speed_kmh"])
    for r in recs:
        w.writerow([r["i"], r["t_video"], r["lap"], r["speed"]])

with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["t_s", "speed_kmh"])
    for r in clean:
        w.writerow([f"{r['lap']:.2f}", r["speed"]])
print("saved", OUT)
