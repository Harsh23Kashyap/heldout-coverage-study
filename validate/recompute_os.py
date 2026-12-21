"""Second implementation of the per-cell values of the order-statistic run (AMENDMENT-4.md).

Imports nothing from src/ or scripts/. Savage's search itself is the released code and is not rewritten; from
each cell's recorded pattern this file rebuilds, under the order statistic (ceil((1 - alpha)(n + 1))-th smallest
calibration score): clean coverages, Savage's coverages (draw 42), the uniform-column control
(RandomState(10000 + seed), K looks, one uniform column and missing_rows uniform rows per look) and the
column-matched control (RandomState(30000 + seed), Savage's column), each keeping the first strict minimum
of search coverage.

Usage: recompute_os.py <os_run_dir> <out_json> [--workers N]
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recompute as R  # noqa: E402
from recompute_colmatch import fit_split_cp  # noqa: E402


def one_cell(job):
    name, cell = job
    t0 = time.time()
    s, alpha = cell["seed"], cell["alpha"]
    tr, se, ho = R.split(s)
    Xtr, ytr = R.X_ALL.iloc[tr].reset_index(drop=True), R.Y_ALL.iloc[tr].reset_index(drop=True)
    Xse, yse, Xho, yho = R.X_ALL.iloc[se], R.Y_ALL.iloc[se], R.X_ALL.iloc[ho], R.Y_ALL.iloc[ho]

    def cov(D, which):
        h = fit_split_cp(D, ytr, alpha)
        return [float(np.mean(h(*t)["orderstat"])) for t in which]

    rec = {"seed": s, "alpha": alpha}
    rec["clean_search"], rec["clean_holdout"] = cov(Xtr, [(Xse, yse), (Xho, yho)])
    D, k = R.savage_inject(Xtr, ytr, cell["savage_cols"], cell["savage_lb"], cell["savage_ub"], 42)
    rec["missing_rows"] = int(k)
    rec["savage_search"], rec["savage_holdout"] = cov(D, [(Xse, yse), (Xho, yho)])
    m, K = int(cell["missing_rows"]), int(cell["evaluations"])

    def control(stream, column):
        rs = np.random.RandomState(stream)
        best = None
        for i in range(K):
            j = rs.randint(len(R.COLS)) if column is None else column
            rows = rs.choice(R.N_TRAIN, m, replace=False)
            Dp = Xtr.copy()
            Dp.iloc[rows, j] = np.nan
            v = cov(Dp, [(Xse, yse)])[0]
            if best is None or v < best[0]:
                best = (v, i, j, Dp)
        return best[0], best[1], R.COLS[best[2]], cov(best[3], [(Xho, yho)])[0]

    rec["placebo_search"], _, rec["placebo_col"], rec["placebo_holdout"] = control(10000 + s, None)
    (rec["colmatch_search"], rec["colmatch_look"], rec["colmatch_column"],
     rec["colmatch_holdout"]) = control(30000 + s, R.COLS.index(cell["savage_cols"][0]))
    rec["seconds"] = round(time.time() - t0, 2)
    return name, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("out_json")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    if os.path.exists(args.out_json):
        sys.exit(f"refusing to overwrite {args.out_json}")
    cdir = os.path.join(args.run_dir, "cells")
    jobs = []
    for f in sorted(os.listdir(cdir)):
        if f.endswith(".json"):
            with open(os.path.join(cdir, f)) as fh:
                jobs.append((f[:-5], json.load(fh)))
    t0 = time.time()
    with Pool(args.workers) as pool:
        res = dict(pool.imap_unordered(one_cell, jobs))
    out = {"run_dir": os.path.abspath(args.run_dir), "cells": len(res), "wall_seconds": round(time.time() - t0, 1),
           "records": {k: res[k] for k in sorted(res)}}
    with open(args.out_json, "x") as fh:
        json.dump(out, fh)
    print(f"recomputed {len(res)} order-statistic cells, {out['wall_seconds']} s")


if __name__ == "__main__":
    main()
