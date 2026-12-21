"""Validate AMENDMENT-3.md (column-matched control) and AMENDMENT-4.md (order-statistic run) from raw outputs.

Imports nothing from src/ or scripts/. Inputs: the stored cells (results/eval-run1c), the column-matched cells
and receipts (results/colmatch-run1), the order-statistic cells and receipts (results/os-run1), both summaries,
the seals, and the second-implementation recomputes (validate/recompute_colmatch.py, validate/recompute_os.py).
Every check is run on the recorded outputs, then on planted corruptions, each of which must be rejected.

Usage: validate_colmatch.py <out_json>
"""
import copy
import glob
import gzip
import hashlib
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recompute import split, N_ROWS  # noqa: E402  (validate/)

BOOT, SEED_BOOT, CROSS_BOOT = 10_000, 20261209, 20261214
PTS = 100.0
PRIMARY = "split_cp|0.05"
TOL = 1e-9
FILES = {"stored": "results/eval-run1c", "cm": "results/colmatch-run1", "cm_summary": "results/colmatch-run1-summary.json",
         "os": "results/os-run1", "os_summary": "results/os-run1-summary.json",
         "re_cm": "results/validation-recompute-colmatch.json", "re_os": "results/validation-recompute-os.json"}
SEALS = ["results/freeze.json", "results/freeze-amendment-3.json", "results/freeze-amendment-4.json"]


def rel(p):
    return os.path.join(PKG, p)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_dir(d):
    return {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(rel(d), "cells", "*.json")))}


def load_receipts(d):
    out = {}
    for p in sorted(glob.glob(os.path.join(rel(d), "receipts", "*.json.gz"))):
        with gzip.open(p) as f:
            r = json.load(f)
        out[os.path.basename(p)[:-8]] = {"returncode": r["returncode"], "timed_out": r["timed_out"]}
    return out


def close(a, b):
    return a is not None and b is not None and abs(a - b) <= TOL


# Statistics, written from AMENDMENT-3.md and PROTOCOL.md.

def seed_ci(x):
    x = np.asarray(x, float)
    idx = np.random.RandomState(SEED_BOOT).randint(0, len(x), size=(BOOT, len(x)))
    m = x[idx].mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(m, 2.5)), "hi": float(np.percentile(m, 97.5))}


def seq_ci(x, rng):
    x = np.asarray(x, float)
    m = x[rng.randint(0, len(x), size=(BOOT, len(x)))].mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(m, 2.5)), "hi": float(np.percentile(m, 97.5))}


def crossed_ci(D, M):
    rng = np.random.RandomState(CROSS_BOOT)
    S = D.shape[0]
    W = rng.multinomial(S, np.full(S, 1 / S), size=BOOT).astype(float)
    V = rng.multinomial(N_ROWS, np.full(N_ROWS, 1 / N_ROWS), size=BOOT).astype(float)
    est = (W @ (D * 1.0) * V).sum(axis=1) / (W @ M * V).sum(axis=1)
    return {"mean": float(D.sum() / M.sum()), "lo": float(np.percentile(est, 2.5)), "hi": float(np.percentile(est, 97.5))}


def reading(si, ci):
    if si["lo"] > 0 and ci["lo"] > 0:
        return "above"
    if si["hi"] < 0 and ci["hi"] < 0:
        return "below"
    return "not separable"


_CACHE = {}


def memo(fn):
    """Cache a statistic by a hash of its inputs, so planted corruptions recompute only what they touch."""
    def wrap(*args):
        key = (fn.__name__, hashlib.sha256(json.dumps(args, sort_keys=True, default=str).encode()).hexdigest())
        if key not in _CACHE:
            _CACHE[key] = fn(*args)
        return copy.deepcopy(_CACHE[key])
    return wrap


@memo
def group_stats(pairs, kind, sel_key):
    vals = {"savage_drop_hold": [], "control_drop_in": [], "control_drop_hold": [], "residual": []}
    D, M = np.zeros((len(pairs), N_ROWS)), np.zeros((len(pairs), N_ROWS))
    for i, (_, r) in enumerate(pairs):
        ch = np.array(r["clean"][kind]["holdout_hits"])
        sh = np.array(r["savage"][kind]["holdout_hits"])
        sel = r["control_selected_by"][sel_key]
        th = np.array(sel["holdout_hits"][kind])
        ts = sel["search_by_quantile"][kind] if "search_by_quantile" in sel else sel["search"]
        vals["savage_drop_hold"].append(PTS * (ch.mean() - sh.mean()))
        vals["control_drop_in"].append(PTS * (r["clean"][kind]["search"] - ts))
        vals["control_drop_hold"].append(PTS * (ch.mean() - th.mean()))
        vals["residual"].append(PTS * (th.mean() - sh.mean()))
        ho = np.array(r["holdout_rows"])
        D[i, ho] = PTS * (th - sh)
        M[i, ho] = 1.0
    out = {k: seed_ci(v) for k, v in vals.items()}
    out["residual_crossed"] = crossed_ci(D, M)
    out["reading"] = reading(out["residual"], out["residual_crossed"])
    out["per_seed_residual"] = vals["residual"]
    out["_identity"] = max(abs(a - (b - c)) for a, b, c in zip(vals["residual"], vals["savage_drop_hold"],
                                                               vals["control_drop_hold"]))
    return out


@memo
def flag_assoc(cells):
    keep = [c for c in cells if c.get("flag_auc_savage") is not None]
    f = np.array([c["flag_auc_savage"] for c in keep])
    h = np.array([PTS * (c["clean_holdout"] - c["savage_holdout"]) for c in keep])
    idx = np.random.RandomState(SEED_BOOT).randint(0, len(keep), size=(BOOT, len(keep)))
    b = np.array([spearmanr(f[j], h[j]).correlation for j in idx])
    b = b[np.isfinite(b)]
    return {"n": len(keep), "rho": float(spearmanr(f, h).correlation),
            "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5))}


def os_per_seed(c):
    d = {k: PTS * c[k] for k in ("clean_search", "clean_holdout", "savage_search", "savage_holdout",
                                  "placebo_search", "placebo_holdout", "missing_rate")}
    d["drop_in"] = d["clean_search"] - d["savage_search"]
    d["drop_hold"] = d["clean_holdout"] - d["savage_holdout"]
    d["optimism"] = d["drop_in"] - d["drop_hold"]
    d["placebo_drop_in"] = d["clean_search"] - d["placebo_search"]
    d["placebo_drop_hold"] = d["clean_holdout"] - d["placebo_holdout"]
    d["excess_hold"] = d["drop_hold"] - d["placebo_drop_hold"]
    d["drop_hold_redraw"] = d["clean_holdout"] - PTS * c["savage_holdout_redraw_mean"]
    d["flag_auc_savage"] = c["flag_auc_savage"]
    d["flag_auc_placebo"] = c["flag_auc_placebo"]
    return d


# Checks.

def run_checks(b):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    st, cm, re_cm, osc, re_os = b["stored"], b["cm"], b["re_cm"], b["os"], b["re_os"]
    groups = {}
    for n, c in st.items():
        groups.setdefault(f"{c['method']}|{c['alpha']}", set()).add(c["seed"])
    add("A3 membership: one column-matched cell per stored cell, 400 cells, 4 groups x seeds 100 to 199",
        set(cm) == set(st) and len(cm) == 400 and all(v == set(range(100, 200)) for v in groups.values()) and len(groups) == 4,
        f"{len(cm)} cells, {len(st)} stored")
    common = sorted(set(cm) & set(st))
    bad = [n for n in common if not (cm[n]["seed"] == st[n]["seed"] and cm[n]["method"] == st[n]["method"]
                                     and cm[n]["alpha"] == st[n]["alpha"] and cm[n].get("source_cell") == n + ".json")]
    add("A3 identity: seed, method, alpha and source cell match the stored cell", not bad, f"{len(bad)} differ")
    bad = [n for n in common if not (cm[n]["column"] == st[n]["savage_cols"][0] and cm[n]["missing_rows"] == st[n]["missing_rows"]
                                     and cm[n]["looks"] == st[n]["evaluations"] and cm[n]["stream"] == 30000 + st[n]["seed"])]
    add("A3 design: column = savage_cols[0], missing count, K looks and stream 30000 + seed as sealed", not bad, f"{len(bad)} differ")
    bad = []
    for n in common:
        tr, se, ho = split(cm[n]["seed"])
        if cm[n]["holdout_rows"] != [int(i) for i in ho] or len(ho) != 111 or set(ho) & (set(tr) | set(se)):
            bad.append(n)
    add("A3 split: held-out rows equal the protocol split (111 rows, disjoint from training and search, same order)",
        not bad, f"{len(bad)} differ")
    flags = sum(all(cm[n]["checks"].values()) and len(cm[n]["checks"]) == 5 for n in common)
    add("A3 reproduction flags: all 5 per-cell reproduction checks true", flags == len(common) == 400, f"{flags} of {len(common)}")
    bad = []
    for n in common:
        r, c = cm[n], st[n]
        arrs = [r["clean"][k]["holdout_hits"] for k in r["clean"]] + [r["savage"][k]["holdout_hits"] for k in r["savage"]]
        arrs += [h for s in r["control_selected_by"].values() for h in s["holdout_hits"].values()]
        if any(len(a) != 111 or set(a) - {0, 1} for a in arrs):
            bad.append(n)
            continue
        if any("search_by_quantile" in s and not close(s["search"], s["search_by_quantile"][k])
               for k, s in r["control_selected_by"].items()):
            bad.append(n)
            continue
        if not (close(np.mean(r["clean"]["numpy"]["holdout_hits"]), c["clean_holdout"])
                and close(np.mean(r["savage"]["numpy"]["holdout_hits"]), c["savage_holdout"])
                and close(r["clean"]["numpy"]["search"], c["clean_search"]) and close(r["savage"]["numpy"]["search"], c["savage_search"])):
            bad.append(n)
    add("A3 hits: every hit vector has 111 binary entries, each selected search coverage equals its own quantile entry, and the clean and Savage means equal the stored coverages",
        not bad, f"{len(bad)} differ")
    bad = []
    for n in common:
        r, q = cm[n], re_cm.get(n)
        if q is None or q["missing_rows_recomputed"] != st[n]["missing_rows"] or q["holdout_rows"] != r["holdout_rows"]:
            bad.append(n)
            continue
        for part in ("clean", "savage"):
            for k in r[part]:
                if not (close(q[part][k]["search"], r[part][k]["search"]) and q[part][k]["holdout_hits"] == r[part][k]["holdout_hits"]):
                    bad.append(n)
        for k, s in r["control_selected_by"].items():
            t = q["control"][k]
            if t["look"] != s["look"] or not close(t["search"], s["search"]) or t["holdout_hits"] != s["holdout_hits"]:
                bad.append(n)
            if "search_by_quantile" in s and any(not close(t["search_by_quantile"][x], v) for x, v in s["search_by_quantile"].items()):
                bad.append(n)
    add("A3 second implementation: clean, Savage and control (look, search coverage, every held-out hit, both quantiles) equal",
        not bad and len(re_cm) == 400, f"{len(set(bad))} cells differ, {len(re_cm)} recomputed")
    rc = b["cm_receipts"]
    add("A3 receipts: one receipt per cell, exit 0, no timeout",
        set(rc) == set(cm) and all(str(v["returncode"]) == "0" and not v["timed_out"] for v in rc.values()), f"{len(rc)} receipts")

    sm = b["cm_summary"]
    bad = []
    rec = {}
    for key in sorted(groups):
        pairs = sorted(((st[n], cm[n]) for n in common if f"{st[n]['method']}|{st[n]['alpha']}" == key), key=lambda p: p[0]["seed"])
        g = sm["groups"].get(key, {})
        kinds = [("numpy", "numpy", "numpy")]
        if key.startswith("split_cp"):
            kinds += [("orderstat_rescore", "orderstat", "numpy"), ("orderstat_selected_descriptive", "orderstat", "orderstat")]
        for label, kind, sel in kinds:
            mine = group_stats(pairs, kind, sel)
            rec[f"{key}|{label}"] = mine
            got = g.get(label, {})
            for m in ("savage_drop_hold", "control_drop_in", "control_drop_hold", "residual", "residual_crossed"):
                if any(not close(mine[m][x], got.get(m, {}).get(x)) for x in ("mean", "lo", "hi")):
                    bad.append(f"{key} {label} {m}")
            if not got.get("residual_reading", "").startswith(mine["reading"]):
                bad.append(f"{key} {label} reading")
            if len(got.get("per_seed_residual", [])) != len(pairs) or any(
                    not close(a, x) for a, x in zip(mine["per_seed_residual"], got.get("per_seed_residual", []))):
                bad.append(f"{key} {label} per-seed residual")
            if mine["_identity"] > 1e-9:
                bad.append(f"{key} {label} identity")
        uni = seed_ci([PTS * (c["clean_holdout"] - c["placebo_holdout"]) for c, _ in pairs])
        dif = seed_ci([PTS * (np.mean(r["control_selected_by"]["numpy"]["holdout_hits"]["numpy"]) - c["placebo_holdout"]) for c, r in pairs])
        for nm, v in (("uniform_control_drop_hold", uni), ("uniform_minus_colmatched_control_drop_hold", dif)):
            if any(not close(v[x], g.get(nm, {}).get(x)) for x in ("mean", "lo", "hi")):
                bad.append(f"{key} {nm}")
        rec[f"{key}|uniform_minus_colmatched"] = dif
        fa = flag_assoc([c for c, _ in pairs])
        got = g.get("flag_association", {}).get("flag_vs_holdout_drop", {})
        if g.get("flag_association", {}).get("n_seeds") != fa["n"] or any(not close(fa[x], got.get(x)) for x in ("rho", "lo", "hi")):
            bad.append(f"{key} flag association")
        rec[f"{key}|flag_vs_holdout_drop"] = fa
        if g.get("exploratory") != (key != PRIMARY) or g.get("n_seeds") != len(pairs):
            bad.append(f"{key} exploratory label or n")
    add("A3 summary: every drop, residual, seed and crossed interval, reading, uniform contrast and flag association recomputed",
        not bad, "; ".join(bad[:6]))
    p = rec.get(f"{PRIMARY}|numpy")
    add("A3 primary reading: Split CP alpha 0.05 residual is not separable from 0 under both quantiles, as stated",
        p is not None and p["reading"] == "not separable" and rec[f"{PRIMARY}|orderstat_rescore"]["reading"] == "not separable"
        and sm["groups"][PRIMARY]["numpy"]["residual_reading"].startswith("not separable")
        and sm["groups"][PRIMARY]["orderstat_rescore"]["residual_reading"].startswith("not separable"), "")
    add("A3 reading rule: the three readings are mutually exclusive on every recomputed group",
        all(sum([r["residual"]["lo"] > 0 and r["residual_crossed"]["lo"] > 0, r["residual"]["hi"] < 0 and r["residual_crossed"]["hi"] < 0]) <= 1
            for k, r in rec.items() if "residual" in r), "")

    # AMENDMENT-4.
    add("A4 membership: 100 cells, seeds 200 to 299, Split CP order statistic, alpha 0.05",
        sorted(c["seed"] for c in osc.values()) == list(range(200, 300))
        and all(c["method"] == "split_cp_os" and c["alpha"] == 0.05 for c in osc.values())
        and all(n == f"s{c['seed']}_split_cp_os_a0.05" for n, c in osc.items()), f"{len(osc)} cells")
    add("A4 seeds fresh: no seed of 200 to 299 is in the stored cohort",
        not ({c["seed"] for c in osc.values()} & {c["seed"] for c in st.values()}), "")
    bad = [n for n, c in osc.items() if not (c["n_train"] == 221 and c["n_search"] == 110 and c["n_holdout"] == 111 and c["budget"] == 66
                                              and c["savage_search_recheck"] == c["savage_search"] and c["colmatch_column"] == c["savage_cols"][0]
                                              and c["missing_rows"] <= c["budget"] and close(c["missing_rate"], c["missing_rows"] / 221)
                                              and close(c["savage_holdout_redraw_mean"], float(np.mean(c["savage_holdout_redraw"]))))]
    add("A4 cell identities: sizes, budget, search recheck, matched column, missing rate = missing rows / 221, redraw mean",
        not bad, f"{len(bad)} differ")
    keys = ("clean_search", "clean_holdout", "missing_rows", "savage_search", "savage_holdout", "placebo_search", "placebo_col",
            "placebo_holdout", "colmatch_search", "colmatch_look", "colmatch_column", "colmatch_holdout")
    bad = []
    for n, c in osc.items():
        q = re_os.get(n)
        if q is None or any((not close(q[k], c[k])) if isinstance(c[k], float) else q[k] != c[k] for k in keys):
            bad.append(n)
    add("A4 second implementation: clean, Savage (recorded pattern), uniform and column-matched controls under the order statistic equal",
        not bad and len(re_os) == 100, f"{len(bad)} cells differ, {len(re_os)} recomputed")
    rc = b["os_receipts"]
    add("A4 receipts: one receipt per cell, exit 0, no timeout",
        set(rc) == set(osc) and all(str(v["returncode"]) == "0" and not v["timed_out"] for v in rc.values()), f"{len(rc)} receipts")
    cs = sorted(osc.values(), key=lambda c: c["seed"])
    rows = [os_per_seed(c) for c in cs]
    rng = np.random.RandomState(SEED_BOOT)
    g = b["os_summary"]["groups"].get("split_cp_os|0.05", {})
    bad = []
    mine = {}
    for metric in rows[0]:
        mine[metric] = seq_ci([r[metric] for r in rows], rng)
    rng = np.random.RandomState(SEED_BOOT)
    for nm, vals in (("colmatch_drop_in", [PTS * (c["clean_search"] - c["colmatch_search"]) for c in cs]),
                     ("colmatch_drop_hold", [PTS * (c["clean_holdout"] - c["colmatch_holdout"]) for c in cs]),
                     ("colmatch_residual", [PTS * (c["colmatch_holdout"] - c["savage_holdout"]) for c in cs])):
        mine[nm] = seq_ci(vals, rng)
    for m, v in mine.items():
        if any(not close(v[x], g.get(m, {}).get(x)) for x in ("mean", "lo", "hi")):
            bad.append(m)
    if "outcome" in g or g.get("n_seeds") != 100:
        bad.append("outcome letter present or n")
    if not close(mine["optimism"]["mean"], mine["drop_in"]["mean"] - mine["drop_hold"]["mean"]):
        bad.append("optimism identity")
    add("A4 summary: every estimate and seed interval recomputed (no outcome letter), optimism = in-sample minus held-out drop",
        not bad, "; ".join(bad[:6]))
    rec["A4"] = mine

    seal_bad = [f"{s}:{p}" for s, files in b["seals"].items() for p, h in files.items() if not os.path.exists(rel(p)) or sha(rel(p)) != h]
    add("seals: sha256 of every file in freeze.json, freeze-amendment-3.json and freeze-amendment-4.json unchanged",
        not seal_bad, f"changed {seal_bad}")
    return checks, rec


def corruptions(base):
    out = []

    def trial(name, fn):
        b = copy.deepcopy(base)
        fn(b)
        checks, _ = run_checks(b)
        out.append({"name": name, "rejected": not all(c["ok"] for c in checks),
                    "failed_checks": [c["name"].split(":")[0] for c in checks if not c["ok"]]})

    P = "s100_split_cp_a0.05"
    Q = "s101_split_cp_a0.05"

    def reorder_rows(b):
        b["cm"][P]["holdout_rows"] = b["cm"][P]["holdout_rows"][::-1]

    def reorder_hits(b):
        h = b["cm"][P]["control_selected_by"]["numpy"]["holdout_hits"]["numpy"]
        i0, i1 = h.index(0), h.index(1)
        h[i0], h[i1] = 1, 0

    def flip_label(b):
        h = b["cm"][Q]["control_selected_by"]["numpy"]["holdout_hits"]["numpy"]
        h[5] = 1 - h[5]

    def flip_savage_hit(b):
        h = b["cm"][P]["savage"]["orderstat"]["holdout_hits"]
        h[0] = 1 - h[0]

    def score_change(b):
        b["cm"][P]["control_selected_by"]["numpy"]["search"] += 1 / 110

    def drop_cell(b):
        del b["cm"]["s150_cp_mda_nested_a0.2"]

    def swap_cells(b):
        b["cm"][P], b["cm"][Q] = b["cm"][Q], b["cm"][P]

    def member_row(b):
        tr, _, _ = split(100)
        b["cm"][P]["holdout_rows"][3] = int(tr[0])

    def col_change(b):
        c = b["cm"][P]
        c["column"] = "age" if c["column"] != "age" else "bmi"

    def looks_change(b):
        b["cm"][Q]["looks"] += 1

    def stream_change(b):
        b["cm"][Q]["stream"] = 10000 + 101

    def flag_false(b):
        b["cm"]["s120_cp_mda_nested_a0.05"]["checks"]["savage_holdout_equal"] = False

    def summary_residual(b):
        b["cm_summary"]["groups"][PRIMARY]["numpy"]["residual"]["mean"] += 0.01

    def summary_crossed(b):
        b["cm_summary"]["groups"][PRIMARY]["numpy"]["residual_crossed"]["lo"] = 0.01

    def summary_reading(b):
        b["cm_summary"]["groups"][PRIMARY]["numpy"]["residual_reading"] = "above 0: held-out, column-matched support"

    def summary_exploratory(b):
        b["cm_summary"]["groups"]["split_cp|0.2"]["exploratory"] = False

    def receipt_fail(b):
        b["cm_receipts"][P]["returncode"] = 1

    def os_score(b):
        b["os"]["s210_split_cp_os_a0.05"]["colmatch_holdout"] += 1 / 111

    def os_label(b):
        b["os"]["s211_split_cp_os_a0.05"]["placebo_col"] = "bmi" if b["os"]["s211_split_cp_os_a0.05"]["placebo_col"] != "bmi" else "age"

    def os_member(b):
        c = b["os"].pop("s299_split_cp_os_a0.05")
        c["seed"] = 150
        b["os"]["s150_split_cp_os_a0.05"] = c

    def os_summary(b):
        b["os_summary"]["groups"]["split_cp_os|0.05"]["optimism"]["lo"] -= 0.05

    def os_letter(b):
        b["os_summary"]["groups"]["split_cp_os|0.05"]["outcome"] = "B"

    def seal_change(b):
        k = next(iter(b["seals"]["results/freeze-amendment-3.json"]))
        b["seals"]["results/freeze-amendment-3.json"][k] = "0" * 64

    for name, fn in [("reorder: held-out row order reversed in one cell", reorder_rows),
                     ("reorder: two held-out hits of the control swapped in one cell", reorder_hits),
                     ("label flip: one control held-out hit flipped", flip_label),
                     ("label flip: one Savage order-statistic held-out hit flipped", flip_savage_hit),
                     ("score change: control search coverage raised by one row", score_change),
                     ("membership change: one column-matched cell removed", drop_cell),
                     ("membership change: two cells swapped", swap_cells),
                     ("membership change: a training row put among the held-out rows", member_row),
                     ("design change: control column differs from Savage's", col_change),
                     ("design change: one more look recorded", looks_change),
                     ("design change: control stream replaced by the uniform control's", stream_change),
                     ("reproduction flag set false in one cell", flag_false),
                     ("summary: primary residual mean shifted by 0.01", summary_residual),
                     ("summary: crossed lower end moved above 0", summary_crossed),
                     ("summary: primary reading flipped to above 0", summary_reading),
                     ("summary: a secondary group relabelled confirmatory", summary_exploratory),
                     ("receipt: one cell exit code 1", receipt_fail),
                     ("A4 score change: column-matched held-out coverage raised by one row", os_score),
                     ("A4 label change: uniform control column renamed", os_label),
                     ("A4 membership change: a cohort seed substituted for seed 299", os_member),
                     ("A4 summary: optimism lower end lowered by 0.05", os_summary),
                     ("A4 summary: sealed outcome letter added back", os_letter),
                     ("hash change: one AMENDMENT-3 sealed file hash altered", seal_change)]:
        trial(name, fn)
    return out


def main():
    out = sys.argv[1]
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    base = {"stored": load_dir(FILES["stored"]), "cm": load_dir(FILES["cm"]), "os": load_dir(FILES["os"]),
            "cm_receipts": load_receipts(FILES["cm"]), "os_receipts": load_receipts(FILES["os"]),
            "cm_summary": json.load(open(rel(FILES["cm_summary"]))), "os_summary": json.load(open(rel(FILES["os_summary"]))),
            "re_cm": json.load(open(rel(FILES["re_cm"])))["records"], "re_os": json.load(open(rel(FILES["re_os"])))["records"],
            "seals": {s: json.load(open(rel(s)))["files"] for s in SEALS}}
    checks, rec = run_checks(base)
    tests = corruptions(base)
    inputs = {FILES[k]: sha(rel(FILES[k])) for k in ("cm_summary", "os_summary", "re_cm", "re_os")}
    for k in ("stored", "cm", "os"):
        for sub in ("cells", "receipts"):
            for p in sorted(glob.glob(os.path.join(rel(FILES[k]), sub, "*"))):
                if k == "stored" and sub == "receipts":
                    continue
                inputs[os.path.relpath(p, PKG)] = sha(p)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    p, o = rec[f"{PRIMARY}|numpy"], rec[f"{PRIMARY}|orderstat_rescore"]
    res = {"validator": "validate/validate_colmatch.py",
           "second_implementation": ["validate/recompute_colmatch.py", "validate/recompute_os.py", "validate/recompute.py"],
           "amendments": ["AMENDMENT-3.md", "AMENDMENT-4.md"], "inputs": inputs, "passed": passed, "checks": checks,
           "corruption_tests": tests,
           "recomputed": {
               "primary_endpoint": {"name": "AMENDMENT-3 residual, Split CP alpha 0.05, Savage held-out drop minus column-matched control held-out drop, coverage points",
                                    "numpy": {"mean": p["residual"]["mean"], "seed_ci": [p["residual"]["lo"], p["residual"]["hi"]],
                                              "crossed_ci": [p["residual_crossed"]["lo"], p["residual_crossed"]["hi"]], "reading": p["reading"]},
                                    "orderstat_rescore": {"mean": o["residual"]["mean"], "seed_ci": [o["residual"]["lo"], o["residual"]["hi"]],
                                                          "crossed_ci": [o["residual_crossed"]["lo"], o["residual_crossed"]["hi"]], "reading": o["reading"]}},
               "groups": {k: {m: v[m] for m in ("savage_drop_hold", "control_drop_hold", "residual", "residual_crossed") if m in v}
                          for k, v in rec.items() if isinstance(v, dict) and "residual" in v},
               "uniform_minus_colmatched_primary": rec[f"{PRIMARY}|uniform_minus_colmatched"],
               "flag_vs_holdout_drop_primary": rec[f"{PRIMARY}|flag_vs_holdout_drop"],
               "amendment_4": {k: rec["A4"][k] for k in ("clean_holdout", "drop_in", "drop_hold", "optimism", "excess_hold",
                                                        "colmatch_drop_hold", "colmatch_residual", "missing_rate")}}}
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    print(f"passed={passed}  checks {sum(c['ok'] for c in checks)}/{len(checks)}  "
          f"corruptions rejected {sum(t['rejected'] for t in tests)}/{len(tests)}")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    print("primary residual numpy", round(p["residual"]["mean"], 4), [round(x, 4) for x in (p["residual"]["lo"], p["residual"]["hi"])],
          "crossed", [round(x, 4) for x in (p["residual_crossed"]["lo"], p["residual_crossed"]["hi"])], p["reading"])


if __name__ == "__main__":
    main()
