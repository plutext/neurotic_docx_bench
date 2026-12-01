"""Convert the published docx_to_pdf cohort (results/wordcraft_20261014_fresh/conversions.csv) with docx4j-pdf.
One JVM per document, 120 s limit, every outcome logged to convert.jsonl."""
import csv, json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

repo, wrapper, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 6
pdf_dir, log_dir = out / "pdf", out / "logs"; pdf_dir.mkdir(parents=True, exist_ok=True); log_dir.mkdir(exist_ok=True)
rows = list(csv.DictReader(open(repo / "results/wordcraft_20261014_fresh/conversions.csv")))
done = {json.loads(l)["stem"] for l in open(out / "convert.jsonl")} if (out / "convert.jsonl").exists() else set()

def one(r):
    stem = r["stem"]; dest = pdf_dir / f"{stem}.pdf"; dest.unlink(missing_ok=True)
    t = time.monotonic()
    with open(log_dir / f"{stem}.log", "w") as log:
        try:
            p = subprocess.run([wrapper, str(repo / r["docx"]), str(dest)], stdout=log, stderr=subprocess.STDOUT, timeout=120)
            status = "ok" if p.returncode == 0 and dest.is_file() and dest.stat().st_size > 0 else f"exit {p.returncode}"
        except subprocess.TimeoutExpired:
            status = "timeout"
    if status != "ok": dest.unlink(missing_ok=True)
    return {"stem": stem, "state": r["state"], "status": status, "seconds": round(time.monotonic() - t, 2)}

with ThreadPoolExecutor(workers) as ex, open(out / "convert.jsonl", "a") as fh:
    for i, rec in enumerate(ex.map(one, [r for r in rows if r["stem"] not in done]), 1):
        fh.write(json.dumps(rec) + "\n"); fh.flush()
        if i % 25 == 0: print(i, "done", flush=True)
print("finished")
