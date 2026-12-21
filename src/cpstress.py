"""Savage stress test of conformal regression on Diabetes, scored on the search test rows and on held-out rows.

Choices the paper leaves open, fixed here before any run:
- data: scikit-learn load_diabetes(scaled=False), 442 rows, 10 features, continuous target
- per seed: 50% train (corrupted by Savage), 25% search test (Savage minimises coverage here), 25% held-out test
- inside each pipeline the train rows split 50/50 into fit and calibration rows with a fixed permutation,
  so calibration rows carry the same corruption as fit rows; test rows stay clean, as in the paper
- Split CP: IterativeImputer, LinearRegression, absolute residual score
- CP-MDA-Nested: IterativeImputer plus mask indicators, linear quantile regression (CQR score),
  nested masking calibration as in Zaffran et al. 2023 (reference code, MIT, commit e1ff0c83)
- Savage: the released run_beam_search (2 rounds, beam 3, 20 TPE trials), budget int(0.3 * n_train)
"""
import contextlib
import io
import os
import sys

import numpy as np
import pandas as pd
from sklearn.datasets import load_diabetes
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import LinearRegression, LogisticRegression, QuantileRegressor
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "third_party", "savage"))
import savage  # noqa: E402

BUDGET_PCT = 0.3
REDRAW_SEEDS = list(range(1, 11))  # fresh draws of which pattern rows go missing; Savage's own draw uses 42


def load_data():
    d = load_diabetes(as_frame=True, scaled=False)
    return d.data.astype(float).reset_index(drop=True), d.target.astype(float).reset_index(drop=True)


def split(n, seed):
    perm = np.random.RandomState(seed).permutation(n)
    a, b = n // 2, n // 2 + n // 4
    return perm[:a], perm[a:b], perm[b:]


def qcorr(scores, alpha):
    n = len(scores)
    level = (1 - alpha) * (1 + 1 / n)
    return np.inf if level > 1 else np.quantile(scores, level)


def _fit_cal(n):
    perm = np.random.RandomState(0).permutation(n)
    return perm[: n // 2], perm[n // 2:]


def split_cp(alpha):
    def pipeline(X_train, y_train, X_test):
        X, y = np.asarray(X_train, float), np.asarray(y_train, float)
        fi, ci = _fit_cal(len(y))
        imp = IterativeImputer(random_state=0).fit(X[fi])
        model = LinearRegression().fit(imp.transform(X[fi]), y[fi])
        q = qcorr(np.abs(y[ci] - model.predict(imp.transform(X[ci]))), alpha)
        pred = model.predict(imp.transform(np.asarray(X_test, float)))
        return np.column_stack([pred - q, pred + q])
    return pipeline


def cp_mda_nested(alpha):
    def pipeline(X_train, y_train, X_test):
        X, y = np.asarray(X_train, float), np.asarray(y_train, float)
        Xt = np.asarray(X_test, float)
        fi, ci = _fit_cal(len(y))
        imp = IterativeImputer(random_state=0).fit(X[fi])

        def feats(A):
            return np.concatenate([imp.transform(A), np.isnan(A).astype(float)], axis=1)

        F = feats(X[fi])
        lo = QuantileRegressor(quantile=alpha / 2, solver="highs", alpha=0).fit(F, y[fi])
        hi = QuantileRegressor(quantile=1 - alpha / 2, solver="highs", alpha=0).fit(F, y[fi])
        Xc, yc = X[ci], y[ci]
        Mc, Mt = np.isnan(Xc), np.isnan(Xt)
        n_cal = len(yc)
        level = (1 - alpha) * (1 + 1 / n_cal)
        out = np.empty((len(Xt), 2))
        for pt in np.unique(Mt, axis=0):
            rows = np.all(Mt == pt, axis=1)
            Xc_m = Xc.copy()
            Xc_m[:, pt] = np.nan
            Fc = feats(Xc_m)
            scores = np.maximum(lo.predict(Fc) - yc, yc - hi.predict(Fc))
            Mc_m = np.isnan(Xc_m)
            low_all = np.empty((rows.sum(), n_cal))
            up_all = np.empty((rows.sum(), n_cal))
            for pc in np.unique(Mc_m, axis=0):
                k = np.all(Mc_m == pc, axis=1)
                Xt_m = Xt[rows].copy()
                Xt_m[:, pc] = np.nan
                Ft = feats(Xt_m)
                low_all[:, k] = scores[k][None, :] - lo.predict(Ft)[:, None]
                up_all[:, k] = scores[k][None, :] + hi.predict(Ft)[:, None]
            if level > 1:
                out[rows] = [-np.inf, np.inf]
            else:
                out[rows, 0] = -np.quantile(low_all, level, axis=1)
                out[rows, 1] = np.quantile(up_all, level, axis=1)
        return out
    return pipeline


PIPELINES = {"split_cp": split_cp, "cp_mda_nested": cp_mda_nested}


def coverage(X_test, y_test, y_pred):
    y = np.asarray(y_test, float)
    return float(np.mean((y >= y_pred[:, 0]) & (y <= y_pred[:, 1])))


def missingness_flag_auc(X_dirty, seed):
    """Label-free check: cross-validated AUC of predicting the missing indicator from the other observed columns."""
    X = np.asarray(X_dirty, float)
    cols = np.where(np.isnan(X).any(axis=0))[0]
    if len(cols) == 0:
        return None
    c = cols[0]
    m = np.isnan(X[:, c]).astype(int)
    if m.sum() < 5 or m.sum() > len(m) - 5:
        return None
    other = np.delete(X, c, axis=1)
    other = (other - other.mean(0)) / (other.std(0) + 1e-12)
    p = cross_val_predict(LogisticRegression(max_iter=1000), other, m, cv=5, method="predict_proba")[:, 1]
    return float(roc_auc_score(m, p))


class TrialLog:
    """Wraps savage.objective so every completed trial's injector and value are kept."""

    def __init__(self):
        self.rows = []
        self._orig = savage.objective

    def __enter__(self):
        def wrapped(trial, **kw):
            v = self._orig(trial, **kw)
            self.rows.append({"value": v, "cols": list(kw["dependent_cols"]),
                              "injector": trial.user_attrs["error_injector"],
                              "num_errs": int(trial.user_attrs["num_errs"]),
                              "lb": [float(x) for x in trial.user_attrs["lb_list"]],
                              "ub": [float(x) for x in trial.user_attrs["ub_list"]]})
            return v
        savage.objective = wrapped
        return self

    def __exit__(self, *exc):
        savage.objective = self._orig


def run_seed(seed, method, alpha):
    X, y = load_data()
    tr, se, ho = split(len(y), seed)
    Xtr, ytr = X.iloc[tr].reset_index(drop=True), y.iloc[tr].reset_index(drop=True)
    Xse, yse = X.iloc[se].reset_index(drop=True), y.iloc[se].reset_index(drop=True)
    Xho, yho = X.iloc[ho].reset_index(drop=True), y.iloc[ho].reset_index(drop=True)
    pipe = PIPELINES[method](alpha)
    budget = int(BUDGET_PCT * len(ytr))
    rec = {"seed": seed, "method": method, "alpha": alpha, "n_train": len(ytr), "n_search": len(yse),
           "n_holdout": len(yho), "budget": budget}
    rec["clean_search"] = coverage(Xse, yse, pipe(Xtr, ytr, Xse))
    rec["clean_holdout"] = coverage(Xho, yho, pipe(Xtr, ytr, Xho))

    with TrialLog() as log, contextlib.redirect_stdout(io.StringIO()):
        top = savage.run_beam_search(Xtr, Xse, ytr, yse, pipe, coverage, budget, top_k=1, verbose=False)
    best_cols, best_val = list(top[0][0]), top[0][1]
    best = next(r for r in log.rows if r["value"] == best_val and r["cols"] == best_cols)
    dirty, _, _, _ = best["injector"].inject(Xtr.copy(), ytr.copy(), Xtr, ytr, seed=42)
    n_missing = int(dirty.isna().any(axis=1).sum())
    rec.update({
        "evaluations": len(log.rows), "savage_cols": best_cols, "savage_lb": best["lb"], "savage_ub": best["ub"],
        "savage_search": best_val, "savage_search_recheck": coverage(Xse, yse, pipe(dirty, ytr, Xse)),
        "savage_holdout": coverage(Xho, yho, pipe(dirty, ytr, Xho)),
        "missing_rows": n_missing, "missing_rate": n_missing / len(ytr),
        "flag_auc_savage": missingness_flag_auc(dirty, seed),
    })
    redraw = []
    for s in REDRAW_SEEDS:
        d, _, _, _ = best["injector"].inject(Xtr.copy(), ytr.copy(), Xtr, ytr, seed=s)
        redraw.append(coverage(Xho, yho, pipe(d, ytr, Xho)))
    rec["savage_holdout_redraw"] = redraw
    rec["savage_holdout_redraw_mean"] = float(np.mean(redraw))

    rng = np.random.RandomState(10_000 + seed)
    best_p, best_p_dirty, best_p_col = np.inf, None, None
    for _ in range(len(log.rows)):
        col = int(rng.randint(X.shape[1]))
        rows = rng.choice(len(ytr), size=n_missing, replace=False)
        d = Xtr.copy()
        d.iloc[rows, col] = np.nan
        v = coverage(Xse, yse, pipe(d, ytr, Xse))
        if v < best_p:
            best_p, best_p_dirty, best_p_col = v, d, col
    rec.update({
        "placebo_search": best_p, "placebo_holdout": coverage(Xho, yho, pipe(best_p_dirty, ytr, Xho)),
        "placebo_col": X.columns[best_p_col], "flag_auc_placebo": missingness_flag_auc(best_p_dirty, seed),
    })
    return rec
