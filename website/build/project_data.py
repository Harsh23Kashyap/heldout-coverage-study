"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/eval-run1c"
SUMMARY = "results/eval-run1c-summary.json"
# AMENDMENT-3: the column-matched random control, computed on the stored cells of RUN
CM_RUN = "results/colmatch-run1"
CM_SUMMARY = "results/colmatch-run1-summary.json"
CM_FIELDS = {"cm_control_drop_hold": "control_drop_hold", "cm_residual": "residual", "cm_residual_crossed": "residual_crossed"}
GROUPS = ["split_cp|0.05", "split_cp|0.2", "cp_mda_nested|0.05", "cp_mda_nested|0.2"]
GROUP_FIELDS = ["clean_search", "clean_holdout", "savage_search", "savage_holdout", "placebo_search", "placebo_holdout",
                "drop_in", "drop_hold", "optimism", "placebo_drop_in", "placebo_drop_hold", "excess_hold"]
CELL_FIELDS = ["seed", "method", "alpha", "n_train", "n_search", "n_holdout", "budget", "evaluations",
               "clean_search", "clean_holdout", "savage_search", "savage_holdout", "placebo_search", "placebo_holdout",
               "savage_cols", "savage_lb", "savage_ub", "missing_rows", "placebo_col", "flag_auc_savage", "flag_auc_placebo"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


# Only these metadata copies and registered historical receipts may differ by path redaction.
METADATA_COPIES = {
    "results/validation-recompute-run1c.json", "results/eval-run1c-summary.json",
    "results/extension-run.json", "PROTOCOL.md", "results/colmatch-run1-summary.json",
    "results/os-run1-summary.json", "results/validation-recompute-colmatch.json",
    "results/validation-recompute-os.json",
}
RECEIPT_RUNS = {"eval-run1", "eval-run1b", "eval-run1c", "colmatch-run1", "os-run1"}


def validated_input_matches(rel, digest):
    actual = sha256(os.path.join(PKG, rel))
    if actual == digest:
        return True
    parts = rel.split("/")
    receipt = (len(parts) == 4 and parts[0] == "results" and parts[1] in RECEIPT_RUNS
               and parts[2] == "receipts" and parts[3].endswith(".json.gz"))
    if rel not in METADATA_COPIES and not receipt:
        return False
    pair = load("DISTRIBUTION_INPUTS.json")["inputs"].get(rel)
    return (isinstance(pair, dict) and pair.get("original_sha256") == digest
            and pair.get("public_sha256") == actual)


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert validated_input_matches(rel, digest), f"{rel} changed after {name}"
    validated = load("results/extension-validation.json")["inputs"]
    cm_validated = load("results/amendment-3-4-validation.json")["inputs"]
    assert CM_SUMMARY in cm_validated, "column-matched summary is not a validated input"
    cm_summary = load(CM_SUMMARY)
    claims = load("claims.json")["claims"]
    summary = load(SUMMARY)
    assert SUMMARY in validated, "summary is not a validated input"
    groups = {}
    for key in GROUPS:
        g = summary["groups"][key]
        cm = cm_summary["groups"][key]["numpy"]
        groups[key] = {"n_seeds": g["n_seeds"], "exploratory": key != summary.get("primary", "split_cp|0.05"),
                       **{f: {k: g[f][k] for k in ("mean", "lo", "hi")} for f in GROUP_FIELDS},
                       **{f: {k: cm[src][k] for k in ("mean", "lo", "hi")} for f, src in CM_FIELDS.items()}}
    cells = []
    for name in sorted(os.listdir(os.path.join(PKG, RUN, "cells"))):
        rel = f"{RUN}/cells/{name}"
        assert rel in validated, f"{rel} is not a validated input"
        c = load(rel)
        cm_rel = f"{CM_RUN}/cells/{name}"
        assert cm_rel in cm_validated, f"{cm_rel} is not a validated input"
        cm = load(cm_rel)
        n = c["n_holdout"]
        assert cm["source_cell"] == name and len(cm["holdout_rows"]) == n
        assert abs(sum(cm["savage"]["numpy"]["holdout_hits"]) / n - c["savage_holdout"]) < 1e-12, name
        cell = {f: c[f] for f in CELL_FIELDS}
        assert cm["looks"] == c["evaluations"], name
        # held-out rows the column-matched control covers (an integer count keeps data.json small)
        cell["colmatch"] = {"column": cm["column"], "holdout_hits": sum(cm["control_selected_by"]["numpy"]["holdout_hits"]["numpy"])}
        cells.append(cell)
    assert len(cells) == 400, len(cells)
    data = {"schema": 1, "package_version": "1.0.0", "run": RUN, "colmatch_run": CM_RUN,
            "claims": [{k: c[k] for k in ("id", "display_values")} for c in claims],
            "groups": groups, "cells": cells}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["cells"]), "cells")


if __name__ == "__main__":
    main()
