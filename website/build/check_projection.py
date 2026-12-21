"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, {len(claims)} in claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif "text" in c or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = load("results/eval-run1c-summary.json")
    cm_summary = load("results/colmatch-run1-summary.json")
    cm_fields = {"cm_control_drop_hold": "control_drop_hold", "cm_residual": "residual", "cm_residual_crossed": "residual_crossed"}
    for key, g in data["groups"].items():
        src = summary["groups"][key]
        if g["n_seeds"] != src["n_seeds"] or g["exploratory"] != (key != summary["primary"]):
            problems.append(f"group {key}: seeds or exploratory flag differ")
        if "outcome" in g:
            problems.append(f"group {key}: carries an outcome letter")
        for field, stats in g.items():
            if not isinstance(stats, dict):
                continue
            ref = cm_summary["groups"][key]["numpy"][cm_fields[field]] if field in cm_fields else src[field]
            if any(stats[k] != ref[k] for k in stats):
                problems.append(f"group {key} {field} differs")
    seen = set()
    for c in data["cells"]:
        name = f"s{c['seed']}_{c['method']}_a{c['alpha']}.json"
        seen.add(name)
        src = load(f"{data['run']}/cells/{name}")
        for field, value in c.items():
            if field != "colmatch" and src[field] != value:
                problems.append(f"{name} {field} differs")
        cm = load(f"{data['colmatch_run']}/cells/{name}")
        hits = cm["control_selected_by"]["numpy"]["holdout_hits"]["numpy"]
        want = {"column": cm["column"], "holdout_hits": sum(hits)}
        if cm["looks"] != src["evaluations"]:
            problems.append(f"{name} colmatch looks differ from the record's evaluations")
        if c.get("colmatch") != want:
            problems.append(f"{name} colmatch differs from {data['colmatch_run']}")
    expected = set(os.listdir(os.path.join(PKG, data["run"], "cells")))
    if seen != expected:
        problems.append(f"cells projected {len(seen)}, cells on disk {len(expected)}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['cells'])} cells, {len(data['claims'])} claims, {len(data['groups'])} groups)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
