"""Compare the finished cells of stopped runs with the same cells of the primary run.

Usage: compare_runs.py <primary_run_dir> <out_json> <other_run_dir> [<other_run_dir> ...]
Every field except `seconds` must be equal. Refuses to overwrite <out_json>.
"""
import glob
import json
import os
import sys

IGNORED = {"seconds"}


def cells(run_dir):
    return {os.path.basename(p): json.load(open(p)) for p in sorted(glob.glob(os.path.join(run_dir, "cells", "*.json")))}


def main():
    primary, out, others = sys.argv[1], sys.argv[2], sys.argv[3:]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    ref = cells(primary)
    report = {"primary": os.path.basename(primary.rstrip("/")), "ignored_fields": sorted(IGNORED), "runs": {}}
    for other in others:
        got = cells(other)
        compared, missing, diffs = 0, [], []
        for name, cell in got.items():
            if name not in ref:
                missing.append(name)
                continue
            compared += 1
            keys = (set(cell) | set(ref[name])) - IGNORED
            for k in sorted(keys):
                if cell.get(k) != ref[name].get(k):
                    diffs.append({"cell": name, "field": k, "stopped_run": cell.get(k), "primary": ref[name].get(k)})
        report["runs"][os.path.basename(other.rstrip("/"))] = {
            "cells_in_stopped_run": len(got), "compared": compared, "absent_from_primary": missing,
            "differences": diffs, "matched": not diffs and not missing}
    with open(out, "x") as f:
        json.dump(report, f, indent=1)
    for run, r in report["runs"].items():
        print(run, "compared", r["compared"], "of", r["cells_in_stopped_run"], "differences", len(r["differences"]),
              "absent", len(r["absent_from_primary"]), "matched", r["matched"])


if __name__ == "__main__":
    main()
