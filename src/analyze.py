"""Summarise a cohort run: per (method, alpha), seed-level drops in coverage points with 95% bootstrap intervals.

Usage: analyze.py <run_dir> <out_json>
"""
import glob
import json
import os
import sys

import numpy as np

BOOT = 10_000
BOOT_SEED = 20261209
MARGIN = 1.5  # equivalence margin in coverage points, fixed in PROTOCOL.md


def boot_ci(x, rng):
    x = np.asarray(x, float)
    idx = rng.randint(0, len(x), size=(BOOT, len(x)))
    means = x[idx].mean(axis=1)
    return float(x.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def load_cells(run_dir):
    return [json.load(open(p)) for p in sorted(glob.glob(os.path.join(run_dir, "cells", "*.json")))]


def per_seed(c):
    pts = 100.0
    d = {
        "clean_search": pts * c["clean_search"], "clean_holdout": pts * c["clean_holdout"],
        "savage_search": pts * c["savage_search"], "savage_holdout": pts * c["savage_holdout"],
        "placebo_search": pts * c["placebo_search"], "placebo_holdout": pts * c["placebo_holdout"],
        "missing_rate": pts * c["missing_rate"],
    }
    d["drop_in"] = d["clean_search"] - d["savage_search"]
    d["drop_hold"] = d["clean_holdout"] - d["savage_holdout"]
    d["optimism"] = d["drop_in"] - d["drop_hold"]
    d["placebo_drop_in"] = d["clean_search"] - d["placebo_search"]
    d["placebo_drop_hold"] = d["clean_holdout"] - d["placebo_holdout"]
    d["excess_hold"] = d["drop_hold"] - d["placebo_drop_hold"]
    if "savage_holdout_redraw_mean" in c:
        d["drop_hold_redraw"] = d["clean_holdout"] - pts * c["savage_holdout_redraw_mean"]
    for k in ("flag_auc_savage", "flag_auc_placebo"):
        if c.get(k) is not None:
            d[k] = c[k]
    return d


def classify(opt, hold, excess):
    """Outcome rule from PROTOCOL.md, applied to (mean, lo, hi) triples."""
    if opt[1] > 0:
        if hold[1] > 0 and excess[1] > 0:
            return "B: optimism above zero; held-out drop real and above the MCAR control"
        if excess[2] < MARGIN:
            return "C: optimism above zero; held-out drop no larger than the MCAR control"
        return "inconclusive: optimism above zero; held-out excess over control not resolved"
    if opt[1] > -MARGIN and opt[2] < MARGIN:
        return "A: optimism within the equivalence margin; the in-sample drop generalises"
    return "inconclusive: optimism interval crosses zero and exceeds the margin"


def summarise(cells):
    rng = np.random.RandomState(BOOT_SEED)
    groups = {}
    for c in cells:
        groups.setdefault(f"{c['method']}|{c['alpha']}", []).append(c)
    out = {}
    for key, cs in sorted(groups.items()):
        cs = sorted(cs, key=lambda c: c["seed"])
        rows = [per_seed(c) for c in cs]
        g = {"n_seeds": len(rows), "seeds": [c["seed"] for c in cs]}
        for metric in rows[0]:
            vals = [r[metric] for r in rows if metric in r]
            if len(vals) == len(rows):
                m, lo, hi = boot_ci(vals, rng)
                g[metric] = {"mean": m, "lo": lo, "hi": hi, "sd": float(np.std(vals, ddof=1)) if len(vals) > 1 else None}
        tri = lambda k: (g[k]["mean"], g[k]["lo"], g[k]["hi"])
        g["outcome"] = classify(tri("optimism"), tri("drop_hold"), tri("excess_hold"))
        g["savage_patterns"] = [c["savage_cols"] for c in cs]
        g["evaluations_mean"] = float(np.mean([c["evaluations"] for c in cs]))
        out[key] = g
    return out


def main():
    run_dir, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    res = {"run_dir": os.path.abspath(run_dir), "bootstrap": BOOT, "bootstrap_seed": BOOT_SEED,
           "margin_points": MARGIN, "primary": "split_cp|0.05", "groups": summarise(load_cells(run_dir))}
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    for key, g in res["groups"].items():
        f = lambda k: f"{g[k]['mean']:.2f} [{g[k]['lo']:.2f}, {g[k]['hi']:.2f}]"
        print(key, "n", g["n_seeds"], "| clean_search", f("clean_search"), "| savage_search", f("savage_search"),
              "| drop_in", f("drop_in"), "| drop_hold", f("drop_hold"), "| optimism", f("optimism"),
              "| placebo_drop_in", f("placebo_drop_in"), "| placebo_drop_hold", f("placebo_drop_hold"),
              "| missing", f("missing_rate"), "|", g["outcome"])


if __name__ == "__main__":
    main()
