"""Run every (seed, method, alpha) cell of a cohort, one subprocess and one gzip receipt per cell.

Usage: run_cohort.py dev|eval <run_dir> [--workers N]
The eval cohort refuses to start unless the protocol seal is intact. Both refuse an existing run_dir.
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

COHORTS = {"dev": list(range(0, 5)), "eval": list(range(100, 200))}
METHODS = ["split_cp", "cp_mda_nested"]
ALPHAS = [0.05, 0.2]


def cells(cohort):
    return [(s, m, a) for s in COHORTS[cohort] for m in METHODS for a in ALPHAS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cohort", choices=sorted(COHORTS))
    ap.add_argument("run_dir")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    if args.cohort == "eval":
        if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
            sys.exit("no protocol seal (results/freeze.json), refusing to run")
        broken = integrity.check_seal(PKG)
        if broken:
            sys.exit(f"seal broken, refusing to run: {broken}")
    run_dir = os.path.abspath(args.run_dir)
    if os.path.exists(run_dir):
        sys.exit(f"refusing to overwrite {run_dir}")
    os.makedirs(os.path.join(run_dir, "cells"))
    os.makedirs(os.path.join(run_dir, "receipts"))
    progress = os.path.join(run_dir, "progress.jsonl")
    py = sys.executable
    worker = os.path.join(PKG, "src", "worker.py")
    env = {"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
           "VECLIB_MAXIMUM_THREADS": "1", "PYTHONHASHSEED": "0"}

    def one(cell):
        s, m, a = cell
        name = f"s{s}_{m}_a{a}"
        out = os.path.join(run_dir, "cells", name + ".json")
        rc = integrity.run_with_receipt([py, worker, str(s), m, str(a), out],
                                        os.path.join(run_dir, "receipts", name + ".json.gz"),
                                        cwd=PKG, timeout=3600, env=env)
        integrity.append_progress(progress, {"cell": name, "returncode": rc["returncode"], "seconds": rc["seconds"],
                                             "at": time.strftime("%H:%M:%S")})
        return name, rc["returncode"]

    todo = cells(args.cohort)
    with ThreadPoolExecutor(args.workers) as ex:
        results = list(ex.map(one, todo))
    failed = [n for n, rc in results if rc != 0]
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump({"cohort": args.cohort, "cells": len(todo), "failed": failed}, f, indent=1)
    print(f"{len(todo) - len(failed)}/{len(todo)} cells ok; failed: {failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
