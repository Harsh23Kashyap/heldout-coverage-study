"""Run the order-statistic cohort of AMENDMENT-4.md: seeds 200 to 299, Split CP, one subprocess and one receipt per cell.

Usage: run_os.py <run_dir> [--alphas 0.05 ...] [--workers N]
Refuses to start unless all three seals are intact; refuses an existing run_dir.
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

SEALS = ["results/freeze.json", "results/freeze-amendment-3.json", "results/freeze-amendment-4.json"]
SEEDS = list(range(200, 300))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--alphas", type=float, nargs="+", default=[0.05])
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    for s in SEALS:
        if not os.path.exists(os.path.join(PKG, s)):
            sys.exit(f"no seal {s}, refusing to run")
        broken = integrity.check_seal(PKG, s)
        if broken:
            sys.exit(f"seal {s} broken, refusing to run: {broken}")
    run_dir = os.path.abspath(args.run_dir)
    if os.path.exists(run_dir):
        sys.exit(f"refusing to overwrite {run_dir}")
    os.makedirs(os.path.join(run_dir, "cells"))
    os.makedirs(os.path.join(run_dir, "receipts"))
    progress = os.path.join(run_dir, "progress.jsonl")
    py = sys.executable
    worker = os.path.join(PKG, "src", "worker_os.py")
    env = {"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
           "VECLIB_MAXIMUM_THREADS": "1", "PYTHONHASHSEED": "0"}

    def one(cell):
        s, a = cell
        name = f"s{s}_split_cp_os_a{a}"
        out = os.path.join(run_dir, "cells", name + ".json")
        rc = integrity.run_with_receipt([py, worker, str(s), str(a), out],
                                        os.path.join(run_dir, "receipts", name + ".json.gz"),
                                        cwd=PKG, timeout=3600, env=env)
        integrity.append_progress(progress, {"cell": name, "returncode": rc["returncode"], "seconds": rc["seconds"],
                                             "at": time.strftime("%H:%M:%S")})
        return name, rc["returncode"]

    todo = [(s, a) for s in SEEDS for a in args.alphas]
    with ThreadPoolExecutor(args.workers) as ex:
        results = list(ex.map(one, todo))
    failed = [n for n, rc in results if rc != 0]
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump({"cohort": "order statistic, seeds 200 to 299", "alphas": args.alphas, "cells": len(todo),
                   "failed": failed}, f, indent=1)
    print(f"{len(todo) - len(failed)}/{len(todo)} cells ok; failed: {failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
