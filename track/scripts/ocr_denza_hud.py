import json, os, re, sys
from rapidocr_onnxruntime import RapidOCR

SRC = ".tmp/denza_hud"
OUT = "track/denza_hud_ocr.jsonl"
ocr = RapidOCR()

files = sorted(f for f in os.listdir(SRC) if f.endswith(".jpg"))
done = 0
if os.path.exists(OUT):
    with open(OUT, encoding="utf-8") as fh:
        done = sum(1 for _ in fh)
    print("resume from", done)

with open(OUT, "a", encoding="utf-8") as out:
    for i, fn in enumerate(files):
        if i < done:
            continue
        r, _ = ocr(os.path.join(SRC, fn))
        items = [(it[1], round(float(it[2]), 2)) for it in (r or [])]
        rec = {"i": i + 1, "file": fn, "t": (i - 1) / 5.0, "items": items}
        out.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if i % 200 == 0:
            out.flush()
            print(i, fn, items, flush=True)
print("done")
