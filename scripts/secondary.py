"""Secondary measures that PROTOCOL.md lists but src/analyze.py does not compute.

Per (method, alpha) group: the share of seeds whose label-free flag AUC is below 0.6, for Savage and for the
MCAR control, with exact Clopper-Pearson 95% intervals; and the 90-seed floor check.
Usage: secondary.py <run_dir> <out_json>. Refuses to overwrite <out_json>.
"""
import glob
import json
import os
import sys

from scipy.stats import beta

THRESHOLD = 0.6
FLOOR = 90
SEEDS = 100


def clopper_pearson(k, n):
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return lo, hi


def main():
    run_dir, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    groups = {}
    for p in sorted(glob.glob(os.path.join(run_dir, "cells", "*.json"))):
        c = json.load(open(p))
        groups.setdefault(f"{c['method']}|{c['alpha']}", []).append(c)
    res = {"run_dir": os.path.basename(run_dir.rstrip("/")), "flag_threshold": THRESHOLD, "seed_floor": FLOOR,
           "groups": {}}
    for key, cs in sorted(groups.items()):
        g = {"n_seeds": len(cs), "meets_floor": len(cs) >= FLOOR, "seeds_expected": SEEDS}
        for arm in ("savage", "placebo"):
            vals = [c[f"flag_auc_{arm}"] for c in cs if c.get(f"flag_auc_{arm}") is not None]
            k = sum(v < THRESHOLD for v in vals)
            lo, hi = clopper_pearson(k, len(vals))
            g[f"flag_below_{arm}"] = {"k": k, "n": len(vals), "share": k / len(vals), "lo": lo, "hi": hi}
        res["groups"][key] = g
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    for key, g in res["groups"].items():
        s, p = g["flag_below_savage"], g["flag_below_placebo"]
        print(f"{key} n {g['n_seeds']} floor {g['meets_floor']} | savage AUC<0.6 {s['k']}/{s['n']} "
              f"[{s['lo']:.3f}, {s['hi']:.3f}] | control AUC<0.6 {p['k']}/{p['n']} [{p['lo']:.3f}, {p['hi']:.3f}]")


if __name__ == "__main__":
    main()
