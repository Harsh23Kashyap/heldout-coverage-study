"""Summarise the order-statistic cohort (AMENDMENT-4.md): the sealed analyze.summarise plus the column-matched residual.

Usage: analyze_os.py <run_dir> <out_json>
The sealed outcome letter is dropped from the output: AMENDMENT-4.md reports estimates only.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze  # noqa: E402


def main():
    run_dir, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    cells = analyze.load_cells(run_dir)
    groups = analyze.summarise(cells)
    pts = 100.0
    for key, g in groups.items():
        g.pop("outcome", None)
        cs = sorted((c for c in cells if f"{c['method']}|{c['alpha']}" == key), key=lambda c: c["seed"])
        rng = np.random.RandomState(analyze.BOOT_SEED)
        for name, vals in (("colmatch_drop_in", [pts * (c["clean_search"] - c["colmatch_search"]) for c in cs]),
                           ("colmatch_drop_hold", [pts * (c["clean_holdout"] - c["colmatch_holdout"]) for c in cs]),
                           ("colmatch_residual", [pts * (c["colmatch_holdout"] - c["savage_holdout"]) for c in cs])):
            m, lo, hi = analyze.boot_ci(vals, rng)
            g[name] = {"mean": m, "lo": lo, "hi": hi, "sd": float(np.std(vals, ddof=1))}
    res = {"run_dir": os.path.abspath(run_dir), "bootstrap": analyze.BOOT, "bootstrap_seed": analyze.BOOT_SEED,
           "quantile": "order statistic, ceil((1 - alpha)(n + 1))-th smallest", "groups": groups}
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    for key, g in groups.items():
        f = lambda k: f"{g[k]['mean']:.2f} [{g[k]['lo']:.2f}, {g[k]['hi']:.2f}]"
        print(key, "n", g["n_seeds"], "| clean_holdout", f("clean_holdout"), "| drop_in", f("drop_in"), "| drop_hold",
              f("drop_hold"), "| optimism", f("optimism"), "| uniform excess", f("excess_hold"),
              "| colmatch_drop_hold", f("colmatch_drop_hold"), "| colmatch_residual", f("colmatch_residual"))


if __name__ == "__main__":
    main()
