"""Run `bench try run --renderer word` over the tryout set, one fixture at a time; log every outcome.
usage: try_loop.py <step-dir> <mode: identity|docx4j> [limit]"""
import csv, json, os, subprocess, sys, time
from pathlib import Path
REPO = Path("/Users/jharrop/git/neurotic_docx_bench"); ROOT = Path.home() / "neurotic_bench_docx4j/tryout_root"
BIN = Path.home() / "neurotic_bench_docx4j/bin"
step, mode = Path(sys.argv[1]).resolve(), sys.argv[2]; limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
rows = list(csv.DictReader(open(ROOT / "corpus/tryout/tryout_100.csv")))[:limit]
log = step / "loop.jsonl"; done = {json.loads(l)["stem"] for l in open(log)} if log.exists() else set()
env = {**os.environ, "BENCH_NO_UPDATE": "1"}
for i, r in enumerate(rows, 1):
    stem = r["pair_stem"]
    if stem in done: continue
    if mode == "identity":
        tool = f"{BIN}/word-identity {ROOT / r['docx_redline_word']} {{base}} {{next}} {{out}}"
    else:
        tool = f"{BIN}/docx4j-compare {{base}} {{next}} {{out}}"
    out_json = step / "try" / f"{stem}.json"
    cmd = ["uv", "run", "bench", "try", "run", "--root", str(ROOT), "--fixture", stem, "--task", "redline",
           "--tool", tool, "--renderer", "word", "--against", str(ROOT / r["pdf_redline_word"]),
           "--out", str(step / "runs" / stem), "--json", str(out_json)]
    t = time.monotonic()
    p = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True)
    (step / "runs" / stem).mkdir(parents=True, exist_ok=True)
    (step / "runs" / stem / "try.log").write_text(p.stdout + "\n--- stderr ---\n" + p.stderr)
    rec = {"stem": stem, "exit": p.returncode, "seconds": round(time.monotonic() - t, 1), "json": out_json.is_file()}
    if out_json.is_file():
        rep = json.loads(out_json.read_text()); rec["overall"] = rep["tool"]["overall"]; rec["overall_raw"] = rep["tool"]["overall_raw"]
        rec["pages"] = [rep["tool"]["page_count_oracle"], rep["tool"]["page_count_candidate"]]
    else:
        rec["error"] = " ".join((p.stderr or p.stdout).split())[-600:]
    with open(log, "a") as fh: fh.write(json.dumps(rec) + "\n")
    print(i, json.dumps(rec)[:300], flush=True)
