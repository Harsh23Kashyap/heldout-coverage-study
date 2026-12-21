# Taste review

## Third build (findings fix round 1, 14 Dec, 03:55 to about 06:10)

Final line on the final build (page SHA-256 01494509284103745d..., 14 Dec about 06:36): GATE: PASS (0 open, 3 waivers)

Last change, after QA failed at mobile performance 89: the hero lead carries data-enter-media, so it stands from the first paint and settles with the ruler instead of fading in after the h1; the h1 still rises out of its word masks and the buttons fade in, so the hero still enters (hero-enter passes). Lighthouse saw the lead as the largest paint; held at opacity 0, it painted at 1.26 s observed. The gate was armed as a new build for this page (`gate.mjs --start ... --new`) because the previous PASS had closed its build.

The findings were rewritten (claims C37 to C48), so the page changed: a new section `#control` (Savage against a column-matched random control, with a five-interval residual chart) leads our results; outcome letters and "specific to systematic missing values" are gone from the settings chart and the record explorer; the paper table gained a drop column; checks gained the flag-to-drop correlation, the order-statistic held-out drop and the end-to-end run; limits now carry the conditional-interval line, both second implementations and the reruns as determinism only. The gate was armed as a new build before any markup (`gate.mjs --start dist/index.html --root dist --kind tech --category "Savage reproduction study" --primary "Compare seed records" --new`).

Rounds:
- `taste.sh check` once (copy-lint, then consistency at 1440, 1024, 820, 768 and 390; it reached the layout step at its 600 s limit). Fixed from it: copy-contrast (5 contrast frames, budget 2: rewritten as positive statements), copy-headings on two h3s, settings and records running past their bottom padding at 1440.
- `taste.sh quick` three times and the layout check at 1440 and 390 four times between rounds (none counts as a round).
- Gate round 1: GATE: FAIL 10. Fixed: copy-headings on the limits heading and the unrun note (renamed after the subject: "Limits and validation of the Savage rebuild", "Unrun Savage checks and arms"); bleed-one-side of the paper table at 390 (four columns did not fit 342px: on a phone each row's method name now takes its own line above its three values); screen-height of seven phone sections at 2.01 to 2.15 screens (copy cut to fit two screens: the reproduction facts list merged into its paragraph, shorter leads in control, study, settings and records, one record table row and the record's coverage note removed, since the tallies carry the same counts); neighbour method at 390 (the method step's longer text reverted).
- Gate round 2: GATE: PASS, with verify PASS and QA PASS 43 of 43 in the same run.
- After round 2 the 200% text shot on a tablet showed every interval chart collapsed to a dot (the label and value columns are rem-wide, so at 200% text they took the whole row; the earlier build had the same fault). Fixed with a container query: a chart narrower than 30rem stacks its rows. That build, and two later load-only changes (data.json trimmed, built HTML without source indentation), were each gated on a newly armed build because a PASS closes its build: GATE: PASS, then GATE: FAIL 6 on an attempt that dropped the interval charts' role=img (reverted; the gate stopped counting them as visuals), then GATE: PASS on the final page.

Waivers: 3 of 5, all container-edges on chart labels that sit on their data values: the hero ruler's "96.2" value label, its "95% target" label, and the slope chart's right-hand mean label "2.53". The fourth waiver of the second build (the checks chart's axis ticks) matched nothing on this build and was removed.

Open items: none.

Copy-lint WARN kept: copy-footer-signoff on "Built by Harsh Kashyap with [historical development credit omitted] assistance.", the required assistance disclosure of the footer.


Final build (14 Dec), after the last fix: GATE: PASS (the gate armed again on the final page, run by private/scratch/site-round2.sh all after slop_scan and verify.mjs and before toolkit QA).

## Build 2 rounds, 13 and 14 Dec

- Round 1 (13 Dec 23:42, orchestrator's run): GATE: FAIL 12. Round 2 (14 Dec, shortly after midnight): GATE: FAIL 7. Round 3 (14 Dec 01:06): GATE: PASS. Three `--quick` looks between rounds 2 and 3 (QUICK 1, QUICK 1, QUICK 0) did not count as rounds.
- The PASS closed build 2 (its gate record is kept in private/notes/taste-gate-build2-pass.json). The page then changed only in how it loads (the explorer's script as its own chunk, the two fonts subset and preloaded, the slope chart's 100 lines as one path), so the gate was armed again on the same page (`gate.mjs --start dist/index.html --root dist --kind tech --category "Savage reproduction study" --primary "Compare seed records" --new`) and run once on the final build.
- No open items. Waivers: 3 of 5, all container-edges on chart labels (the coverage ruler's value labels, its 95% target label, and the axis ticks of the checks interval chart), each a label that sits on its data value, not on a text line.

What fixed the 12 FAILs of round 1:

- credit-wall (1440, 390): the credits are one line of 168 characters ("Code: Savage (MIT, unchanged); CP-MDA-Nested after Zaffran et al. (MIT). Page: ..."), under the kit's 220-character and one-line limits.
- section-height, records and the explorer (1440): Play 10 seeds and Download record moved into the control row and the group line into the record card; the section now ends inside its bottom padding. This also fixed section-gaps records / checks (78px).
- section-height, settings (1440): each setting's name and "above the control" line share a row and the unit moved onto the key row.
- section-gaps paper / method (1440) and, after the fix, method / study (round 2): the live method moment now starts its words on the section's top line and its frame runs to the bottom padding, so the screens on both sides of it keep one gap.
- section-gaps study / settings (390): the study section is two phone screens as two groups (`.g2m`), its words then its slope chart, which grows to fill the second screen. On desktop the split is text left, chart right, the kit's split order.
- sparse records (1440, 390): data.json now loads once the hero entrance ends (or within a screen of the records), so the explorer is drawn before the gate measures it.
- neighbour method (390) and section-gaps paper / method (390, rounds 2 and the quick looks): Chrome measured the paragraph inside the closed "How the reproduction was run" disclosure as content past the paper section. The note is open text under the table now, at the small size, and the table rows hold one line on a phone inside their scroll region.
- hero-fold and hero-maxchars (390): the lead is one sentence shorter on every width (the 100 seeds stay in the ruler's row label), the key sits under the ruler on a phone, so the hero ends at 844px.
- container-edges (1440): the checks chart's axis ticks, waived as chart labels (above).
- Round 2 also caught kit-edited on three kit stylesheets: the CSS trim made for the Lighthouse round shipped modified kit files in dist. The trim is gone and the kit files ship verbatim; website/build/slim_kit_css.mjs is kept, marked unused.
- Round 2's off-viewport at 320 (the explorer's table) came from a one-line-rows rule; it now applies only to the paper table, which scrolls inside its region.
- Round 2's section-gaps limits / footer at 390 (329px): the limits matrix rows and its note have more space on a phone, which brought the gap under the limit.

Not checked by the gate and still uneven: at 768x1024 the paper, settings, records, checks and limits sections run 1.1 to 1.4 screens (the kit lets tablet sections grow past their screens). The gate's rhythm widths are 1440 and 390; the 768 tiles of this build were measured by the layout probe but not read by eye in this round.

## Build 2 changes, 13 Dec

Twelve open items is more than the five the bar allows, so a second build was armed (`gate.mjs --start dist/index.html --root dist --kind tech --category "Savage reproduction study" --primary "Compare seed records" --new`, 3 rounds; the first build's gate.json is kept in private/notes/taste-gate-build1.json). The page plan changed instead of adding waivers (UI-SPEC.md, Page plan of the second build):

- Items 9 and 10 (phone screen-height of study and limits) and the tablet heights of the same two sections (2.41 and 2.06 screens at 768, measured on 13 Dec with assets/layout/check.mjs): the study section is split into study and settings, the limits section into checks and limits.
- Items 6 to 8 (phone neighbour): sections whose stacked phone content runs past one and a half screens take exactly two (`--hm: 2` on paper, study, records, checks, limits).
- Items 1 to 3 (no-visual): the four settings are one interval chart; the record explorer gains a 100-seed strip of the open setting; the checks section carries a per-seed flag chart and an interval chart of the quantile and redraw checks; the limits section keeps the 400-record matrix and loses the licence note (credits are one footer line now, house rule 1).
- Items 11 and 12 (phone hero 13px past the fold, also at maxChars): the hero legend is shortened to one line on a phone (Clean, Savage, Random control), about 29px.
- Items 4 and 5 (the "98" tick): the last axis tick is end-aligned in CSS (added after build 1's last round); consistency.mjs has not checked it yet.
- The 13 Dec layout check ran once, on the page as it stood before these changes; it also reported the records section sparse at every size because the records had not loaded when it measured (they load within a screen of view or 2.5 s after load).

Not yet seen in a browser: the layout probe, verify.mjs, the GUIDE step 6 scripts, the gate rounds and toolkit QA on this build. The probe (`PRT_LANE=browser PRT_HEAVY_GB=2 python3 -m prt heavy -- node private/scratch/probe.mjs ...`) waited in the shared queue from 21:35 to 22:59 (84 minutes): about 37 to 42 GB of 48 GB held (wired 27 GB, two models in the shared ollama server) and swap 8.7 to 10.6 GB, against the queue's rule of 16 GB unheld while swap is over 6 GB. It was stopped; no Chrome started. Next: `cd [local checkout path omitted] && PRT_LANE=browser PRT_HEAVY_GB=2 python3 -m prt heavy -- bash [local checkout path omitted] all`, then read the shots, fix, and run the gate until PASS or OPEN with at most five research-site items.

## Build 1 rounds, 9 Dec

Armed on 9 Dec before markup (`gate.mjs --start dist/index.html --root dist --kind tech --category "Savage reproduction study" --primary "Compare seed records"`, 3 rounds). Rounds: 1 at 13:33 (FAIL 37), 2 at 14:08 (FAIL 16), 3 at 15:04 (OPEN 12). Two `--quick` looks between rounds did not count as rounds. The line printed by the rerun after the last fix is in UNSLOP_REVIEW.md, Final lines.

## What the three rounds fixed

- Placeholder outlines: every interval was written in square brackets, which the kit marks as a placeholder. All 10 page intervals and the card intervals now read "(95% interval a to b)" once, then "(a to b)".
- Cut text in the coverage ruler: value labels were children of 12px dots; they are now siblings positioned on the axis.
- No visual: the paper section gained a paper-against-rebuild bar chart for Tables 7 and 8; each of the four settings cards gained a three-bar chart; the record explorer's tallies are one labelled figure; the limits section gained a 400-square matrix of the seed records.
- Heading scale: all h3 at the kit's one h3 size.
- Text contrast on the band: the limits band moved from moss #4d6b2f (5.61:1) to #3f5826 (7.37:1, declared in palette.json).
- Split lines: the study split and the record split now start their right column on column 7 (x 732), the same line as every other split.
- Focus: an ink ring 3px outside the solid primary button.
- Sections: the limits disclosures are open text (no accordion), so no section changes height after load; the hero ruler sits on the page ground under a hairline instead of a band of its own.
- Phone: the nav button and the hero's second button are hidden under 640px (the hero button and the nav menu carry them), the stage note is hidden there, the ruler label column is a share of the plot width (it had collapsed at 200% text), footer links wrap.
- Copy: headings name the study, Savage or a count; the lead is one sentence shorter.

## Waivers (3 of 5)

All three are chart labels that the container-line rule reads as text blocks: the clean and corrupted value labels of the coverage ruler sit on their data points, and the "95% target" label sits on the target line. Moving them to a text line would detach them from the values they label.

## The 12 open items, each with its research-site reason

1. no-visual, study section (charts cover 13%, rule wants about 25%): the section is the result itself, two paragraphs of numbers with intervals, a 100-seed slope chart and four cards with bar charts. Every number comes from claims.json; a larger picture would repeat the same values.
2. no-visual, record explorer (6%): the section is the working application (method, alpha and seed controls, the record, its tallies, the group table, export). The rule counts pictures, not controls.
3. no-visual, limits section (11%): the section is the disclosure the study must carry (scope, validation, unrun work, evidence labels and licences), with the 400-record matrix beside it.
4. container-edges, "98" tick at 1440 (8px past the right line) and
5. row-lines, the same tick: the last axis tick of the coverage ruler is centred on its value, so half of it passes the plot's right edge. Chart axis labels are a research-site requirement; the fix (end-aligning the last tick) is noted for the next build, it was not made after the rounds ran out.
6. neighbour, paper section at 390 (50px of the method section shows) and
7. neighbour, method section at 390 (168px of the paper section shows) and
8. neighbour-ground, records at 390 (56px of the limits band shows) and
9. screen-height, study at 390 (3.93 screens) and
10. screen-height, limits at 390 (2.95 screens): on a phone these sections hold tables, charts and disclosure text that cannot be cut to a whole number of screens without dropping numbers or provenance lines.
11. hero-fold at 390 (the hero ends at 857px, 13px past 844) and
12. hero-maxchars, the same: the first screen must lead with the question and what the paper showed (plan 5.8 for a sensitive finding), so the h1 stays at 39 characters and the three-row coverage ruler stays on it.

## Not done by the taste check

`taste.sh check` ran once in round 1 (copy-lint, consistency, layout and the 1440, 1024 and 820 shots); it hit its 600 s limit at the 768 shot. The later rounds used the gate (which runs consistency and the layout check) and `shoot.mjs` at 1440 and 390 with section tiles, all read.

## First-screen directions

Both rendered at 1440 x 900 (design/directions/a-fold.png, b-fold.png). Kept A, the dealt product hero with the coverage ruler; reason in UI-SPEC.md.

## Earlier attempts

Four earlier queue attempts (11:49 to 13:09) never started a browser: the shared heavy queue was full. This stage's first queued round was admitted at 13:20.
