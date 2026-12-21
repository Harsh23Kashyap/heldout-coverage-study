"""Compare the clean rerun of AMENDMENT-3.md and AMENDMENT-4.md with the first runs, by PROTOCOL.md's rerun rule.

Every per-cell value must be equal (exact); only "seconds" and directory paths are excluded. Summaries are
compared field by field with the same exclusions. Receipts must show the fresh venv python and exit 0.

Usage: compare_rerun_amendments.py <out_json>
"""
import glob
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRESH = os.path.join(PKG, "private/rerun-env-amend/.venv/bin/python")
PAIRS = [("results/colmatch-run1", "results/colmatch-rerun"), ("results/os-run1", "results/os-rerun")]
SUMMARIES = [("results/colmatch-run1-summary.json", "results/colmatch-rerun-summary.json"),
             ("results/os-run1-summary.json", "results/os-rerun-summary.json")]
EXCLUDE = {"seconds", "run_dir", "colmatch_run_dir", "stored_run_dir"}


def diff(a, b, path, out):
    """Appends every differing leaf path; returns the number of leaves compared."""
    if isinstance(a, dict) and isinstance(b, dict):
        n = 0
        for k in sorted(set(a) | set(b)):
            if k in EXCLUDE:
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: present in one only")
                continue
            n += diff(a[k], b[k], f"{path}/{k}", out)
        return n
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
            return 1
        return sum(diff(x, y, f"{path}[{i}]", out) for i, (x, y) in enumerate(zip(a, b)))
    if a != b or type(a) is not type(b):
        out.append(f"{path}: {a!r} vs {b!r}")
    return 1


def main():
    out = sys.argv[1]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    differences, counts, receipts = [], {}, {}
    for first, second in PAIRS:
        fa = {os.path.basename(p) for p in glob.glob(os.path.join(PKG, first, "cells", "*.json"))}
        fb = {os.path.basename(p) for p in glob.glob(os.path.join(PKG, second, "cells", "*.json"))}
        if fa != fb:
            differences.append(f"{second}: cell set differs ({len(fa)} vs {len(fb)})")
        n = 0
        for name in sorted(fa & fb):
            a = json.load(open(os.path.join(PKG, first, "cells", name)))
            b = json.load(open(os.path.join(PKG, second, "cells", name)))
            n += diff(a, b, f"{second}/cells/{name}", differences)
        counts[second] = {"cells_first": len(fa), "cells_rerun": len(fb), "values_compared": n}
        ok = 0
        for p in sorted(glob.glob(os.path.join(PKG, second, "receipts", "*.json.gz"))):
            with gzip.open(p) as f:
                r = json.load(f)
            if r["returncode"] == 0 and not r["timed_out"] and r["cmd"][0] == FRESH:
                ok += 1
            else:
                differences.append(f"{os.path.relpath(p, PKG)}: returncode {r['returncode']}, python {r['cmd'][0]}")
        receipts[second] = ok
    for first, second in SUMMARIES:
        n = diff(json.load(open(os.path.join(PKG, first))), json.load(open(os.path.join(PKG, second))), second, differences)
        counts[second] = {"values_compared": n}
    rec = {"label": "clean rerun",
           "scope": "AMENDMENT-3.md column-matched control (400 cells) and AMENDMENT-4.md order-statistic run (100 cells); "
                    "results/rerun.json, the first rerun record, covers the sealed cohort and is unchanged",
           "environment": "fresh venv built from the sealed environment/uv.lock with uv sync --frozen --no-cache into "
                          "private/rerun-env-amend/.venv (UV_NO_CACHE=1, wheels downloaded again); src/ and validate/ "
                          "__pycache__ removed before the run; workers get one BLAS thread and PYTHONHASHSEED=0 from the runners",
           "commands": [
               "cd environment && UV_PROJECT_ENVIRONMENT=<pkg>/private/rerun-env-amend/.venv UV_NO_CACHE=1 uv sync --frozen --no-cache --no-install-project -p /usr/bin/python3",
               "cd toolkit && PRT_HEAVY_GB=2 python3 -m prt heavy -- <fresh python> -B <pkg>/src/run_colmatch.py <pkg>/results/eval-run1c <pkg>/results/colmatch-rerun --workers 6",
               "cd toolkit && PRT_HEAVY_GB=2 python3 -m prt heavy -- <fresh python> -B <pkg>/src/run_os.py <pkg>/results/os-rerun --alphas 0.05 --workers 6",
               "<fresh python> -B <pkg>/src/analyze_colmatch.py <pkg>/results/eval-run1c <pkg>/results/colmatch-rerun <pkg>/results/colmatch-rerun-summary.json",
               "<fresh python> -B <pkg>/src/analyze_os.py <pkg>/results/os-rerun <pkg>/results/os-rerun-summary.json",
               "python3 validate/compare_rerun_amendments.py results/rerun-amendments.json"],
           "compared": ["results/colmatch-rerun/cells/*.json vs results/colmatch-run1/cells/*.json: every field except seconds",
                        "results/os-rerun/cells/*.json vs results/os-run1/cells/*.json: every field except seconds",
                        "results/colmatch-rerun-summary.json vs results/colmatch-run1-summary.json: every field except run directories",
                        "results/os-rerun-summary.json vs results/os-run1-summary.json: every field except run_dir",
                        "receipts: every command runs the fresh venv python and exits 0"],
           "excluded_fields": sorted(EXCLUDE),
           "tolerances": {"per-cell values": "exact (PROTOCOL.md Rerun tolerance)", "summaries": "exact"},
           "counts": counts, "receipts_ok": receipts,
           "matched": not differences, "differences": differences[:50], "n_differences": len(differences)}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']}  differences {len(differences)}  {json.dumps(counts)}  receipts ok {receipts}")


if __name__ == "__main__":
    main()
