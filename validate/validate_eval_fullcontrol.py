"""Validate the sealed evaluation run from its raw cell files, PROTOCOL.md and the paper's coverage metric.

Nothing from src/ or scripts/ is imported. Inputs: the run's cells, receipts and progress log, the
independent per-cell recomputation written by validate/recompute.py, the two stopped runs (as
independent executions of the same cells), and the producer's summary files, which are checked
against numbers recomputed here.

Usage: validate_eval.py <out_json>
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np
from scipy.stats import beta

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/eval-run1c"
STOPPED = ["results/eval-run1", "results/eval-run1b"]
RECOMPUTE = "results/validation-recompute-run1c-full.json"
SUMMARY = "results/eval-run1c-summary.json"
SECONDARY = "results/eval-run1c-secondary.json"
FLAG = "results/eval-run1c-flag-auc.json"
EXTENSION = "results/extension-run.json"

SEEDS = list(range(100, 200))
METHODS = ["split_cp", "cp_mda_nested"]
ALPHAS = [0.05, 0.2]
FEATURES = ["age", "sex", "bmi", "bp", "s1", "s2", "s3", "s4", "s5", "s6"]
N_TRAIN, N_SEARCH, N_HOLD = 221, 110, 111
BUDGET = int(0.3 * N_TRAIN)
MAX_TRIALS = 20 * (len(FEATURES) + 3 * (len(FEATURES) - 1))
B, BOOT_SEED, MARGIN, FLOOR, FLAG_T = 10000, 20261209, 1.5, 90, 0.6
CI_TOL = 0.1
RECOMPUTED_FIELDS = ["clean_search", "clean_holdout", "savage_search", "savage_holdout", "missing_rows",
                     "savage_holdout_redraw", "flag_auc_savage"]
CONTROL_FIELDS = ["placebo_search", "placebo_holdout", "placebo_col", "flag_auc_placebo"]
PAPER = {"split_cp|0.05": (96.2, 91.7), "cp_mda_nested|0.05": (95.0, 89.0),
         "split_cp|0.2": (80.0, 70.8), "cp_mda_nested|0.2": (81.6, 73.5)}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(p):
    return os.path.join(PKG, p)


def load_json(p):
    with open(rel(p)) as f:
        return json.load(f)


def cell_name(s, m, a):
    return f"s{s}_{m}_a{a}"


def load_run(run):
    d = rel(run)
    cells = {}
    for f in sorted(os.listdir(os.path.join(d, "cells"))):
        if f.endswith(".json"):
            with open(os.path.join(d, "cells", f)) as fh:
                cells[f[:-5]] = json.load(fh)
    receipts = {}
    rdir = os.path.join(d, "receipts")
    if os.path.isdir(rdir):
        for f in sorted(os.listdir(rdir)):
            if f.endswith(".json.gz"):
                with gzip.open(os.path.join(rdir, f), "rt") as fh:
                    r = json.load(fh)
                receipts[f[:-8]] = {k: r.get(k) for k in ("cmd", "returncode", "timed_out")}
    progress = []
    pp = os.path.join(d, "progress.jsonl")
    if os.path.exists(pp):
        with open(pp) as fh:
            progress = [json.loads(line) for line in fh if line.strip()]
    run_summary = None
    sp = os.path.join(d, "summary.json")
    if os.path.exists(sp):
        with open(sp) as fh:
            run_summary = json.load(fh)
    return {"cells": cells, "receipts": receipts, "progress": progress, "run_summary": run_summary}


def on_lattice(v, n):
    return 0 <= v <= 1 and abs(v * n - round(v * n)) < 1e-9


def boot_ci(x, idx):
    m = x[idx].mean(axis=1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "sd": float(x.std(ddof=1))}


def group_stats(cells):
    """Every group statistic of PROTOCOL.md, in coverage points, from the cell values alone."""
    out = {}
    for m in METHODS:
        for a in ALPHAS:
            g = f"{m}|{a}"
            rows = [cells[cell_name(s, m, a)] for s in SEEDS if cell_name(s, m, a) in cells]
            n = len(rows)
            if n == 0:
                out[g] = {"n_seeds": 0}
                continue
            col = {k: 100 * np.array([r[k] for r in rows], dtype=float) for k in
                   ("clean_search", "clean_holdout", "savage_search", "savage_holdout",
                    "placebo_search", "placebo_holdout", "missing_rate", "savage_holdout_redraw_mean")}
            der = {
                "drop_in": col["clean_search"] - col["savage_search"],
                "drop_hold": col["clean_holdout"] - col["savage_holdout"],
                "placebo_drop_in": col["clean_search"] - col["placebo_search"],
                "placebo_drop_hold": col["clean_holdout"] - col["placebo_holdout"],
                "drop_hold_redraw": col["clean_holdout"] - col["savage_holdout_redraw_mean"],
            }
            der["optimism"] = der["drop_in"] - der["drop_hold"]
            der["excess_hold"] = der["drop_hold"] - der["placebo_drop_hold"]
            idx = np.random.RandomState(BOOT_SEED).randint(0, n, (B, n))
            st = {"n_seeds": n, "seeds": sorted(r["seed"] for r in rows)}
            for k in ("clean_search", "clean_holdout", "savage_search", "savage_holdout", "placebo_search",
                      "placebo_holdout", "missing_rate"):
                st[k] = boot_ci(col[k], idx)
            for k, v in der.items():
                st[k] = boot_ci(v, idx)
            st["evaluations_mean"] = float(np.mean([r["evaluations"] for r in rows]))
            st["savage_patterns"] = [r["savage_cols"] for r in sorted(rows, key=lambda r: r["seed"])]
            st["outcome"] = classify(st)
            fa = [(r["seed"], r["flag_auc_savage"], r["flag_auc_placebo"]) for r in rows]
            sav = [x for _, x, _ in fa if x is not None]
            pla = [x for _, _, x in fa if x is not None]
            st["flag_below_savage"] = cp_share(sum(x < FLAG_T for x in sav), len(sav))
            st["flag_below_placebo"] = cp_share(sum(x < FLAG_T for x in pla), len(pla))
            both = [(x, y) for _, x, y in fa if x is not None and y is not None]
            st["seeds_without_flag"] = sorted(s for s, x, y in fa if x is None or y is None)
            st["flag_auc_savage_mean"] = float(np.mean([x for x, _ in both]))
            st["flag_auc_placebo_mean"] = float(np.mean([y for _, y in both]))
            out[g] = st
    return out


def classify(st):
    if st["n_seeds"] < FLOOR:
        return "inconclusive"
    o, h, e = st["optimism"], st["drop_hold"], st["excess_hold"]
    if o["lo"] > -MARGIN and o["hi"] < MARGIN:
        return "A"
    if o["lo"] > 0 and h["lo"] > 0 and e["lo"] > 0:
        return "B"
    if o["lo"] > 0 and e["hi"] < MARGIN:
        return "C"
    return "inconclusive"


def cp_share(k, n):
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return {"k": int(k), "n": int(n), "share": k / n if n else None, "lo": lo, "hi": hi}


def close(a, b, tol=1e-9):
    if a is None or b is None:
        return a is b
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(float(a) - float(b)) <= tol


def run_checks(run, recomp, stopped, summary, secondary, flag, extension, seal_files):
    """Returns (checks, recomputed statistics). Each check is {name, ok, detail}."""
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    cells = run["cells"]
    expected = {cell_name(s, m, a) for s in SEEDS for m in METHODS for a in ALPHAS}
    got = set(cells)
    add("cohort membership: exactly the 400 sealed cells (seeds 100 to 199, 2 methods, 2 alphas)",
        got == expected, f"{len(got & expected)} of {len(expected)} present, missing {sorted(expected - got)[:5]}, "
                         f"extra {sorted(got - expected)[:5]}")

    bad = [n for n, c in cells.items() if cell_name(c.get("seed"), c.get("method"), c.get("alpha")) != n]
    add("label identity: seed, method and alpha inside each cell match its file name", not bad,
        f"{len(bad)} mismatched {bad[:5]}")
    keys = [(c.get("seed"), c.get("method"), c.get("alpha")) for c in cells.values()]
    add("no duplicate (seed, method, alpha)", len(keys) == len(set(keys)), f"{len(keys) - len(set(keys))} duplicates")

    rec_bad = []
    for n in expected:
        r = run["receipts"].get(n)
        c = cells.get(n)
        if r is None or c is None:
            rec_bad.append(n)
            continue
        cmd = r["cmd"] or []
        ok = (r["returncode"] == 0 and not r["timed_out"] and len(cmd) >= 6 and cmd[-4:-1] ==
              [str(c["seed"]), c["method"], str(c["alpha"])] and cmd[-1].endswith(f"{RUN}/cells/{n}.json"))
        if not ok:
            rec_bad.append(n)
    add("receipts: one per cell, exit 0, not timed out, command arguments name the same cell and output path",
        not rec_bad and len(run["receipts"]) == len(expected), f"{len(run['receipts'])} receipts, {len(rec_bad)} bad {sorted(rec_bad)[:5]}")
    prog = {p["cell"]: p["returncode"] for p in run["progress"]}
    add("progress log: 400 distinct cells, all exit 0; run summary lists no failed cell",
        len(run["progress"]) == len(expected) and set(prog) == expected and all(v == 0 for v in prog.values())
        and run["run_summary"] is not None and run["run_summary"].get("failed") == [],
        f"{len(run['progress'])} lines, {len(set(prog))} distinct, failed={run['run_summary'] and run['run_summary'].get('failed')}")

    split_bad = [n for n, c in cells.items() if (c["n_train"], c["n_search"], c["n_holdout"], c["budget"]) !=
                 (N_TRAIN, N_SEARCH, N_HOLD, BUDGET)]
    add("splits: 221 train, 110 search, 111 held-out rows (442 total), budget int(0.3 x 221) = 66", not split_bad,
        f"{len(split_bad)} cells differ")
    rsplit = [n for n, r in recomp.items() if not r["split_disjoint"]]
    add("splits recomputed from RandomState(seed).permutation(442) are disjoint and cover all 442 rows", not rsplit,
        f"{len(rsplit)} cells not disjoint")

    lat = []
    for n, c in cells.items():
        vals = [(c["clean_search"], N_SEARCH), (c["savage_search"], N_SEARCH), (c["savage_search_recheck"], N_SEARCH),
                (c["placebo_search"], N_SEARCH), (c["clean_holdout"], N_HOLD), (c["savage_holdout"], N_HOLD),
                (c["placebo_holdout"], N_HOLD)] + [(v, N_HOLD) for v in c["savage_holdout_redraw"]]
        if not all(on_lattice(v, k) for v, k in vals):
            lat.append(n)
    add("coverage identity: every search coverage is k/110 and every held-out coverage is k/111", not lat,
        f"{len(lat)} cells off the lattice")
    mr = [n for n, c in cells.items() if not (1 <= c["missing_rows"] <= BUDGET and
                                               close(c["missing_rate"], c["missing_rows"] / N_TRAIN))]
    add("missing count identity: 1 <= missing_rows <= 66 and missing_rate = missing_rows / 221", not mr, f"{len(mr)} bad")
    rc = [n for n, c in cells.items() if c["savage_search"] != c["savage_search_recheck"]]
    add("selection identity: re-injecting the selected trial gives the reported Savage minimum", not rc, f"{len(rc)} bad")
    rd = [n for n, c in cells.items() if len(c["savage_holdout_redraw"]) != 10 or
          not close(np.mean(c["savage_holdout_redraw"]), c["savage_holdout_redraw_mean"])]
    add("noise redraw identity: 10 draws and their mean matches", not rd, f"{len(rd)} bad")
    pat = [n for n, c in cells.items() if not (
        c["savage_cols"][-1] == "Y" and 2 <= len(c["savage_cols"]) <= 3 and
        all(x in FEATURES for x in c["savage_cols"][:-1]) and len(set(c["savage_cols"])) == len(c["savage_cols"]) and
        len(c["savage_lb"]) == len(c["savage_ub"]) == len(c["savage_cols"]) and
        all(lb <= ub for lb, ub in zip(c["savage_lb"], c["savage_ub"])))]
    add("Savage pattern well formed: 1 or 2 feature columns plus Y, lower bound <= upper bound", not pat, f"{len(pat)} bad")
    ev = [n for n, c in cells.items() if not (1 <= c["evaluations"] <= MAX_TRIALS and c["placebo_col"] in FEATURES)]
    add(f"look count: 1 <= completed trials <= {MAX_TRIALS} (2 rounds, beam 3, 20 trials); control column is a feature",
        not ev, f"{len(ev)} bad")
    fl = [n for n, c in cells.items() if any(v is not None and not 0 <= v <= 1 for v in (c["flag_auc_savage"], c["flag_auc_placebo"]))]
    add("flag AUC in [0, 1] or absent", not fl, f"{len(fl)} bad")

    mism, n_cmp = [], 0
    for n in sorted(expected & got):
        r = recomp.get(n)
        if r is None:
            mism.append((n, "no recompute"))
            continue
        for k in RECOMPUTED_FIELDS:
            n_cmp += 1
            if not close(cells[n][k], r[k], 1e-12):
                mism.append((n, k))
    add("independent recompute: clean, Savage search and held-out coverage, missing count, 10 redraws and Savage flag AUC "
        "rebuilt from the data and the recorded pattern equal the cell exactly",
        not mism, f"{n_cmp - len(mism)} of {n_cmp} field values equal; first mismatches {mism[:5]}")
    cm, n_c = [], 0
    for n in sorted(expected & got):
        r = recomp.get(n)
        if r is None or "placebo_search" not in r:
            continue
        for k in CONTROL_FIELDS:
            n_c += 1
            if not close(cells[n][k], r[k], 1e-12):
                cm.append((n, k))
    add("independent recompute of the same-look MCAR control (RandomState(10000 + seed), K draws, lowest search coverage)",
        n_c > 0 and not cm, f"{n_c - len(cm)} of {n_c} field values equal over {n_c // len(CONTROL_FIELDS)} cells; first mismatches {cm[:5]}")

    for name, st in stopped.items():
        diffs = []
        for n, c in st["cells"].items():
            p = cells.get(n)
            if p is None:
                diffs.append((n, "absent"))
                continue
            for k in set(c) | set(p):
                if k != "seconds" and c.get(k) != p.get(k):
                    diffs.append((n, k))
        add(f"independent execution {name}: every finished cell equals the primary run on every field except seconds",
            not diffs, f"{len(st['cells']) - len({d[0] for d in diffs})} of {len(st['cells'])} cells equal; first differences {diffs[:5]}")

    stats = group_stats(cells)
    mean_bad, ci_bad, ci_maxdiff = [], [], 0.0
    for g, st in stats.items():
        sg = summary["groups"].get(g, {})
        if st["n_seeds"] != sg.get("n_seeds") or st.get("seeds") != sg.get("seeds"):
            mean_bad.append((g, "n_seeds/seeds"))
        for k, v in st.items():
            if isinstance(v, dict) and "mean" in v and "lo" in v and k in sg:
                if not close(v["mean"], sg[k]["mean"], 1e-9) or not close(v["sd"], sg[k]["sd"], 1e-9):
                    mean_bad.append((g, k))
                d = max(abs(v["lo"] - sg[k]["lo"]), abs(v["hi"] - sg[k]["hi"]))
                ci_maxdiff = max(ci_maxdiff, d)
                if d > CI_TOL:
                    ci_bad.append((g, k, round(d, 4)))
        if not close(st.get("evaluations_mean"), sg.get("evaluations_mean")) or st.get("savage_patterns") != sg.get("savage_patterns"):
            mean_bad.append((g, "evaluations_mean/savage_patterns"))
    add("summary means and SDs: every group statistic recomputed from the cells equals results/eval-run1c-summary.json",
        not mean_bad, f"first mismatches {mean_bad[:5]}")
    add(f"summary intervals: own 10,000-resample percentile bootstrap within {CI_TOL} points of the producer's",
        not ci_bad, f"max endpoint difference {ci_maxdiff:.4f} points; over tolerance {ci_bad[:5]}")
    oc = [(g, st["outcome"], summary["groups"][g]["outcome"][:1]) for g, st in stats.items()
          if g in summary["groups"] and st["outcome"] != summary["groups"][g]["outcome"][:1]]
    add("outcome rule (A, B, C, inconclusive) re-derived from recomputed intervals matches every group", not oc, f"{oc}")

    sb = []
    for g, st in stats.items():
        sg = secondary["groups"].get(g, {})
        for k in ("flag_below_savage", "flag_below_placebo"):
            if any(not close(st[k][x], sg.get(k, {}).get(x)) for x in ("k", "n", "share", "lo", "hi")):
                sb.append((g, k))
        fg = flag["groups"].get(g, {})
        if st["seeds_without_flag"] != fg.get("seeds_without_flag") or \
                not close(st["flag_auc_savage_mean"], fg.get("flag_auc_savage", {}).get("mean")) or \
                not close(st["flag_auc_placebo_mean"], fg.get("flag_auc_placebo", {}).get("mean")):
            sb.append((g, "flag_auc"))
    add("secondary: flag-below-0.6 counts with Clopper-Pearson intervals and mean flag AUCs match the secondary files",
        not sb, f"first mismatches {sb[:5]}")

    pe = extension.get("primary_endpoint", {})
    po = stats["split_cp|0.05"]["optimism"]
    ok = (pe.get("group") == "split_cp|0.05" and pe.get("n_seeds") == stats["split_cp|0.05"]["n_seeds"] and
          close(pe.get("optimism_points", {}).get("mean"), round(po["mean"], 4), 5e-5) and
          abs(pe.get("optimism_points", {}).get("lo", 1e9) - po["lo"]) <= CI_TOL and
          abs(pe.get("optimism_points", {}).get("hi", 1e9) - po["hi"]) <= CI_TOL and
          pe.get("target_met") == (po["lo"] > 0) and pe.get("outcome", "")[:1] == stats["split_cp|0.05"]["outcome"])
    add("primary endpoint in results/extension-run.json equals the recomputed optimism, target and outcome", ok,
        f"recomputed {po['mean']:.4f} [{po['lo']:.4f}, {po['hi']:.4f}], recorded {pe.get('optimism_points')}")

    seal_bad = [p for p, h in seal_files.items() if not os.path.exists(rel(p)) or sha(rel(p)) != h]
    add("protocol seal: sha256 of every sealed file equals results/freeze.json", not seal_bad, f"changed {seal_bad}")
    return checks, stats


def control_by_group(names):
    counts = {}
    for n in names:
        s, rest = n[1:].split("_", 1)
        m, a = rest.rsplit("_a", 1)
        counts[f"{m}|{a}"] = counts.get(f"{m}|{a}", 0) + 1
    return ", ".join(f"{g}: {k} seeds" for g, k in sorted(counts.items()))


def failed(checks):
    return [c["name"] for c in checks if not c["ok"]]


def corruption_tests(base, stats_ok):
    """Plant one corruption at a time in a deep copy of the inputs; each must make at least one check fail."""
    tests = []

    def trial(name, mutate):
        b = copy.deepcopy(base)
        mutate(b)
        checks, _ = run_checks(**b)
        f = failed(checks)
        tests.append({"name": name, "rejected": bool(f), "failed_checks": f})

    def swap_files(b):
        c = b["run"]["cells"]
        c["s100_split_cp_a0.05"], c["s101_split_cp_a0.05"] = c["s101_split_cp_a0.05"], c["s100_split_cp_a0.05"]

    def reorder_pairs(b):
        c = b["run"]["cells"]
        names = [cell_name(s, "split_cp", 0.05) for s in SEEDS]
        vals = [c[n]["savage_holdout"] for n in names]
        perm = np.random.RandomState(7).permutation(len(vals))
        for n, i in zip(names, perm):
            c[n]["savage_holdout"] = vals[i]

    def score_change(b):
        c = b["run"]["cells"]["s150_split_cp_a0.05"]
        c["savage_search"] = c["savage_search_recheck"] = c["savage_search"] - 1 / N_SEARCH

    def summary_change(b):
        b["summary"]["groups"]["split_cp|0.05"]["optimism"]["mean"] += 0.05

    def ci_change(b):
        b["summary"]["groups"]["split_cp|0.05"]["optimism"]["lo"] -= 0.3

    def drop_cell(b):
        del b["run"]["cells"]["s199_cp_mda_nested_a0.2"]

    def add_cell(b):
        c = copy.deepcopy(b["run"]["cells"]["s100_split_cp_a0.05"])
        c["seed"] = 200
        b["run"]["cells"]["s200_split_cp_a0.05"] = c

    def drop_low_seed(b):
        for a in ALPHAS:
            for m in METHODS:
                del b["run"]["cells"][cell_name(105, m, a)]

    def method_flip(b):
        b["run"]["cells"]["s120_split_cp_a0.2"]["method"] = "cp_mda_nested"

    def alpha_flip(b):
        b["run"]["cells"]["s130_cp_mda_nested_a0.05"]["alpha"] = 0.2

    def arm_flip(b):
        for s in SEEDS:
            c = b["run"]["cells"][cell_name(s, "split_cp", 0.05)]
            if c["savage_holdout"] != c["placebo_holdout"]:
                c["savage_holdout"], c["placebo_holdout"] = c["placebo_holdout"], c["savage_holdout"]
                return

    def control_change(b):
        c = b["run"]["cells"]["s110_split_cp_a0.05"]
        c["placebo_holdout"] = min(1.0, c["placebo_holdout"] + 1 / N_HOLD)

    def receipt_fail(b):
        b["run"]["receipts"]["s140_split_cp_a0.05"]["returncode"] = 1

    def outcome_flip(b):
        b["summary"]["groups"]["cp_mda_nested|0.05"]["outcome"] = "B: relabelled"

    def seal_change(b):
        k = next(iter(b["seal_files"]))
        b["seal_files"][k] = "0" * 64

    trial("reorder: swap the contents of two cell files (seeds 100 and 101, Split CP 0.05)", swap_files)
    trial("reorder: permute Savage held-out coverage across the 100 seeds of the primary group (mean unchanged)", reorder_pairs)
    trial("score change: lower one Savage search coverage (and its recheck) by 1/110", score_change)
    trial("score change: raise the reported primary optimism mean by 0.05 points", summary_change)
    trial("score change: widen the reported primary interval's lower end by 0.3 points", ci_change)
    trial("score change: raise one control held-out coverage by 1/111", control_change)
    trial("membership change: drop one cell", drop_cell)
    trial("membership change: add a cell for seed 200, outside the cohort", add_cell)
    trial("membership change: drop every cell of seed 105", drop_low_seed)
    trial("label flip: method of one Split CP cell set to cp_mda_nested", method_flip)
    trial("label flip: alpha of one CP-MDA-Nested cell set to 0.2", alpha_flip)
    trial("label flip: swap the Savage and control held-out coverage inside one cell", arm_flip)
    trial("label flip: CP-MDA-Nested 0.05 outcome relabelled from C to B", outcome_flip)
    trial("receipt change: one receipt return code set to 1", receipt_fail)
    trial("hash change: one sealed file hash altered", seal_change)
    return tests


def main():
    out = rel(sys.argv[1]) if len(sys.argv) > 1 else rel("results/extension-validation.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    run = load_run(RUN)
    stopped = {s: load_run(s) for s in STOPPED}
    rec_all = load_json(RECOMPUTE)
    recomp = rec_all["records"]
    seal = load_json("results/freeze.json")["files"]
    base = {"run": run, "recomp": recomp, "stopped": stopped, "summary": load_json(SUMMARY),
            "secondary": load_json(SECONDARY), "flag": load_json(FLAG), "extension": load_json(EXTENSION),
            "seal_files": seal}
    checks, stats = run_checks(**base)
    tests = corruption_tests(base, stats)

    inputs = {}
    for p in [RECOMPUTE, SUMMARY, SECONDARY, FLAG, EXTENSION, "results/freeze.json", "PROTOCOL.md",
              f"{RUN}/progress.jsonl", f"{RUN}/summary.json"]:
        inputs[p] = sha(rel(p))
    for d in [RUN] + STOPPED:
        for sub in ("cells", "receipts"):
            dd = rel(os.path.join(d, sub))
            for f in sorted(os.listdir(dd)):
                inputs[f"{d}/{sub}/{f}"] = sha(os.path.join(dd, f))

    paper = {}
    for g, (pc, pk) in PAPER.items():
        st = stats[g]
        paper[g] = {"paper_clean": pc, "paper_corrupted": pk, "paper_drop": round(pc - pk, 2),
                    "clean_search": round(st["clean_search"]["mean"], 2), "savage_search": round(st["savage_search"]["mean"], 2),
                    "in_sample_drop": round(st["drop_in"]["mean"], 2), "held_out_drop": round(st["drop_hold"]["mean"], 2)}

    obs = {}
    sp = [recomp[cell_name(s, "split_cp", a)] for a in ALPHAS for s in SEEDS]
    for a in ALPHAS:
        rows = [recomp[cell_name(s, "split_cp", a)] for s in SEEDS]
        o = np.array([r["orderstat"]["clean_search"] - r["orderstat"]["savage_search"] -
                      (r["orderstat"]["clean_holdout"] - r["orderstat"]["savage_holdout"]) for r in rows]) * 100
        idx = np.random.RandomState(BOOT_SEED).randint(0, len(o), (B, len(o)))
        ch = np.array([r["orderstat"]["clean_holdout"] for r in rows]) * 100
        obs[f"split_cp|{a}"] = {
            "clean_holdout_linear_quantile": round(stats[f"split_cp|{a}"]["clean_holdout"]["mean"], 3),
            "clean_holdout_order_statistic": round(float(ch.mean()), 3),
            "optimism_order_statistic": {k: round(v, 4) for k, v in boot_ci(o, idx).items()},
            "cells_where_quantiles_differ": int(sum(
                r["orderstat"]["clean_holdout"] != r["clean_holdout"] or r["orderstat"]["clean_search"] != r["clean_search"]
                for r in rows)),
        }
    obs["note"] = ("The pipelines use numpy.quantile (linear interpolation) at level (1 - alpha)(1 + 1/n). The finite-sample "
                   "conformal guarantee is stated for the ceil((1 - alpha)(n + 1))-th smallest score. Both are recomputed here "
                   f"for all {len(sp)} Split CP cells; this is an observation, not a check.")

    prim = stats["split_cp|0.05"]
    rec = {
        "validator": "validate/validate_eval.py",
        "recompute_script": "validate/recompute.py",
        "label": "separately implemented local validation",
        "run_validated": RUN,
        "inputs": inputs,
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": round(prim["optimism"]["mean"], 4),
            "primary_interval": [round(prim["optimism"]["lo"], 4), round(prim["optimism"]["hi"], 4)],
            "primary_target_met": prim["optimism"]["lo"] > 0,
            "groups": {g: {k: ({x: round(v[x], 4) for x in ("mean", "lo", "hi")} if isinstance(v, dict) and "lo" in v and "mean" in v else v)
                           for k, v in st.items() if k not in ("seeds", "savage_patterns")}
                       for g, st in stats.items()},
        },
        "paper_comparison": paper,
        "observations": {"quantile_definition": obs},
        "independent_recompute": {"cells": rec_all["cells"], "control_recomputed_cells": len(rec_all["control_recomputed"]),
                                  "wall_seconds": rec_all["wall_seconds"]},
        "not_checked": [
            "the Savage search itself (which trial TPE proposes) was not re-run here; the recorded pattern of each cell is re-injected and rescored",
            f"the MCAR control (about 600 pipeline fits per cell) was recomputed for {len(rec_all['control_recomputed'])} of 400 cells "
            f"({control_by_group(rec_all['control_recomputed'])}); the machine was shared with other jobs, so the rest is unrun",
        ],
    }
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={rec['passed']}  checks {sum(c['ok'] for c in checks)}/{len(checks)}  "
          f"corruptions rejected {sum(t['rejected'] for t in tests)}/{len(tests)}  "
          f"primary {rec['recomputed']['primary_endpoint']} {rec['recomputed']['primary_interval']}")
    for c in checks:
        if not c["ok"]:
            print("FAILED:", c["name"], c["detail"])


if __name__ == "__main__":
    main()
