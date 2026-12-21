"""Column-matched random control on one stored cell (AMENDMENT-3.md).

Usage: colmatch.py <stored_cell_json> <out_json>

For the stored cell it keeps Savage's selected column (savage_cols[0]), Savage's missing count (missing_rows)
and Savage's number of looks (evaluations), and draws that many corruptions that blank the same column in
uniformly chosen training rows (RandomState(30000 + seed)). It keeps the draw with the lowest search-row
coverage under the sealed numpy quantile (strict <, first minimum kept, as in the sealed control) and scores
it on the held-out rows. Split CP is also scored with the order statistic: the numpy-selected draw rescored,
and a separate minimum taken under the order statistic over the same draws. Per-row held-out hits are kept
so the analysis can resample rows as well as seeds.
"""
import json
import math
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from sklearn.experimental import enable_iterative_imputer  # noqa: E402,F401
from sklearn.impute import IterativeImputer  # noqa: E402
from sklearn.linear_model import LinearRegression  # noqa: E402

import cpstress  # noqa: E402
from cpstress import savage  # noqa: E402
from err_injection import Injector, MissingValueError  # noqa: E402

STREAM_OFFSET = 30_000


def order_stat(scores, alpha):
    n = len(scores)
    k = math.ceil((1 - alpha) * (n + 1))
    return np.inf if k > n else float(np.sort(scores)[k - 1])


class SplitCPDual:
    """One Split CP fit, as cpstress.split_cp, giving intervals under both quantile definitions."""

    def __init__(self, X_train, y_train, alpha):
        X, y = np.asarray(X_train, float), np.asarray(y_train, float)
        fi, ci = cpstress._fit_cal(len(y))
        self.imp = IterativeImputer(random_state=0).fit(X[fi])
        self.model = LinearRegression().fit(self.imp.transform(X[fi]), y[fi])
        res = np.abs(y[ci] - self.model.predict(self.imp.transform(X[ci])))
        self.q = {"numpy": cpstress.qcorr(res, alpha), "orderstat": order_stat(res, alpha)}

    def hits(self, X_test, y_test, kind):
        pred = self.model.predict(self.imp.transform(np.asarray(X_test, float)))
        q = self.q[kind]
        return interval_hits(np.column_stack([pred - q, pred + q]), y_test)


def interval_hits(pred, y_test):
    y = np.asarray(y_test, float)
    return ((y >= pred[:, 0]) & (y <= pred[:, 1])).astype(int)


def savage_dirty(cell, Xtr, ytr, draw=42):
    """Rebuild Savage's selected corruption the way savage.objective builds it, then inject with the draw."""
    cols, lb, ub = cell["savage_cols"], cell["savage_lb"], cell["savage_ub"]
    pattern = savage.create_pattern(cols, lb, ub)
    plen = int(np.sum(pattern(Xtr, ytr)))
    num = min(plen, cell["budget"])
    err = MissingValueError(Xtr.columns.tolist().index(cols[0]), pattern, num / plen)
    dirty, _, _, _ = Injector(error_seq=[err]).inject(Xtr.copy(), ytr.copy(), Xtr, ytr, seed=draw)
    return dirty


def run(cell):
    seed, method, alpha = cell["seed"], cell["method"], cell["alpha"]
    X, y = cpstress.load_data()
    tr, se, ho = cpstress.split(len(y), seed)
    Xtr, ytr = X.iloc[tr].reset_index(drop=True), y.iloc[tr].reset_index(drop=True)
    Xse, yse = X.iloc[se].reset_index(drop=True), y.iloc[se].reset_index(drop=True)
    Xho, yho = X.iloc[ho].reset_index(drop=True), y.iloc[ho].reset_index(drop=True)
    col_name = cell["savage_cols"][0]
    col = X.columns.tolist().index(col_name)
    m, K = int(cell["missing_rows"]), int(cell["evaluations"])
    dual = method == "split_cp"
    pipe = cpstress.PIPELINES[method](alpha)

    def score(D):
        """(search coverage, held-out hits) per quantile kind."""
        if dual:
            f = SplitCPDual(D, ytr, alpha)
            return {k: (float(np.mean(f.hits(Xse, yse, k))), f.hits(Xho, yho, k)) for k in ("numpy", "orderstat")}
        return {"numpy": (cpstress.coverage(Xse, yse, pipe(D, ytr, Xse)), interval_hits(pipe(D, ytr, Xho), yho))}

    clean = score(Xtr)
    dirty = savage_dirty(cell, Xtr, ytr)
    sav = score(dirty)
    n_missing = int(dirty.isna().any(axis=1).sum())
    rec = {"seed": seed, "method": method, "alpha": alpha, "column": col_name, "missing_rows": m, "looks": K,
           "stream": STREAM_OFFSET + seed, "holdout_rows": [int(i) for i in ho],
           "checks": {
               "clean_search_equal": clean["numpy"][0] == cell["clean_search"],
               "clean_holdout_equal": float(np.mean(clean["numpy"][1])) == cell["clean_holdout"],
               "savage_search_equal": sav["numpy"][0] == cell["savage_search"],
               "savage_holdout_equal": float(np.mean(sav["numpy"][1])) == cell["savage_holdout"],
               "missing_rows_equal": n_missing == m,
           }}
    rng = np.random.RandomState(STREAM_OFFSET + seed)
    best = {k: (np.inf, None, None) for k in clean}
    for i in range(K):
        rows = rng.choice(len(ytr), size=m, replace=False)
        D = Xtr.copy()
        D.iloc[rows, col] = np.nan
        sc = score(D) if dual else {"numpy": (cpstress.coverage(Xse, yse, pipe(D, ytr, Xse)), None)}
        for k, (v, _) in sc.items():
            if v < best[k][0]:
                best[k] = (v, i, D)
    sel = {}
    for k, (v, i, D) in best.items():
        sel[k] = {"look": i, "search": v}
        if dual:
            f = SplitCPDual(D, ytr, alpha)
            sel[k]["holdout_hits"] = {q: f.hits(Xho, yho, q).tolist() for q in ("numpy", "orderstat")}
            sel[k]["search_by_quantile"] = {q: float(np.mean(f.hits(Xse, yse, q))) for q in ("numpy", "orderstat")}
        else:
            sel[k]["holdout_hits"] = {"numpy": interval_hits(pipe(D, ytr, Xho), yho).tolist()}
    rec["clean"] = {k: {"search": v, "holdout_hits": h.tolist()} for k, (v, h) in clean.items()}
    rec["savage"] = {k: {"search": v, "holdout_hits": h.tolist()} for k, (v, h) in sav.items()}
    rec["control_selected_by"] = sel
    return rec


def main():
    src, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    with open(src) as f:
        cell = json.load(f)
    t0 = time.time()
    rec = run(cell)
    rec["source_cell"] = os.path.basename(src)
    rec["seconds"] = round(time.time() - t0, 2)
    with open(out, "x") as f:
        json.dump(rec, f)


if __name__ == "__main__":
    main()
