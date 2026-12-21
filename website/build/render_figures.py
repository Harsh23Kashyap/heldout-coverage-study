"""Render the page's static figures from public/data.json into build/figures/*.html (vite.config.ts inlines them).

Coverage rulers are HTML, so their labels stay live text at every width; the slope chart is SVG with its labels in HTML.
Every value printed here is rounded the way claims.json shows it.
"""
import json
import os

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "public", "data.json")
OUT = os.path.join(HERE, "figures")
LO, HI = 88.0, 98.0


def pos(v):
    return f"{(v - LO) / (HI - LO) * 100:.2f}%"


def fmt(v, nd=2):
    return f"{v:.{nd}f}"


def axis(target, label):
    ticks = "".join(f'<span class="ruler__tick" style="--x:{pos(t)}">{t}</span>' for t in (88, 90, 92, 94, 96, 98))
    return (f'<div class="ruler__axis" aria-hidden="true">{ticks}</div>'
            f'<span class="ruler__target" style="--x:{pos(target)}" aria-hidden="true"></span>'
            f'<p class="ruler__target-label" style="--x:{pos(target)}">{label}</p>')


def row(label, clean, corrupt, kind, clean_txt, corrupt_txt, ci_clean=None, ci_corrupt=None):
    whisk = ""
    for ci, cls in ((ci_clean, "clean"), (ci_corrupt, kind)):
        if ci:
            whisk += f'<span class="ruler__ci ruler__ci--{cls}" style="--a:{pos(ci[0])};--b:{pos(ci[1])}"></span>'
    a, b = sorted((clean, corrupt))
    desc = f"{label}: clean {clean_txt}, corrupted {corrupt_txt}"
    return (f'<li class="ruler__row">'
            f'<span class="ruler__label">{label}</span>'
            f'<span class="ruler__track" aria-hidden="true">{whisk}'
            f'<span class="ruler__bar ruler__bar--{kind}" style="--a:{pos(a)};--b:{pos(b)}"></span>'
            f'<span class="ruler__dot ruler__dot--clean" style="--x:{pos(clean)}"></span>'
            f'<span class="ruler__dot ruler__dot--{kind}" style="--x:{pos(corrupt)}"></span>'
            f'<span class="ruler__val ruler__val--clean" style="--x:{pos(clean)}">{clean_txt}</span>'
            f'<span class="ruler__val" style="--x:{pos(corrupt)}">{corrupt_txt}</span>'
            f'</span></li>'), desc


def legend(items):
    return '<ul class="ruler__legend">' + "".join(f'<li><span class="key key--{k}" aria-hidden="true"></span>{t}</li>' for k, t in items) + "</ul>"


def hero(g):
    s = g["split_cp|0.05"]
    rows = [
        row("Paper, Table 7, 5 seeds", 96.2, 91.7, "savage", "96.2", "91.7"),
        row("Rebuild, untouched rows, Savage, 100 seeds", s["clean_holdout"]["mean"], s["savage_holdout"]["mean"], "savage",
            fmt(s["clean_holdout"]["mean"]), fmt(s["savage_holdout"]["mean"]),
            (s["clean_holdout"]["lo"], s["clean_holdout"]["hi"]), (s["savage_holdout"]["lo"], s["savage_holdout"]["hi"])),
        row("Rebuild, untouched rows, random-column control", s["clean_holdout"]["mean"], s["placebo_holdout"]["mean"], "random",
            fmt(s["clean_holdout"]["mean"]), fmt(s["placebo_holdout"]["mean"]),
            None, (s["placebo_holdout"]["lo"], s["placebo_holdout"]["hi"])),
    ]
    label = "Split CP coverage at alpha 0.05 in percent against the 95% target. " + "; ".join(d for _, d in rows) + "."
    return (f'<figure class="ruler" role="img" aria-label="{label}">'
            + legend([("clean", "Clean"), ("savage", "Savage"), ("random", "Random-column control")])
            + '<div class="ruler__plot">' + axis(95, "95% target") + '<ol class="ruler__rows">' + "".join(h for h, _ in rows) + "</ol></div>"
            + '<p class="ruler__unit">Coverage in percent, with 95% bootstrap intervals.</p></figure>')


def forest(g):
    """The four settings as one interval chart: for each, the points lost on search rows, on untouched rows, and under the
    random control on untouched rows, with 95% bootstrap intervals, on one shared 0 to 10 point axis."""
    lo, hi = 0.0, 10.0
    p = lambda v: f"{(max(lo, min(hi, v)) - lo) / (hi - lo) * 100:.2f}%"
    names = [("split_cp|0.05", "Split CP, alpha 0.05", 95), ("split_cp|0.2", "Split CP, alpha 0.2", 80),
             ("cp_mda_nested|0.05", "CP-MDA-Nested, alpha 0.05", 95), ("cp_mda_nested|0.2", "CP-MDA-Nested, alpha 0.2", 80)]
    measures = [("drop_in", "Search rows", "savage-in"), ("drop_hold", "Untouched rows", "savage"),
                ("placebo_drop_hold", "Random-column control", "random")]
    ticks = "".join(f'<span class="ruler__tick" style="--x:{p(v)}">{v}</span>' for v in (0, 2, 4, 6, 8, 10))
    sets, desc = [], []
    for key, label, tgt in names:
        s = g[key]
        rows = []
        for f, name, k in measures:
            m, a, b = s[f]["mean"], s[f]["lo"], s[f]["hi"]
            rows.append(f'<div class="fp__row"><span class="fp__lab">{name}</span><span class="fp__track">'
                        f'<span class="fp__ci fp__ci--{k}" style="--a:{p(a)};--b:{p(b)}"></span>'
                        f'<span class="fp__dot fp__dot--{k}" style="--x:{p(m)}"></span></span>'
                        f'<span class="fp__val">{fmt(m)} <span class="muted">({fmt(a)} to {fmt(b)})</span></span></div>')
        e, r = s["excess_hold"], s["cm_residual"]
        role = "exploratory" if s["exploratory"] else "primary"
        desc.append(f"{label} ({role}): search rows {fmt(s['drop_in']['mean'])}, untouched rows {fmt(s['drop_hold']['mean'])}, "
                    f"random-column control {fmt(s['placebo_drop_hold']['mean'])}, excess over it {fmt(e['mean'])}, "
                    f"column-matched residual {fmt(r['mean'])}")
        sets.append(f'<div class="fp__set"><div class="fp__head"><p class="fp__name">{label}<span class="muted">, target {tgt}%, {role}</span></p></div>'
                    + "".join(rows)
                    + f'<p class="fp__out">Excess over control: random column {fmt(e["mean"])} <span class="muted">({fmt(e["lo"])} to {fmt(e["hi"])})</span>, '
                    f'Savage\'s column {fmt(r["mean"])} <span class="muted">({fmt(r["lo"])} to {fmt(r["hi"])})</span></p></div>')
    axis = f'<div class="fp__axis" aria-hidden="true"><span class="fp__axis-in">{ticks}</span></div>'
    cols = [sets[:2], sets[2:]]
    body = "".join(f'<div class="fp__col">{axis}{"".join(c)}</div>' for c in cols)
    key = legend([("savage-in", "Search rows"), ("savage", "Untouched rows"), ("random", "Random-column control, untouched rows")])
    return (f'<figure class="fp" role="img" aria-label="Coverage points lost, 100 seeds per setting, with 95% intervals. {"; ".join(desc)}.">'
            + '<div class="fp__key">' + key
            + '<p class="ruler__unit">Coverage points lost, clean minus corrupted: means over 100 seeds with 95% bootstrap intervals over seeds.</p></div>'
            + f'<div class="fp__cols">{body}</div></figure>')


def claim_values(data, cid):
    return next(c for c in data["claims"] if c["id"] == cid)["display_values"]


def flag_fig(data):
    """Per-seed flag AUC for Split CP at alpha 0.05: one tick per seed for Savage and for the random control, the chance
    line at 0.5 and the 0.6 line the secondary count uses; the means and intervals are claim C21's."""
    lo, hi = 0.3, 1.0
    p = lambda v: f"{(v - lo) / (hi - lo) * 100:.2f}%"
    cs = [c for c in data["cells"] if c["method"] == "split_cp" and c["alpha"] == 0.05]
    v = claim_values(data, "C21")
    rows = []
    for key, name, k, mean, a, b in (("flag_auc_savage", "Savage", "savage", v[1], v[2], v[3]),
                                     ("flag_auc_placebo", "Random control", "random", v[4], v[5], v[6])):
        vals = [c[key] for c in cs if c[key] is not None]
        # one path per row, a 16-unit vertical stroke per seed on a 0 to 1000 axis (the span-per-tick version weighed 13 KB)
        d = "".join(f"M{(min(hi, max(lo, x)) - lo) / (hi - lo) * 1000:.1f} 0v16" for x in vals)
        ticks = (f'<svg class="fl__svg fl__svg--{k}" viewBox="0 0 1000 16" preserveAspectRatio="none" aria-hidden="true" '
                 f'focusable="false"><path d="{d}"/></svg>')
        rows.append(f'<div class="fl__row"><span class="fl__lab">{name}, {len(vals)} seeds</span><span class="fl__track">{ticks}'
                    f'<span class="fl__mean" style="--x:{p(float(mean))}"></span></span>'
                    f'<span class="fl__val">{mean} <span class="muted">({a} to {b})</span></span></div>')
    axis = "".join(f'<span class="ruler__tick" style="--x:{p(t)}">{t}</span>' for t in (0.4, 0.5, 0.6, 0.8, 1.0))
    return ('<figure class="fl" role="img" aria-label="Label-free flag AUC per seed, Split CP at alpha 0.05: '
            f'Savage mean {v[1]} ({v[2]} to {v[3]}), random control mean {v[4]} ({v[5]} to {v[6]}); chance is 0.5.">'
            + legend([("seed-t", "One seed"), ("chance", "Chance, 0.5")])
            + f'<div class="fl__axis" aria-hidden="true"><span class="fl__axis-in">{axis}</span></div>'
            + f'<div class="fl__plot"><span class="fl__chance" style="--x:{p(0.5)}" aria-hidden="true"></span>{"".join(rows)}</div>'
            + '<p class="ruler__unit">Flag AUC per seed; the long tick is the mean, the value its 95% bootstrap interval.</p></figure>')


def checks_fig(data):
    """Two checks on the Split CP alpha 0.05 result: the selection share under each quantile, and the held-out drop under
    Savage's own draw against 10 fresh draws (claims C1, C25, C2 and C20)."""
    lo, hi = 0.0, 4.0
    p = lambda v: f"{(v - lo) / (hi - lo) * 100:.2f}%"
    c1, c25, c2, c20, c40 = (claim_values(data, i) for i in ("C1", "C25", "C2", "C20", "C40"))
    rows = [("Selection, linear quantile", c1[1], c1[2], c1[3], "savage-in"),
            ("Selection, order statistic rescore", c25[3], c25[4], c25[5], "savage-in"),
            ("Selection, end to end, seeds 200 to 299", c40[4], c40[5], c40[6], "savage-in"),
            ("Untouched rows, Savage's draw", c20[5], c2[c2.index("2.53") + 1], c2[c2.index("2.53") + 2], "savage"),
            ("Untouched rows, 10 fresh draws", c20[1], c20[2], c20[3], "savage")]
    out = []
    for name, m, a, b, k in rows:
        out.append(f'<div class="fp__row"><span class="fp__lab">{name}</span><span class="fp__track">'
                   f'<span class="fp__ci fp__ci--{k}" style="--a:{p(float(a))};--b:{p(float(b))}"></span>'
                   f'<span class="fp__dot fp__dot--{k}" style="--x:{p(float(m))}"></span></span>'
                   f'<span class="fp__val">{m} <span class="muted">({a} to {b})</span></span></div>')
    ticks = "".join(f'<span class="ruler__tick" style="--x:{p(t)}">{t}</span>' for t in (0, 1, 2, 3, 4))
    desc = "; ".join(f"{n} {m} ({a} to {b})" for n, m, a, b, _ in rows)
    return (f'<figure class="fp fp--checks" role="img" aria-label="Split CP at alpha 0.05, coverage points with 95% intervals: {desc}.">'
            + f'<div class="fp__axis" aria-hidden="true"><span class="fp__axis-in">{ticks}</span></div>' + "".join(out)
            + '<p class="ruler__unit">Coverage points, Split CP at alpha 0.05, 100 seeds a row; bars are 95% bootstrap intervals.</p></figure>')


def residual_fig(data):
    """AMENDMENT-3 and 4, Split CP at alpha 0.05: Savage's held-out drop minus the column-matched control's, five
    intervals on one axis, with the zero line and the 0.90-point line of one held-out row (claims C37, C38, C40, C8)."""
    lo, hi = -0.5, 1.5
    p = lambda v: f"{(v - lo) / (hi - lo) * 100:.2f}%"
    c37, c38, c40, c8 = (claim_values(data, i) for i in ("C37", "C38", "C40", "C8"))
    row = c8[0]
    rows = [("Linear quantile, 100 seeds", c37[1], c37[2], c37[3]),
            ("Linear quantile, seeds and rows", c37[1], c37[4], c37[6]),
            ("Order statistic, 100 seeds", c38[0], c38[1], c38[2]),
            ("Order statistic, seeds and rows", c38[0], c38[3], c38[5]),
            ("End to end, seeds 200 to 299", c40[13], c40[14], c40[15])]
    out = []
    for name, m, a, b in rows:
        out.append(f'<div class="fp__row"><span class="fp__lab">{name}</span><span class="fp__track">'
                   f'<span class="fp__ref fp__ref--zero" style="--x:{p(0)}"></span><span class="fp__ref fp__ref--row" style="--x:{p(float(row))}"></span>'
                   f'<span class="fp__ci fp__ci--res" style="--a:{p(float(a))};--b:{p(float(b))}"></span>'
                   f'<span class="fp__dot fp__dot--res" style="--x:{p(float(m))}"></span></span>'
                   f'<span class="fp__val">{m} <span class="muted">({a} to {b})</span></span></div>')
    ticks = "".join(f'<span class="ruler__tick" style="--x:{p(t)}">{t}</span>' for t in (-0.5, 0, 0.5, 1.0, 1.5))
    desc = "; ".join(f"{n} {m} ({a} to {b})" for n, m, a, b in rows)
    key = legend([("res", "Savage minus the column-matched control"), ("zero", "0, no difference"), ("row", f"One held-out row, {row}")])
    return (f'<figure class="fp fp--res" role="img" aria-label="Split CP at alpha 0.05, held-out drop of Savage minus the column-matched control, coverage points with 95% intervals: {desc}. One held-out row is {row} points.">'
            + key + f'<div class="fp__axis" aria-hidden="true"><span class="fp__axis-in">{ticks}</span></div>' + "".join(out)
            + '<p class="ruler__unit">Coverage points, Split CP at alpha 0.05; bars are 95% bootstrap intervals over seeds, or over seeds and the 442 rows.</p></figure>')


def slope(cells, g):
    pts = [c for c in cells if c["method"] == "split_cp" and c["alpha"] == 0.05]
    W, H, top, bot = 640, 360, 16, 344
    lo_v, hi_v = -6.0, 14.0

    def y(v):
        return top + (hi_v - v) / (hi_v - lo_v) * (bot - top)
    # one path of 100 segments (one <line> per seed weighed 5 KB more)
    segs = []
    for c in pts:
        din = (c["clean_search"] - c["savage_search"]) * 100
        dho = (c["clean_holdout"] - c["savage_holdout"]) * 100
        segs.append(f"M0 {y(din):.1f}L{W} {y(dho):.1f}")
    lines = [f'<path d="{"".join(segs)}"/>']
    s = g["split_cp|0.05"]
    grid = "".join(f'<line class="sl-grid" x1="0" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>' for v in (-5, 0, 5, 10))
    mean = f'<line class="sl-mean" x1="0" y1="{y(s["drop_in"]["mean"]):.1f}" x2="{W}" y2="{y(s["drop_hold"]["mean"]):.1f}"/>'
    ctrl = f'<line class="sl-ctrl" x1="0" y1="{y(s["placebo_drop_in"]["mean"]):.1f}" x2="{W}" y2="{y(s["placebo_drop_hold"]["mean"]):.1f}"/>'
    dots = "".join(f'<span class="{cls}" style="--x:{x}%;--y:{(y(v) / H) * 100:.2f}%"></span>' for cls, x, v in (
        ("slope__dot", 0, s["drop_in"]["mean"]), ("slope__dot", 100, s["drop_hold"]["mean"]),
        ("slope__dot slope__dot--ctrl", 0, s["placebo_drop_in"]["mean"]), ("slope__dot slope__dot--ctrl", 100, s["placebo_drop_hold"]["mean"])))
    ylab = "".join(f'<span class="slope__y" style="--y:{(y(v) / H) * 100:.2f}%">{v}</span>' for v in (-5, 0, 5, 10))
    svg = (f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true" focusable="false">{grid}'
           f'<line class="sl-axis" x1="0" x2="0" y1="{top}" y2="{bot}"/><line class="sl-axis" x1="{W}" x2="{W}" y1="{top}" y2="{bot}"/>'
           f'<g class="sl-seeds">{"".join(lines)}</g>{ctrl}{mean}</svg>')
    return ('<figure class="slope" role="img" aria-label="Coverage points lost per seed, Split CP at alpha 0.05, 100 seeds: '
            f'search rows on the left, untouched rows on the right. Mean {fmt(s["drop_in"]["mean"])} to {fmt(s["drop_hold"]["mean"])}; '
            f'random control {fmt(s["placebo_drop_in"]["mean"])} to {fmt(s["placebo_drop_hold"]["mean"])}.">'
            + legend([("seed", "One seed (100)"), ("savage", "Savage, mean over seeds"), ("random", "Random-column control, mean")])
            + f'<div class="slope__plot">{ylab}<div class="slope__area">{svg}{dots}'
            f'<span class="slope__end slope__end--l" style="--y:{(y(s["drop_in"]["mean"]) / H) * 100:.2f}%">{fmt(s["drop_in"]["mean"])}</span>'
            f'<span class="slope__end slope__end--r" style="--y:{(y(s["drop_hold"]["mean"]) / H) * 100:.2f}%">{fmt(s["drop_hold"]["mean"])}</span>'
            f'<span class="slope__end slope__end--l slope__end--ctrl" style="--y:{(y(s["placebo_drop_in"]["mean"]) / H) * 100:.2f}%">{fmt(s["placebo_drop_in"]["mean"])}</span>'
            f'<span class="slope__end slope__end--r slope__end--ctrl" style="--y:{(y(s["placebo_drop_hold"]["mean"]) / H) * 100:.2f}%">{fmt(s["placebo_drop_hold"]["mean"])}</span>'
            '</div></div><div class="slope__x" aria-hidden="true"><span>110 search rows</span><span>111 untouched rows</span></div>'
            '<p class="ruler__unit">Coverage points lost (clean minus corrupted); one line per seed.</p></figure>')


PAPER = {"split_cp|0.05": (96.2, 91.7), "split_cp|0.2": (80.0, 70.8), "cp_mda_nested|0.05": (95.0, 89.0), "cp_mda_nested|0.2": (81.6, 73.5)}


def paper_fig(g):
    """Tables 7 and 8 against the rebuild's search rows: one pair of clean-to-corrupted bars per setting, on a 68 to 100
    percent axis, with each setting's own target as a tick. The values themselves are in the table beside it."""
    lo, hi = 68.0, 100.0
    p = lambda v: f"{(v - lo) / (hi - lo) * 100:.2f}%"
    names = {"split_cp|0.05": ("Split CP, alpha 0.05", 95), "split_cp|0.2": ("Split CP, alpha 0.2", 80),
             "cp_mda_nested|0.05": ("CP-MDA-Nested, alpha 0.05", 95), "cp_mda_nested|0.2": ("CP-MDA-Nested, alpha 0.2", 80)}
    rows, desc = [], []
    for key, (label, tgt) in names.items():
        pc, pk = PAPER[key]
        rc, rk = g[key]["clean_search"]["mean"], g[key]["savage_search"]["mean"]
        desc.append(f"{label}: paper {pc:g} to {pk:g}, rebuild {rc:.2f} to {rk:.2f}")
        rows.append(f'<div class="pf__row"><span class="pf__name">{label}</span><span class="pf__track">'
                    f'<span class="pf__tgt" style="--x:{p(tgt)}"></span>'
                    f'<span class="pf__bar pf__bar--paper" style="--a:{p(pk)};--b:{p(pc)}"></span>'
                    f'<span class="pf__bar pf__bar--rebuild" style="--a:{p(rk)};--b:{p(rc)}"></span></span></div>')
    ticks = "".join(f'<span class="ruler__tick" style="--x:{p(v)}">{v}</span>' for v in (70, 80, 90, 100))
    key = legend([("paper", "Paper, clean to corrupted"), ("rebuild", "Rebuild, search rows"), ("tgt", "Target")])
    return (f'<figure class="pf" role="img" aria-label="Coverage in percent, clean to corrupted, by method and alpha. {"; ".join(desc)}.">'
            + key + f'<div class="pf__axis" aria-hidden="true">{ticks}</div>' + "".join(rows)
            + '<p class="ruler__unit">Coverage in percent; each bar runs from corrupted to clean.</p></figure>')


def matrix(cells):
    """The 400 records as 4 rows of 100 squares, shaded by held-out rows lost to Savage's corruption (words only, no counts)."""
    names = [("split_cp", 0.05, "Split CP, alpha 0.05"), ("split_cp", 0.2, "Split CP, alpha 0.2"),
             ("cp_mda_nested", 0.05, "CP-MDA-Nested, alpha 0.05"), ("cp_mda_nested", 0.2, "CP-MDA-Nested, alpha 0.2")]
    rows = []
    for m, a, label in names:
        cs = sorted((c for c in cells if c["method"] == m and c["alpha"] == a), key=lambda c: c["seed"])
        assert len(cs) == 100
        sq = ""
        for c in cs:
            lost = round((c["clean_holdout"] - c["savage_holdout"]) * c["n_holdout"])
            level = 0 if lost <= 0 else (1 if lost <= 2 else 2)
            sq += "<i></i>" if level == 0 else f'<i class="m{level}"></i>'
        rows.append(f'<div class="mx__row"><span class="mx__name">{label}</span><span class="mx__cells">{sq}</span></div>')
    key = legend([("mx0", "No held-out row lost"), ("mx1", "One or two rows lost"), ("mx2", "Three or more rows lost")])
    return ('<figure class="mx" role="img" aria-label="The 400 seed records, one square each, in four rows by setting, '
            'shaded by how many held-out rows Savage\'s corruption cost.">' + key + "".join(rows)
            + '<p class="ruler__unit">One square per seed record, seeds in order; held-out rows lost to the corruption.</p></figure>')


def main():
    data = json.load(open(DATA))
    os.makedirs(OUT, exist_ok=True)
    figs = {"hero-ruler": hero(data["groups"]), "groups": forest(data["groups"]), "flag": flag_fig(data), "checks": checks_fig(data), "slope": slope(data["cells"], data["groups"]), "matrix": matrix(data["cells"]), "paper": paper_fig(data["groups"]), "residual": residual_fig(data)}
    for name, html in figs.items():
        with open(os.path.join(OUT, f"{name}.html"), "w") as f:
            f.write(html)
    print("figures:", ", ".join(figs))


if __name__ == "__main__":
    main()
