"""Score docx4j's PDFs of the published cohort the way results/wordcraft_20261014_fresh/score_run.py scored
every other converter: pipeline.score_pdf_pair at 144 dpi against the cohort's Word 16.115 PDF.
Missing/unreadable candidates score 0 (intent-to-treat)."""
import csv, hashlib, json, os, random, statistics, sys, tempfile
os.environ.setdefault("BENCH_DEVICE", "mps")
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import pymupdf
from neurotic_docx_bench.pipeline import score_pdf_pair
from neurotic_docx_bench.content_cache import scorer_fingerprint
from neurotic_docx_bench import kernels

repo, out, label = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
jobs = int(os.environ.get("SCORE_WORKERS", "3"))

def one(task):
    stem, oracle, cand = task
    with tempfile.TemporaryDirectory(prefix="d4j-score-") as tmp:
        row = score_pdf_pair(Path(oracle), Path(cand), Path(tmp), dpi=144, key=stem, cache=None,
                             renderer_id="oracle:microsoft_word-16.115")
    row["scorer_backend"] = kernels.backend_id()
    return stem, row

def boot_median(xs, n=2000, seed=42):
    rng = random.Random(seed); ms = sorted(statistics.median(rng.choices(xs, k=len(xs))) for _ in range(n))
    return [ms[int(0.025 * n)], ms[int(0.975 * n) - 1]]

def main():
    rows_csv = list(csv.DictReader(open(repo / "results/wordcraft_20261014_fresh/conversions.csv")))
    ck = out / "scores.checkpoint.jsonl"
    rows = {}
    if ck.exists():
        for l in ck.read_text().splitlines():
            if l.endswith("}"): v = json.loads(l); rows[v["id"]] = v["result"]
    failures, tasks = {}, []
    for r in rows_csv:
        stem = r["stem"]; oracle = repo / r["word_pdf"]; cand = out / "pdf" / f"{stem}.pdf"
        assert hashlib.sha256(oracle.read_bytes()).hexdigest() == r["word_pdf_sha256"], stem
        if stem in rows: continue
        if not cand.exists(): failures[stem] = {"stage": "tool_output", "error": "missing candidate PDF"}; continue
        try:
            with pymupdf.open(cand) as d: assert d.page_count > 0
        except Exception as ex: failures[stem] = {"stage": "tool_output", "error": str(ex)}; continue
        tasks.append((stem, str(oracle), str(cand)))
    print("scoring", len(tasks), "remaining;", len(rows), "done;", len(failures), "failed", flush=True)
    with ProcessPoolExecutor(max_workers=jobs, initializer=kernels.worker_init, initargs=(jobs,)) as pool:
        futs = {pool.submit(one, t): t[0] for t in tasks}
        for i, f in enumerate(as_completed(futs), 1):
            stem = futs[f]
            try:
                stem, row = f.result(); rows[stem] = row
                with ck.open("a") as fh: fh.write(json.dumps({"id": stem, "result": row}, default=str) + "\n")
            except Exception as ex: failures[stem] = {"stage": "score", "error": repr(ex)}
            if i % 25 == 0: print(i, "/", len(tasks), flush=True)
    keys = [r["stem"] for r in rows_csv]
    v1 = [rows[k]["overall_score"] if k in rows else 0.0 for k in keys]
    pf = [rows[k]["overall_score_pagefair"] if k in rows else 0.0 for k in keys]
    ok = [k for k in keys if k in rows]
    def figs(xs, field):
        sc = [rows[k][field] for k in ok]
        return {"itt_mean": statistics.mean(xs), "itt_median": statistics.median(xs), "ci95_itt_median": boot_median(xs),
                "mean_scored": statistics.mean(sc) if sc else None, "median_scored": statistics.median(sc) if sc else None,
                "eq_100": sum(x >= 100 for x in xs), "ge_90": sum(x >= 90 for x in xs), "lt_50": sum(x < 50 for x in xs)}
    by_state = {}
    for r in rows_csv:
        by_state.setdefault(r["state"], []).append(rows[r["stem"]]["overall_score"] if r["stem"] in rows else 0.0)
    report = {"tool": label, "cohort": "results/wordcraft_20261014_fresh/conversions.csv", "n": len(keys), "scored": len(ok),
              "failed": len(keys) - len(ok), "failures": failures, "dpi": 144, "scorer_fingerprint": scorer_fingerprint(),
              "scorer_backend": kernels.backend_id(), "v1": figs(v1, "overall_score"), "pagefair": figs(pf, "overall_score_pagefair"),
              "page_mismatches": sum(bool(rows[k]["page_count_mismatch"]) for k in ok),
              "by_state_v1": {s: {"n": len(x), "itt_mean": statistics.mean(x), "itt_median": statistics.median(x)} for s, x in by_state.items()},
              "rows": rows}
    (out / "docx4j_docx_to_pdf.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("rows", "failures")}, indent=1, default=str))

if __name__ == "__main__":
    main()
