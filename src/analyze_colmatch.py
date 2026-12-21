"""Summarise the column-matched control (AMENDMENT-3.md) against the stored cells.

Usage: analyze_colmatch.py <stored_run_dir> <colmatch_run_dir> <out_json>

Per (method, alpha) group, in coverage points: Savage held-out drop, column-matched control in-sample and
held-out drops, the residual (Savage held-out drop minus column-matched control held-out drop), and the
uniform-column control from the stored cells. Each gets the sealed seed bootstrap (10,000 resamples,
RandomState(20261209), percentile 2.5 and 97.5, the same resamples for every metric) and a crossed bootstrap
that resamples seeds and the 442 dataset rows independently (RandomState(20261214)), with the residual
taken as a ratio of weighted sums over held-out rows. Split CP is also reported under the order statistic.
The flag-to-drop association (Spearman, seed bootstrap) is computed for every group from the stored cells.
"""
import glob
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr

BOOT = 10_000
SEED_BOOT = 20261209
CROSS_BOOT = 20261214
N_ROWS = 442
PRIMARY = "split_cp|0.05"


def seed_ci(x):
    x = np.asarray(x, float)
    idx = np.random.RandomState(SEED_BOOT).randint(0, len(x), size=(BOOT, len(x)))
    means = x[idx].mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(means, 2.5)), "hi": float(np.percentile(means, 97.5)),
            "sd": float(np.std(x, ddof=1))}


def crossed_ci(D, M):
    """D, M: seeds x 442 arrays; M marks each seed's held-out rows, D holds the per-row difference there."""
    rng = np.random.RandomState(CROSS_BOOT)
    S = D.shape[0]
    W = rng.multinomial(S, np.full(S, 1 / S), size=BOOT).astype(float)
    V = rng.multinomial(N_ROWS, np.full(N_ROWS, 1 / N_ROWS), size=BOOT).astype(float)
    num = np.einsum("bs,sr,br->b", W, D, V)
    den = np.einsum("bs,sr,br->b", W, M, V)
    est = num / den
    return {"mean": float(D.sum() / M.sum()), "lo": float(np.percentile(est, 2.5)), "hi": float(np.percentile(est, 97.5))}


def reading(seed_int, cross_int):
    """Sealed in AMENDMENT-3.md: both intervals above 0, both below 0, otherwise not separable."""
    if seed_int["lo"] > 0 and cross_int["lo"] > 0:
        return "above 0: held-out, column-matched support for the Section 5.3.2 takeaway"
    if seed_int["hi"] < 0 and cross_int["hi"] < 0:
        return "below 0: the column-matched random control lowers held-out coverage more than Savage"
    return "not separable from 0: the column-matched random control reaches Savage's held-out drop at this scale"


def group_summary(pairs, kind, control_key):
    """pairs: list of (stored cell, colmatch cell) sorted by seed. kind: quantile used for the coverages."""
    pts = 100.0
    rows = {"savage_drop_hold": [], "control_drop_in": [], "control_drop_hold": [], "residual": []}
    D = np.zeros((len(pairs), N_ROWS))
    M = np.zeros((len(pairs), N_ROWS))
    for i, (c, r) in enumerate(pairs):
        clean_h = np.array(r["clean"][kind]["holdout_hits"])
        sav_h = np.array(r["savage"][kind]["holdout_hits"])
        sel = r["control_selected_by"][control_key]
        ctl_h = np.array(sel["holdout_hits"][kind])
        ctl_search = sel["search_by_quantile"][kind] if "search_by_quantile" in sel else sel["search"]
        rows["savage_drop_hold"].append(pts * (clean_h.mean() - sav_h.mean()))
        rows["control_drop_in"].append(pts * (r["clean"][kind]["search"] - ctl_search))
        rows["control_drop_hold"].append(pts * (clean_h.mean() - ctl_h.mean()))
        rows["residual"].append(pts * (ctl_h.mean() - sav_h.mean()))
        ho = np.array(r["holdout_rows"])
        D[i, ho] = pts * (ctl_h - sav_h)
        M[i, ho] = 1.0
    out = {k: seed_ci(v) for k, v in rows.items()}
    out["residual_crossed"] = crossed_ci(D, M)
    out["residual_reading"] = reading(out["residual"], out["residual_crossed"])
    out["per_seed_residual"] = rows["residual"]
    return out


def flag_association(cells):
    pts = 100.0
    keep = [c for c in cells if c.get("flag_auc_savage") is not None]
    flag = np.array([c["flag_auc_savage"] for c in keep])
    hold = np.array([pts * (c["clean_holdout"] - c["savage_holdout"]) for c in keep])
    insam = np.array([pts * (c["clean_search"] - c["savage_search"]) for c in keep])
    idx = np.random.RandomState(SEED_BOOT).randint(0, len(keep), size=(BOOT, len(keep)))

    def rho(a, b):
        r = float(spearmanr(a, b).correlation)
        boots = np.array([spearmanr(a[j], b[j]).correlation for j in idx])
        boots = boots[np.isfinite(boots)]
        if len(boots) == 0:
            return {"rho": r, "lo": None, "hi": None, "finite_resamples": 0}
        return {"rho": r, "lo": float(np.percentile(boots, 2.5)), "hi": float(np.percentile(boots, 97.5)),
                "finite_resamples": int(len(boots))}

    low = flag < 0.6
    return {"n_seeds": int(len(keep)), "seeds_without_flag": [c["seed"] for c in cells if c.get("flag_auc_savage") is None],
            "chance_baseline": "rho 0 (no association)",
            "flag_vs_holdout_drop": rho(flag, hold), "flag_vs_insample_drop": rho(flag, insam),
            "descriptive_holdout_drop_flag_below_0.6": {"n": int(low.sum()), "mean": float(hold[low].mean()) if low.any() else None},
            "descriptive_holdout_drop_flag_at_least_0.6": {"n": int((~low).sum()), "mean": float(hold[~low].mean())}}


def main():
    stored_dir, cm_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    stored = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(os.path.join(stored_dir, "cells", "*.json"))}
    cm = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(os.path.join(cm_dir, "cells", "*.json"))}
    checks = {}
    for r in cm.values():
        for k, v in r["checks"].items():
            checks.setdefault(k, [0, 0])
            checks[k][0] += bool(v)
            checks[k][1] += 1
    groups = {}
    for name in sorted(cm):
        c = stored[name]
        groups.setdefault(f"{c['method']}|{c['alpha']}", []).append((c, cm[name]))
    res = {"stored_run_dir": os.path.abspath(stored_dir), "colmatch_run_dir": os.path.abspath(cm_dir),
           "cells": len(cm), "cells_stored": len(stored), "bootstrap": BOOT, "seed_bootstrap_seed": SEED_BOOT,
           "crossed_bootstrap_seed": CROSS_BOOT, "primary": PRIMARY, "reproduction_checks": checks, "groups": {}}
    for key, pairs in sorted(groups.items()):
        pairs.sort(key=lambda p: p[0]["seed"])
        pts = 100.0
        g = {"n_seeds": len(pairs), "seeds": [p[0]["seed"] for p in pairs],
             "exploratory": key != PRIMARY,
             "uniform_control_drop_hold": seed_ci([pts * (c["clean_holdout"] - c["placebo_holdout"]) for c, _ in pairs]),
             "uniform_minus_colmatched_control_drop_hold": seed_ci(
                 [pts * (np.mean(r["control_selected_by"]["numpy"]["holdout_hits"]["numpy"]) - c["placebo_holdout"])
                  for c, r in pairs]),
             "numpy": group_summary(pairs, "numpy", "numpy")}
        if pairs[0][0]["method"] == "split_cp":
            g["orderstat_rescore"] = group_summary(pairs, "orderstat", "numpy")
            g["orderstat_selected_descriptive"] = group_summary(pairs, "orderstat", "orderstat")
        g["flag_association"] = flag_association([c for c, _ in pairs])
        res["groups"][key] = g
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    print("reproduction checks:", {k: f"{a}/{b}" for k, (a, b) in checks.items()})
    for key, g in res["groups"].items():
        for kind in ("numpy", "orderstat_rescore"):
            if kind in g:
                r, x = g[kind]["residual"], g[kind]["residual_crossed"]
                print(f"{key} {kind}: residual {r['mean']:.2f} seed [{r['lo']:.2f}, {r['hi']:.2f}] crossed "
                      f"[{x['lo']:.2f}, {x['hi']:.2f}] | savage hold {g[kind]['savage_drop_hold']['mean']:.2f} "
                      f"| colmatch hold {g[kind]['control_drop_hold']['mean']:.2f} | {g[kind]['residual_reading']}")
        fa = g["flag_association"]["flag_vs_holdout_drop"]
        print(f"{key} flag vs held-out drop rho {fa['rho']:.3f} [{fa['lo']}, {fa['hi']}] over {g['flag_association']['n_seeds']} seeds")


if __name__ == "__main__":
    main()
