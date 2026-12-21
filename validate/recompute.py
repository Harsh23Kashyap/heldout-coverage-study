"""Independent recomputation of every per-cell field of a run, from the data and PROTOCOL.md only.

Written separately from src/ and scripts/ (nothing there is imported). For each cell it rebuilds the
split, the Split CP or CP-MDA-Nested pipeline, the Savage corruption from the recorded pattern, the
noise redraw, the label-free flag and (for the cells chosen below) the same-look MCAR control.

Usage: recompute.py <run_dir> <out_json> [--workers N] [--primary-control-seeds P] [--other-control-seeds Q]
  The control is recomputed for the first P seeds of the primary group (Split CP, alpha 0.05) and the first Q
  seeds of each other group; 100 and 100 recompute it everywhere.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.datasets import load_diabetes  # noqa: E402
from sklearn.experimental import enable_iterative_imputer  # noqa: E402,F401
from sklearn.impute import IterativeImputer  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression, QuantileRegressor  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.model_selection import cross_val_predict  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

warnings.filterwarnings("ignore")

N_ROWS, N_TRAIN, N_SEARCH = 442, 221, 110
BUDGET = int(0.3 * N_TRAIN)
N_FIT = N_TRAIN // 2

_d = load_diabetes(scaled=False, as_frame=True)
X_ALL = _d.data.reset_index(drop=True)
Y_ALL = pd.Series(_d.target.values)
COLS = list(X_ALL.columns)


def split(seed):
    p = np.random.RandomState(seed).permutation(N_ROWS)
    return p[:N_TRAIN], p[N_TRAIN:N_TRAIN + N_SEARCH], p[N_TRAIN + N_SEARCH:]


def level(alpha, n):
    return min(1.0, (1 - alpha) * (1 + 1 / n))


def order_stat(scores, alpha):
    """Finite-sample conformal quantile: the ceil((1-alpha)(n+1))-th smallest score."""
    n = len(scores)
    k = math.ceil((1 - alpha) * (n + 1))
    return np.inf if k > n else np.sort(scores)[k - 1]


def split_cp(Xtr, ytr, tests, alpha):
    """Returns (coverage per test set with np.quantile linear, coverage with the order statistic)."""
    q = np.random.RandomState(0).permutation(len(Xtr))
    f, c = q[:N_FIT], q[N_FIT:]
    imp = IterativeImputer(random_state=0).fit(Xtr.iloc[f].values)
    lr = LinearRegression().fit(imp.transform(Xtr.iloc[f].values), ytr.iloc[f].values)
    r = np.abs(ytr.iloc[c].values - lr.predict(imp.transform(Xtr.iloc[c].values)))
    q_lin, q_os = np.quantile(r, level(alpha, len(r))), order_stat(r, alpha)
    lin, os_ = [], []
    for Xt, yt in tests:
        e = np.abs(yt.values - lr.predict(imp.transform(Xt.values)))
        lin.append(float(np.mean(e <= q_lin)))
        os_.append(float(np.mean(e <= q_os)))
    return lin, os_


def cp_mda_nested(Xtr, ytr, tests, alpha):
    """CQR on imputed features plus the full mask, nested masking calibration with exact=False."""
    q = np.random.RandomState(0).permutation(len(Xtr))
    f, c = q[:N_FIT], q[N_FIT:]
    Xf, Xc = Xtr.iloc[f].values, Xtr.iloc[c].values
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
    out = []
    for Xt, yt in tests:
        T = Xt.values.astype(float)
        nt = len(T)
        L, U = np.empty((nt, n)), np.empty((nt, n))
        for p in patterns:
            sel = np.all(Mc == p, axis=1)
            Tm = T.copy()
            Tm[:, p] = np.nan
            Fm = np.concatenate([imp.transform(Tm), np.tile(p.astype(float), (nt, 1))], axis=1)
            L[:, sel] = sc[sel][None, :] - lo.predict(Fm)[:, None]
            U[:, sel] = sc[sel][None, :] + hi.predict(Fm)[:, None]
        lv = level(alpha, n)
        lower, upper = -np.quantile(L, lv, axis=1), np.quantile(U, lv, axis=1)
        out.append(float(np.mean((yt.values >= lower) & (yt.values <= upper))))
    return out


def savage_inject(Xtr, ytr, cols, lb, ub, draw):
    """Savage's MissingValueError on the recorded pattern: target column cols[0], rows drawn with np.random.seed(draw)."""
    m = np.ones(len(Xtr), dtype=bool)
    for col, lo_, hi_ in zip(cols, lb, ub):
        v = ytr.values if col == "Y" else Xtr[col].values
        m &= (v >= lo_) & (v <= hi_)
    idx = np.where(m)[0]
    if len(idx) == 0:
        return Xtr.copy(), 0
    n_miss = min(len(idx), BUDGET)
    k = int(len(idx) * (n_miss / len(idx)))
    np.random.seed(draw)
    pick = np.random.choice(idx, size=k, replace=False)
    D = Xtr.copy()
    D.iloc[pick, COLS.index(cols[0])] = np.nan
    return D, k


def flag_auc(D, col):
    """Pooled 5-fold cross-validated AUC of logistic regression predicting the missing indicator of col."""
    ind = np.isnan(D[col].values).astype(int)
    if min(ind.sum(), len(ind) - ind.sum()) < 5:
        return None
    Z = StandardScaler().fit_transform(D.drop(columns=[col]).values)
    p = cross_val_predict(LogisticRegression(), Z, ind, cv=5, method="predict_proba")[:, 1]
    return float(roc_auc_score(ind, p))


def one_cell(job):
    name, cell, do_control = job
    t0 = time.time()
    s, method, alpha = cell["seed"], cell["method"], cell["alpha"]
    tr, se, ho = split(s)
    Xtr, ytr = X_ALL.iloc[tr].reset_index(drop=True), Y_ALL.iloc[tr].reset_index(drop=True)
    tests = [(X_ALL.iloc[se], Y_ALL.iloc[se]), (X_ALL.iloc[ho], Y_ALL.iloc[ho])]
    rec = {"seed": s, "method": method, "alpha": alpha,
           "split_disjoint": len(set(tr) | set(se) | set(ho)) == N_ROWS,
           "n_train": len(tr), "n_search": len(se), "n_holdout": len(ho)}

    def cover(D, which=(0, 1)):
        if method == "split_cp":
            lin, os_ = split_cp(D, ytr, [tests[i] for i in which], alpha)
            return lin, os_
        return cp_mda_nested(D, ytr, [tests[i] for i in which], alpha), None

    lin, os_ = cover(Xtr)
    rec["clean_search"], rec["clean_holdout"] = lin
    D, k = savage_inject(Xtr, ytr, cell["savage_cols"], cell["savage_lb"], cell["savage_ub"], 42)
    rec["missing_rows"] = k
    lin_s, os_s = cover(D)
    rec["savage_search"], rec["savage_holdout"] = lin_s
    if os_ is not None:
        rec["orderstat"] = {"clean_search": os_[0], "clean_holdout": os_[1],
                            "savage_search": os_s[0], "savage_holdout": os_s[1]}
    rec["savage_holdout_redraw"] = [
        cover(savage_inject(Xtr, ytr, cell["savage_cols"], cell["savage_lb"], cell["savage_ub"], d)[0], (1,))[0][0]
        for d in range(1, 11)]
    rec["flag_auc_savage"] = flag_auc(D, cell["savage_cols"][0])
    if do_control:
        rs = np.random.RandomState(10000 + s)
        m = cell["missing_rows"]
        best = None
        for _ in range(cell["evaluations"]):
            j = rs.randint(len(COLS))
            rows = rs.choice(N_TRAIN, m, replace=False)
            Dp = Xtr.copy()
            Dp.iloc[rows, j] = np.nan
            v = cover(Dp, (0,))[0][0]
            if best is None or v < best[0]:
                best = (v, j, Dp)
        rec["placebo_search"] = best[0]
        rec["placebo_holdout"] = cover(best[2], (1,))[0][0]
        rec["placebo_col"] = COLS[best[1]]
        rec["flag_auc_placebo"] = flag_auc(best[2], COLS[best[1]])
    rec["seconds"] = round(time.time() - t0, 2)
    return name, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("out_json")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--primary-control-seeds", type=int, default=100)
    ap.add_argument("--other-control-seeds", type=int, default=100)
    args = ap.parse_args()
    if os.path.exists(args.out_json):
        sys.exit(f"refusing to overwrite {args.out_json}")
    cdir = os.path.join(args.run_dir, "cells")
    names = sorted(f[:-5] for f in os.listdir(cdir) if f.endswith(".json"))
    jobs = []
    cells = {}
    for n in names:
        with open(os.path.join(cdir, n + ".json")) as fh:
            cells[n] = json.load(fh)
    seen = {}
    for n in sorted(names, key=lambda k: cells[k]["seed"]):
        cell = cells[n]
        key = (cell["method"], cell["alpha"])
        seen[key] = seen.get(key, 0) + 1
        cap = args.primary_control_seeds if key == ("split_cp", 0.05) else args.other_control_seeds
        jobs.append((n, cell, seen[key] <= cap))
    jobs.sort(key=lambda j: not j[2])
    t0 = time.time()
    with Pool(args.workers) as pool:
        res = dict(pool.imap_unordered(one_cell, jobs))
    out = {"run_dir": os.path.abspath(args.run_dir), "cells": len(res),
           "control_recomputed": sorted(n for n, _, c in jobs if c),
           "wall_seconds": round(time.time() - t0, 1), "records": {k: res[k] for k in sorted(res)}}
    with open(args.out_json, "x") as fh:
        json.dump(out, fh)
    print(f"recomputed {len(res)} cells, control on {len(out['control_recomputed'])}, {out['wall_seconds']} s")


if __name__ == "__main__":
    main()
