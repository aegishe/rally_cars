import json, os, sys
from multiprocessing import Pool

SRC = ".tmp/denza_hud"
OUTDIR = ".tmp/denza_ocr"
os.makedirs(OUTDIR, exist_ok=True)
files = sorted(f for f in os.listdir(SRC) if f.endswith(".jpg"))
N = len(files)
WORKERS = 8
chunk = (N + WORKERS - 1) // WORKERS


def work(args):
    w, start, end = args
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR()
    out_path = os.path.join(OUTDIR, f"part{w}.jsonl")
    done = 0
    if os.path.exists(out_path):
        with open(out_path, encoding="utf-8") as fh:
            done = sum(1 for _ in fh)
    with open(out_path, "a", encoding="utf-8") as out:
        for i in range(start + done, end):
            fn = files[i]
            r, _ = ocr(os.path.join(SRC, fn))
            items = [(it[1], round(float(it[2]), 2)) for it in (r or [])]
            rec = {"i": i + 1, "file": fn, "t": (i - 1) / 5.0, "items": items}
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out.flush()
    return w, end - start


if __name__ == "__main__":
    tasks = []
    for w in range(WORKERS):
        s = w * chunk
        e = min(s + chunk, N)
        if s < e:
            tasks.append((w, s, e))
    with Pool(WORKERS) as p:
        for r in p.imap_unordered(work, tasks):
            print("worker done", r, flush=True)
    # merge
    recs = {}
    for w in range(WORKERS):
        p = os.path.join(OUTDIR, f"part{w}.jsonl")
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                    recs[r["i"]] = r
                except Exception:
                    pass
    with open("track/denza_hud_ocr.jsonl", "w", encoding="utf-8") as fh:
        for i in sorted(recs):
            fh.write(json.dumps(recs[i], ensure_ascii=False) + "\n")
    print("merged", len(recs), "of", N)
