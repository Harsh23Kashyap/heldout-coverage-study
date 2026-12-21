"""Compare existing runs and their historical receipts, without claiming a new rerun."""
from pathlib import Path
import argparse
import copy
import hashlib
import gzip
from functools import lru_cache
import json
import re

PACKAGE = Path(__file__).resolve().parents[1]
EXCLUDE = {"seconds", "run_dir", "stored_run_dir", "colmatch_run_dir"}


@lru_cache(maxsize=1)
def release_manifest():
    return {name: digest for digest, name in
            (line.split("  ", 1) for line in (PACKAGE / "MANIFEST.sha256").read_text().splitlines())}


def load(rel):
    body = (PACKAGE / rel).read_bytes()
    assert hashlib.sha256(body).hexdigest() == release_manifest().get(rel), f"Release input differs from manifest: {rel}"
    return json.loads(gzip.decompress(body) if rel.endswith(".gz") else body)


def differences(left, right, path, problems):
    if isinstance(left, dict) and isinstance(right, dict):
        count = 0
        for key in sorted((set(left) | set(right)) - EXCLUDE):
            if key not in left or key not in right:
                problems.append(f"{path}/{key}: field missing")
            else:
                count += differences(left[key], right[key], f"{path}/{key}", problems)
        return count
    if isinstance(left, list) and isinstance(right, list):
        if len(left) != len(right):
            problems.append(f"{path}: length differs")
            return 1
        return sum(differences(a, b, f"{path}/{i}", problems) for i, (a, b) in enumerate(zip(left, right)))
    if type(left) is not type(right) or left != right:
        problems.append(f"{path}: value or type differs")
    return 1


def check(bundle):
    problems = []
    left, right = bundle["left"], bundle["right"]
    if set(left) != set(right) or len(left) != bundle["expected_cells"]:
        problems.append("cell membership differs from the registered count")
    leaves = sum(differences(left[name], right[name], name, problems) for name in sorted(set(left) & set(right)))
    if set(bundle["receipts"]) != set(right):
        problems.append("receipt membership differs from rerun cells")
    for name, receipt in bundle["receipts"].items():
        cmd = receipt.get("cmd") or []
        if not cmd or cmd[0] != bundle["historical_python"] or receipt.get("returncode") != 0 or receipt.get("timed_out") is not False:
            problems.append(f"{name}: historical receipt command or outcome differs")
    for name, (a, b) in bundle["summaries"].items():
        leaves += differences(a, b, name, problems)
    return {"passed": not problems, "cells": len(right), "leaves_compared": leaves,
            "historical_receipts_checked": len(bundle["receipts"]), "problems": problems}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="New output JSON path; existing files are refused")
    target = parser.parse_args().out
    if target.exists():
        parser.error("refusing to overwrite existing output")
    record = load("results/rerun.json")
    match = re.search(r"UV_PROJECT_ENVIRONMENT=([^\s]+/private/rerun-env/\.venv)\s", record["commands"][0])
    assert match, "Original rerun record does not document the environment path"
    old_env = match.group(1)
    old_root = old_env.removesuffix("/private/rerun-env/.venv")
    amended = load("results/rerun-amendments.json")
    assert "private/rerun-env-amend/.venv" in amended["environment"]
    specs = [
        ("cohort", "eval-run1c", "eval-run2", 400, old_env + "/bin/python",
         [("eval-run1c-summary.json", "eval-run2-summary.json"), ("eval-run1c-secondary.json", "eval-run2-secondary.json"), ("eval-run1c-flag-auc.json", "eval-run2-flag-auc.json")]),
        ("column-matched", "colmatch-run1", "colmatch-rerun", 400, old_root + "/private/rerun-env-amend/.venv/bin/python",
         [("colmatch-run1-summary.json", "colmatch-rerun-summary.json")]),
        ("order-statistic", "os-run1", "os-rerun", 100, old_root + "/private/rerun-env-amend/.venv/bin/python",
         [("os-run1-summary.json", "os-rerun-summary.json")]),
    ]
    results, guard_cases = {}, []
    for label, first, second, n, python, summaries in specs:
        left = {p.stem: load(p.relative_to(PACKAGE).as_posix()) for p in sorted((PACKAGE / "results" / first / "cells").glob("*.json"))}
        right = {p.stem: load(p.relative_to(PACKAGE).as_posix()) for p in sorted((PACKAGE / "results" / second / "cells").glob("*.json"))}
        receipts = {p.name.removesuffix(".json.gz"): load(p.relative_to(PACKAGE).as_posix()) for p in sorted((PACKAGE / "results" / second / "receipts").glob("*.json.gz"))}
        bundle = {"left": left, "right": right, "receipts": receipts, "expected_cells": n, "historical_python": python,
                  "summaries": {b: (load("results/" + a), load("results/" + b)) for a, b in summaries}}
        results[label] = check(bundle)
        assert results[label]["passed"], results[label]
        name = sorted(right)[0]
        for mutation in ("changed-value", "missing-cell", "missing-receipt", "wrong-python", "failed-command", "timeout"):
            bad = copy.deepcopy(bundle)
            if mutation == "changed-value":
                bad["right"][name]["seed"] = -1
            elif mutation == "missing-cell":
                del bad["right"][name]
            elif mutation == "missing-receipt":
                del bad["receipts"][name]
            elif mutation == "wrong-python":
                bad["receipts"][name]["cmd"][0] = "/different/python"
            elif mutation == "failed-command":
                bad["receipts"][name]["returncode"] = 1
            else:
                bad["receipts"][name]["timed_out"] = True
            rejected = not check(bad)["passed"]
            guard_cases.append({"run": label, "mutation": mutation, "rejected": rejected})
            assert rejected, (label, mutation)
    progress_path = "results/eval-run2/progress.jsonl"
    progress_bytes = (PACKAGE / progress_path).read_bytes()
    manifest = dict((name, digest) for digest, name in (line.split("  ", 1) for line in (PACKAGE / "MANIFEST.sha256").read_text().splitlines()))
    assert hashlib.sha256(progress_bytes).hexdigest() == manifest[progress_path]
    progress = [json.loads(line) for line in progress_bytes.splitlines() if line.strip()]
    assert len(progress) == 400 and all(row["returncode"] == 0 for row in progress)
    output = {"scope": "Comparison of archived runs in this release; recorded environment path comes from the path-redacted archival run record, not the current package location. Receipts are transformed distribution copies described in RECEIPT_PROVENANCE.json. No new clean-environment execution is claimed.",
              "excluded_metadata": sorted(EXCLUDE), "runs": results, "guard_cases": guard_cases,
              "release_inputs_match_manifest": True, "cohort_progress_successes": len(progress),
              "passed": all(row["passed"] for row in results.values()) and all(row["rejected"] for row in guard_cases)}
    with target.open("x") as stream:
        json.dump(output, stream, indent=2)
        stream.write("\n")
    print({name: (item["cells"], item["leaves_compared"]) for name, item in results.items()}, len(guard_cases), "corruptions rejected")


if __name__ == "__main__":
    main()
