"""Check a record downloaded from the site: provenance, the record and its column-matched control against results/,
and the derived drops.

Usage, from the package folder: python3 website/tools/check_export.py <exported.json>
Exit 0 only when every check passes.
"""
import argparse
import hashlib
import math
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RECORD_FIELDS = set("seed method alpha n_train n_search n_holdout budget evaluations clean_search clean_holdout savage_search savage_holdout placebo_search placebo_holdout savage_cols savage_lb savage_ub missing_rows placebo_col flag_auc_savage flag_auc_placebo colmatch".split())


REQUIRED_CLAIMS = {"C1", "C2", "C6", "C10", "C33", "C36", "C37", "C39"}
DERIVED_FIELDS = {"drop_search_points", "drop_holdout_points", "drop_random_holdout_points",
                  "drop_colmatch_holdout_points", "residual_colmatch_points"}


def reject_constant(value):
    raise ValueError(f"non-finite JSON number: {value}")


def main(path):
    try:
        with open(path) as f:
            exp = json.load(f, parse_constant=reject_constant)
    except (OSError, ValueError) as exc:
        print(f"FAIL cannot read record: {exc}")
        return 1
    if not isinstance(exp, dict):
        print("FAIL record must be a JSON object")
        return 1
    rec = exp.get("record")
    ids = exp.get("claim_ids")
    der = exp.get("derived")
    if not isinstance(rec, dict) or set(rec) != RECORD_FIELDS:
        print("FAIL record must be an object with every expected field")
        return 1
    if (type(rec.get("seed")) is not int or not 100 <= rec["seed"] <= 199
            or not isinstance(rec.get("method"), str) or rec["method"] not in ("split_cp", "cp_mda_nested")
            or type(rec.get("alpha")) not in (int, float) or rec["alpha"] not in (0.05, 0.2)):
        print("FAIL record seed, method or alpha is not a shipped setting")
        return 1
    if not isinstance(ids, list) or any(not isinstance(cid, str) for cid in ids):
        print("FAIL claim_ids must be a list of strings")
        return 1
    if (not isinstance(der, dict) or set(der) != DERIVED_FIELDS
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in der.values())):
        print("FAIL derived must contain exactly five finite numeric differences")
        return 1
    data = json.load(open(os.path.join(PKG, "website", "dist", "data.json")))
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if type(exp.get("schema")) is not int or exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs from the site data")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the site data")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("the site data does not hash to its own data_sha256")
    missing = [c for c in exp.get("claim_ids", []) if c not in claims]
    if set(ids) != REQUIRED_CLAIMS or len(ids) != len(REQUIRED_CLAIMS) or missing:
        problems.append("claim_ids must contain the eight record evidence claims exactly once")
    rec = exp.get("record", {})
    if set(rec) != RECORD_FIELDS:
        problems.append(f"record fields missing {sorted(RECORD_FIELDS - set(rec))}, unexpected {sorted(set(rec) - RECORD_FIELDS)}")
    src_rel = exp.get("source", "")
    want = f"{data['run']}/cells/s{rec.get('seed')}_{rec.get('method')}_a{rec.get('alpha')}.json"
    if src_rel != want:
        problems.append(f"source {src_rel!r} is not {want!r}")
    else:
        src = json.load(open(os.path.join(PKG, src_rel)))
        diff = [k for k, v in rec.items() if k != "colmatch" and (src.get(k) != v or isinstance(v, bool) and isinstance(src.get(k), (int, float)))]
        if diff:
            problems.append(f"record fields differ from {src_rel}: {diff}")
        der = exp.get("derived", {})
        expect = {"drop_search_points": (src["clean_search"] - src["savage_search"]) * 100,
                  "drop_holdout_points": (src["clean_holdout"] - src["savage_holdout"]) * 100,
                  "drop_random_holdout_points": (src["clean_holdout"] - src["placebo_holdout"]) * 100}
        cm_want = f"{data['colmatch_run']}/cells/s{rec.get('seed')}_{rec.get('method')}_a{rec.get('alpha')}.json"
        if exp.get("source_colmatch") != cm_want:
            problems.append(f"source_colmatch {exp.get('source_colmatch')!r} is not {cm_want!r}")
        else:
            cm = json.load(open(os.path.join(PKG, cm_want)))
            hits = cm["control_selected_by"]["numpy"]["holdout_hits"]["numpy"]
            cm_hold = sum(hits) / len(hits)
            if rec.get("colmatch") != {"column": cm["column"], "holdout_hits": sum(hits)}:
                problems.append(f"record colmatch differs from {cm_want}")
            expect["drop_colmatch_holdout_points"] = (src["clean_holdout"] - cm_hold) * 100
            expect["residual_colmatch_points"] = (cm_hold - src["savage_holdout"]) * 100
        for k, v in expect.items():
            if k not in der or abs(der[k] - v) > 1e-3:
                problems.append(f"derived {k} is {der.get(k)}, expected {v:.4f}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="Downloaded JSON record")
    sys.exit(main(parser.parse_args().record))
