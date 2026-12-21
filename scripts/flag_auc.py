"""Mean label-free flag AUC for Savage and the MCAR control per (method, alpha) group, with 95% bootstrap intervals.

src/analyze.py leaves these out because a cell with fewer than 5 missing rows has no 5-fold AUC (flag is null).
Here the mean is over the seeds that have both AUCs; the paired difference is Savage minus control.
Bootstrap: 10,000 resamples of seeds, RandomState(20261209), percentiles 2.5 and 97.5, as in PROTOCOL.md.
Usage: flag_auc.py <run_dir> <out_json>. Refuses to overwrite <out_json>.
"""
import glob
import json
import os
import sys

import numpy as np

BOOT, BOOT_SEED = 10_000, 20261209


def ci(x, rng):
    x = np.asarray(x, float)
    means = x[rng.randint(0, len(x), size=(BOOT, len(x)))].mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(means, 2.5)), "hi": float(np.percentile(means, 97.5)),
            "n": int(len(x))}


def main():
    run_dir, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    rng = np.random.RandomState(BOOT_SEED)
    groups = {}
    for p in sorted(glob.glob(os.path.join(run_dir, "cells", "*.json"))):
        c = json.load(open(p))
        groups.setdefault(f"{c['method']}|{c['alpha']}", []).append(c)
    res = {"run_dir": os.path.basename(run_dir.rstrip("/")), "bootstrap": BOOT, "bootstrap_seed": BOOT_SEED, "groups": {}}
    for key, cs in sorted(groups.items()):
        cs = sorted(cs, key=lambda c: c["seed"])
        both = [c for c in cs if c.get("flag_auc_savage") is not None and c.get("flag_auc_placebo") is not None]
        sav = [c["flag_auc_savage"] for c in both]
        pla = [c["flag_auc_placebo"] for c in both]
        res["groups"][key] = {
            "seeds_with_both": len(both), "seeds_without_flag": [c["seed"] for c in cs if c not in both],
            "flag_auc_savage": ci(sav, rng), "flag_auc_placebo": ci(pla, rng),
            "savage_minus_placebo": ci(np.subtract(sav, pla), rng)}
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    for key, g in res["groups"].items():
        s, p, d = g["flag_auc_savage"], g["flag_auc_placebo"], g["savage_minus_placebo"]
        print(f"{key} n {g['seeds_with_both']} | savage {s['mean']:.3f} [{s['lo']:.3f}, {s['hi']:.3f}] | control "
              f"{p['mean']:.3f} [{p['lo']:.3f}, {p['hi']:.3f}] | diff {d['mean']:.3f} [{d['lo']:.3f}, {d['hi']:.3f}]")


if __name__ == "__main__":
    main()
