"""Compare the clean rerun (results/eval-run2) with the primary run (results/eval-run1c) by the PROTOCOL.md rule.

Rule: every per-cell value must be equal (only `seconds` excluded). If any value differs, the primary optimism
of the two runs must agree within 0.1 points and the difference is reported. The analysis outputs of the
rerun are compared with the primary run's analysis outputs on every field except the run directory.

Usage: compare_rerun.py <out_json>
"""
import gzip
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_eval as v  # noqa: E402

PRIMARY, RERUN = "results/eval-run1c", "results/eval-run2"
FRESH_PY = "private/rerun-env/.venv/bin/python"
ANALYSES = [("results/eval-run1c-summary.json", "results/eval-run2-summary.json"),
            ("results/eval-run1c-secondary.json", "results/eval-run2-secondary.json"),
            ("results/eval-run1c-flag-auc.json", "results/eval-run2-flag-auc.json")]
TOL = 0.1


def diff(a, b, path=""):
    """Paths where two JSON values differ, ignoring run_dir keys."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k == "run_dir":
                continue
            out += diff(a.get(k), b.get(k), f"{path}.{k}" if path else k)
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff(x, y, f"{path}[{i}]")
        return out
    return [] if a == b else [path]


def main():
    out = v.rel(sys.argv[1]) if len(sys.argv) > 1 else v.rel("results/rerun.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    p, r = v.load_run(PRIMARY), v.load_run(RERUN)
    names = sorted(set(p["cells"]) | set(r["cells"]))
    differences, compared_values = [], 0
    for n in names:
        a, b = p["cells"].get(n), r["cells"].get(n)
        if a is None or b is None:
            differences.append({"cell": n, "field": "(cell)", "primary": a is not None, "rerun": b is not None})
            continue
        for k in sorted(set(a) | set(b)):
            if k == "seconds":
                continue
            compared_values += 1
            if a.get(k) != b.get(k):
                differences.append({"cell": n, "field": k, "primary": a.get(k), "rerun": b.get(k)})

    fresh = os.path.join(v.PKG, FRESH_PY)
    rec_env = [n for n, x in r["receipts"].items() if not (x["cmd"] and x["cmd"][0] == fresh and x["returncode"] == 0)]
    prog_ok = len(r["progress"]) == 400 and all(x["returncode"] == 0 for x in r["progress"])

    sp = v.group_stats(p["cells"])["split_cp|0.05"]["optimism"]
    sr = v.group_stats(r["cells"])["split_cp|0.05"]["optimism"] if len(r["cells"]) else None

    analysis_diffs = {}
    for a, b in ANALYSES:
        if os.path.exists(v.rel(b)):
            analysis_diffs[b] = diff(v.load_json(a), v.load_json(b))
        else:
            analysis_diffs[b] = ["(file missing)"]
    analyses_match = all(not d for d in analysis_diffs.values())

    exact = not differences and len(r["cells"]) == 400
    matched = exact and analyses_match and not rec_env and prog_ok
    rec = {
        "label": "clean rerun",
        "environment": ("fresh venv built from the sealed environment/uv.lock with `uv sync --frozen --no-cache` into "
                        f"{FRESH_PY} (uv cache disabled, wheels downloaded again; same 25 packages as environment/.venv); "
                        "no __pycache__ in src/ before the run; workers get one BLAS thread and PYTHONHASHSEED=0 from the runner"),
        "commands": [
            "cd environment && UV_PROJECT_ENVIRONMENT=./private/rerun-env/.venv uv sync --frozen --no-cache --no-install-project -p /usr/bin/python3",
            "cd ../../toolkit && python3 -m prt heavy -- ./private/rerun-env/.venv/bin/python ./src/run_cohort.py eval ./results/eval-run2 --workers 6",
            "./private/rerun-env/.venv/bin/python ./src/analyze.py ./results/eval-run2 ./results/eval-run2-summary.json",
            "./private/rerun-env/.venv/bin/python ./scripts/secondary.py ./results/eval-run2 ./results/eval-run2-secondary.json",
            "./private/rerun-env/.venv/bin/python ./scripts/flag_auc.py ./results/eval-run2 ./results/eval-run2-flag-auc.json",
            "python3 validate/compare_rerun.py results/rerun.json",
        ],
        "compared": ["results/eval-run2/cells/*.json: every field except seconds, exact equality, 400 cells",
                     "results/eval-run2-summary.json vs results/eval-run1c-summary.json: every field except run_dir",
                     "results/eval-run2-secondary.json vs results/eval-run1c-secondary.json: every field except run_dir",
                     "results/eval-run2-flag-auc.json vs results/eval-run1c-flag-auc.json: every field except run_dir",
                     "results/eval-run2/receipts: every command runs the fresh venv python and exits 0"],
        "excluded_fields": ["seconds", "run_dir"],
        "tolerances": {"per-cell values": "exact (PROTOCOL.md Rerun tolerance)",
                       "primary optimism if any cell differs": f"{TOL} coverage points"},
        "cells_primary": len(p["cells"]), "cells_rerun": len(r["cells"]),
        "values_compared": compared_values,
        "receipts_not_fresh_or_failed": rec_env,
        "progress_all_exit_0": prog_ok,
        "analysis_differences": analysis_diffs,
        "primary_optimism": {"primary_run": {k: round(sp[k], 4) for k in ("mean", "lo", "hi")},
                             "rerun": {k: round(sr[k], 4) for k in ("mean", "lo", "hi")} if sr else None},
        "matched": matched,
        "differences": differences[:200],
        "n_differences": len(differences),
    }
    if differences and sr:
        rec["within_tolerance"] = abs(sp["mean"] - sr["mean"]) <= TOL
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={matched} cells {len(r['cells'])}/400 values {compared_values} differences {len(differences)} "
          f"analyses_match={analyses_match} fresh_receipts_bad={len(rec_env)}")


if __name__ == "__main__":
    main()
