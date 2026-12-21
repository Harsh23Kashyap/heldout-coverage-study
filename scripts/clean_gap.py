"""Post-hoc negative control: clean search-row coverage minus clean held-out coverage, per seed,
and the same gap under Savage's selected corruption (held-out minus search rows).

Not sealed. Reads the stored cells only. Same seed bootstrap as the sealed analysis
(10,000 resamples, RandomState(20261209), percentile 95% interval).
"""
import glob
import json
import os
import sys

import numpy as np


def main(run_dir, out_path):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    groups = {}
    for path in sorted(glob.glob(os.path.join(run_dir, "cells", "*.json"))):
        with open(path) as f:
            cell = json.load(f)
        key = f"{cell['method']}|{cell['alpha']}"
        groups.setdefault(key, []).append((
            cell["seed"],
            100 * (cell["clean_search"] - cell["clean_holdout"]),
            100 * (cell["savage_holdout"] - cell["savage_search"]),
        ))
    out = {"run_dir": os.path.relpath(run_dir, os.path.dirname(os.path.dirname(os.path.abspath(out_path)))),
           "label": "post-hoc, not sealed; descriptive negative control",
           "bootstrap": 10000, "bootstrap_seed": 20261209, "groups": {}}
    for key, rows in sorted(groups.items()):
        rows.sort()
        rng = np.random.RandomState(20261209)
        idx = rng.randint(0, len(rows), size=(10000, len(rows)))
        entry = {"n_seeds": len(rows)}
        for col, name in ((1, "clean_search_minus_clean_holdout"), (2, "savage_holdout_minus_savage_search")):
            gap = np.array([r[col] for r in rows])
            means = gap[idx].mean(axis=1)
            entry[name] = {
                "mean": float(gap.mean()),
                "lo": float(np.percentile(means, 2.5)),
                "hi": float(np.percentile(means, 97.5)),
                "sd": float(gap.std(ddof=1)),
            }
        out["groups"][key] = entry
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
