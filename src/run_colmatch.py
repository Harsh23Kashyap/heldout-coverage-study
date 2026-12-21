"""Run the column-matched control (AMENDMENT-3.md) on every stored cell of a run, one subprocess and one receipt per cell.

Usage: run_colmatch.py <stored_run_dir> <out_run_dir> [--workers N]
Refuses to start unless both seals are intact; refuses an existing out_run_dir.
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

SEALS = ["results/freeze.json", "results/freeze-amendment-3.json"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stored_run_dir")
    ap.add_argument("out_run_dir")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    for s in SEALS:
        if not os.path.exists(os.path.join(PKG, s)):
            sys.exit(f"no seal {s}, refusing to run")
        broken = integrity.check_seal(PKG, s)
        if broken:
            sys.exit(f"seal {s} broken, refusing to run: {broken}")
    out_dir = os.path.abspath(args.out_run_dir)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    src_cells = os.path.join(os.path.abspath(args.stored_run_dir), "cells")
    names = sorted(f[:-5] for f in os.listdir(src_cells) if f.endswith(".json"))
    os.makedirs(os.path.join(out_dir, "cells"))
    os.makedirs(os.path.join(out_dir, "receipts"))
    progress = os.path.join(out_dir, "progress.jsonl")
    py = sys.executable
    worker = os.path.join(PKG, "src", "colmatch.py")
    env = {"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
           "VECLIB_MAXIMUM_THREADS": "1", "PYTHONHASHSEED": "0"}

    def one(name):
        src = os.path.join(src_cells, name + ".json")
        out = os.path.join(out_dir, "cells", name + ".json")
        rc = integrity.run_with_receipt([py, worker, src, out], os.path.join(out_dir, "receipts", name + ".json.gz"),
                                        cwd=PKG, timeout=3600, env=env, inputs=(src,))
        integrity.append_progress(progress, {"cell": name, "returncode": rc["returncode"], "seconds": rc["seconds"],
                                             "at": time.strftime("%H:%M:%S")})
        return name, rc["returncode"]

    with ThreadPoolExecutor(args.workers) as ex:
        results = list(ex.map(one, names))
    failed = [n for n, rc in results if rc != 0]
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump({"stored_run_dir": os.path.abspath(args.stored_run_dir), "cells": len(names), "failed": failed}, f, indent=1)
    print(f"{len(names) - len(failed)}/{len(names)} cells ok; failed: {failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
