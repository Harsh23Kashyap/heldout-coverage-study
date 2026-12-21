"""One Split CP cell with the order-statistic quantile end to end (AMENDMENT-4.md).

Usage: worker_os.py <seed> <alpha> <out_json>
The sealed run_seed runs with a Split CP pipeline whose calibration quantile is the
ceil((1 - alpha)(n + 1))-th smallest score, so Savage's search, the held-out rescoring, the noise redraw and the
uniform-column control all use it. Then the column-matched control of AMENDMENT-3.md runs with the same pipeline.
"""
import json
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

import colmatch  # noqa: E402
import cpstress  # noqa: E402


def split_cp_os(alpha):
    def pipeline(X_train, y_train, X_test):
        X, y = np.asarray(X_train, float), np.asarray(y_train, float)
        fi, ci = cpstress._fit_cal(len(y))
        imp = IterativeImputer(random_state=0).fit(X[fi])
        model = LinearRegression().fit(imp.transform(X[fi]), y[fi])
        q = colmatch.order_stat(np.abs(y[ci] - model.predict(imp.transform(X[ci]))), alpha)
        pred = model.predict(imp.transform(np.asarray(X_test, float)))
        return np.column_stack([pred - q, pred + q])
    return pipeline


cpstress.PIPELINES["split_cp_os"] = split_cp_os


def column_matched(rec):
    seed, alpha = rec["seed"], rec["alpha"]
    X, y = cpstress.load_data()
    tr, se, ho = cpstress.split(len(y), seed)
    Xtr, ytr = X.iloc[tr].reset_index(drop=True), y.iloc[tr].reset_index(drop=True)
    Xse, yse = X.iloc[se].reset_index(drop=True), y.iloc[se].reset_index(drop=True)
    Xho, yho = X.iloc[ho].reset_index(drop=True), y.iloc[ho].reset_index(drop=True)
    pipe = split_cp_os(alpha)
    col = X.columns.tolist().index(rec["savage_cols"][0])
    rng = np.random.RandomState(colmatch.STREAM_OFFSET + seed)
    best_v, best_i, best_d = np.inf, None, None
    for i in range(rec["evaluations"]):
        rows = rng.choice(len(ytr), size=rec["missing_rows"], replace=False)
        D = Xtr.copy()
        D.iloc[rows, col] = np.nan
        v = cpstress.coverage(Xse, yse, pipe(D, ytr, Xse))
        if v < best_v:
            best_v, best_i, best_d = v, i, D
    return {"colmatch_column": rec["savage_cols"][0], "colmatch_look": best_i, "colmatch_search": best_v,
            "colmatch_holdout": cpstress.coverage(Xho, yho, pipe(best_d, ytr, Xho))}


def main():
    seed, alpha, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    t0 = time.time()
    rec = cpstress.run_seed(seed, "split_cp_os", alpha)
    rec.update(column_matched(rec))
    rec["seconds"] = round(time.time() - t0, 2)
    with open(out, "x") as f:
        json.dump(rec, f)


if __name__ == "__main__":
    main()
