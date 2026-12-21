"""Second implementation of the column-matched random control (AMENDMENT-3.md), per stored cell.

Imports nothing from src/ or scripts/. The data, split, Split CP fit, CP-MDA-Nested calibration and Savage's
missing-value injection come from validate/recompute.py (the earlier second implementation); this file adds
per-row held-out hits and the control itself, written from the amendment text:
  column = savage_cols[0]; missing count = missing_rows; looks = evaluations (K);
  rows: K draws of missing_rows training rows without replacement from RandomState(30000 + seed);
  keep the draw with the lowest search coverage (strict <, first minimum kept) under the numpy quantile;
  Split CP also: the order statistic rescore of that draw and a separate order-statistic minimum.

Usage: recompute_colmatch.py <stored_run_dir> <out_json> [--workers N]
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402
from sklearn.experimental import enable_iterative_imputer  # noqa: E402,F401
from sklearn.impute import IterativeImputer  # noqa: E402
from sklearn.linear_model import LinearRegression, QuantileRegressor  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recompute as R  # noqa: E402  (validate/, not producer code)

warnings.filterwarnings("ignore")
STREAM = 30_000


def fit_split_cp(D, ytr, alpha):
    """Returns hits(X, y) -> {"numpy": array, "orderstat": array}."""
    q = np.random.RandomState(0).permutation(len(D))
    f, c = q[:R.N_FIT], q[R.N_FIT:]
    imp = IterativeImputer(random_state=0).fit(D.iloc[f].values)
    lr = LinearRegression().fit(imp.transform(D.iloc[f].values), ytr.iloc[f].values)
    r = np.abs(ytr.iloc[c].values - lr.predict(imp.transform(D.iloc[c].values)))
    qs = {"numpy": np.quantile(r, R.level(alpha, len(r))), "orderstat": R.order_stat(r, alpha)}

    def hits(X, y):
        e = np.abs(y.values - lr.predict(imp.transform(X.values)))
        return {k: (e <= v).astype(int) for k, v in qs.items()}
    return hits


def fit_mda(D, ytr, alpha):
    """CP-MDA-Nested as in recompute.cp_mda_nested, returning per-row hits under the numpy quantile."""
    q = np.random.RandomState(0).permutation(len(D))
    f, c = q[:R.N_FIT], q[R.N_FIT:]
    Xf, Xc = D.iloc[f].values, D.iloc[c].values
    imp = IterativeImputer(random_state=0).fit(Xf)

    def feats(A):
        return np.concatenate([imp.transform(A), np.isnan(A).astype(float)], axis=1)

    yf = ytr.iloc[f].values
    lo = QuantileRegressor(quantile=alpha / 2, alpha=0, solver="highs").fit(feats(Xf), yf)
    hi = QuantileRegressor(quantile=1 - alpha / 2, alpha=0, solver="highs").fit(feats(Xf), yf)
    Fc, yc = feats(Xc), ytr.iloc[c].values
    sc = np.maximum(lo.predict(Fc) - yc, yc - hi.predict(Fc))
    n = len(sc)
    Mc = np.isnan(Xc)
    patterns = np.unique(Mc, axis=0)

    def hits(X, y):
        T = X.values.astype(float)
        nt = len(T)
        L, U = np.empty((nt, n)), np.empty((nt, n))
        for p in patterns:
            sel = np.all(Mc == p, axis=1)
            Tm = T.copy()
            Tm[:, p] = np.nan
            Fm = np.concatenate([imp.transform(Tm), np.tile(p.astype(float), (nt, 1))], axis=1)
            L[:, sel] = sc[sel][None, :] - lo.predict(Fm)[:, None]
            U[:, sel] = sc[sel][None, :] + hi.predict(Fm)[:, None]
        lv = R.level(alpha, n)
        lower, upper = -np.quantile(L, lv, axis=1), np.quantile(U, lv, axis=1)
        return {"numpy": ((y.values >= lower) & (y.values <= upper)).astype(int)}
    return hits


def one_cell(job):
    name, cell = job
    t0 = time.time()
    s, method, alpha = cell["seed"], cell["method"], cell["alpha"]
    tr, se, ho = R.split(s)
    Xtr, ytr = R.X_ALL.iloc[tr].reset_index(drop=True), R.Y_ALL.iloc[tr].reset_index(drop=True)
    Xse, yse = R.X_ALL.iloc[se], R.Y_ALL.iloc[se]
    Xho, yho = R.X_ALL.iloc[ho], R.Y_ALL.iloc[ho]
    fit = fit_split_cp if method == "split_cp" else fit_mda
    kinds = ("numpy", "orderstat") if method == "split_cp" else ("numpy",)

    def score(D):
        h = fit(D, ytr, alpha)
        hs, hh = h(Xse, yse), h(Xho, yho)
        return {k: (float(np.mean(hs[k])), hh[k]) for k in kinds}

    clean = score(Xtr)
    Dsav, k = R.savage_inject(Xtr, ytr, cell["savage_cols"], cell["savage_lb"], cell["savage_ub"], 42)
    sav = score(Dsav)
    col = R.COLS.index(cell["savage_cols"][0])
    m, K = int(cell["missing_rows"]), int(cell["evaluations"])
    rs = np.random.RandomState(STREAM + s)
    best = {kd: [np.inf, None, None] for kd in kinds}
    for i in range(K):
        rows = rs.choice(R.N_TRAIN, size=m, replace=False)
        D = Xtr.copy()
        D.iloc[rows, col] = np.nan
        sc = score(D)
        for kd in kinds:
            if sc[kd][0] < best[kd][0]:
                best[kd] = [sc[kd][0], i, sc]
    ctl = {}
    for kd, (v, i, sc) in best.items():
        ctl[kd] = {"look": i, "search": v,
                   "search_by_quantile": {q: sc[q][0] for q in kinds},
                   "holdout_hits": {q: sc[q][1].tolist() for q in kinds}}
    rec = {"seed": s, "method": method, "alpha": alpha, "column": cell["savage_cols"][0], "missing_rows": m,
           "missing_rows_recomputed": int(k), "looks": K, "holdout_rows": [int(i) for i in ho],
           "clean": {kd: {"search": v, "holdout_hits": h.tolist()} for kd, (v, h) in clean.items()},
           "savage": {kd: {"search": v, "holdout_hits": h.tolist()} for kd, (v, h) in sav.items()},
           "control": ctl, "seconds": round(time.time() - t0, 2)}
    return name, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stored_run_dir")
    ap.add_argument("out_json")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    if os.path.exists(args.out_json):
        sys.exit(f"refusing to overwrite {args.out_json}")
    cdir = os.path.join(args.stored_run_dir, "cells")
    jobs = []
    for f in sorted(os.listdir(cdir)):
        if f.endswith(".json"):
            with open(os.path.join(cdir, f)) as fh:
                jobs.append((f[:-5], json.load(fh)))
    t0 = time.time()
    with Pool(args.workers) as pool:
        res = dict(pool.imap_unordered(one_cell, jobs))
    out = {"stored_run_dir": os.path.abspath(args.stored_run_dir), "cells": len(res),
           "wall_seconds": round(time.time() - t0, 1), "records": {k: res[k] for k in sorted(res)}}
    with open(args.out_json, "x") as fh:
        json.dump(out, fh)
    print(f"recomputed the column-matched control on {len(res)} cells, {out['wall_seconds']} s")


if __name__ == "__main__":
    main()
