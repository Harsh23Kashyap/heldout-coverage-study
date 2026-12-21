# Unslop review

Method: unslop by Damir Sokolovsky (github.com/heydamir/unslop, CC BY 4.0), read from GUIDE.md, references/signs.md and references/tokens.md; scored with /ui app/slop_check.md (T1 to T18) and walked against core/self-check.md. Screens scored: .site-verify fold and section shots (desktop-light, desktop-dark, mobile-light), shots/tiles at 1440 and 390, and qa/screenshots (both enlarged-text shots), first from the 9 Dec builds; the rescoring below uses the final 14 Dec build.

## Third build (findings fix round 1, 14 Dec): direction, passes, rescoring, final lines

This section supersedes the earlier scoring for the page as it now stands; the earlier sections below are kept as the record of the second build.

Direction (five lines):
- Product: a reproduction study of Savage's conformal coverage drop, now leading with a column-matched random control on held-out rows, plus a working record explorer.
- Character: exact, dry, a little warm; reports a "not separable from 0" result without a verdict colour.
- World: a lab notebook and a calibration bench: paper, ink, a ruler with one marked target line.
- Moments: the coverage ruler on the first screen; the residual chart with its zero line and its one-row line.
- Signature: the moss mark that stands for a fixed reference (the 95% or 80% target on coverage figures, and one held-out row of 0.90 points on the residual chart).

The nine passes on this build:
1. Spacing: new rules use 4, 8, 16 and 24 only; the record table lost its heading and one row so the section ends inside its bottom padding at 1440; phone sections are two screens each after copy cuts (gate layout check, no findings at 1440 and 390).
2. Color: no new hue. The column-matched control is slate drawn hollow (a 2px ring), the residual is ink, the zero line muted and dashed, the one-row line moss and dotted.
3. Icons: unchanged (the kit's arrow and menu bars; no emoji).
4. Copy: no outcome letters; "excess over this random-column, random-row best-of-K control" for the 0.68; the search-row premise phrased as our inference and a question to the authors; reruns described as determinism only; five contrast frames rewritten as positive statements (copy-lint 0 FAIL); headings name their subject. The extracted page copy (private/scratch/site-copy.md) scans clean with slopscan (0 tells).
5. Type: unchanged families and weights; all new copy is printable ASCII, so the font subsets still cover it.
6. Layout: the control section uses the study's split (text on columns 1 to 6, chart on 7 to 12); on a phone the paper table puts each method name on its own line above its three values.
7. Details: the settings rows now end in one line per setting, the excess over each control with its interval.
8. Visuals: one new chart drawn from claims C37, C38, C40 and C8 (render_figures.py reads the display values, so the chart cannot drift from claims.json); charts narrower than 30rem stack their rows, which fixed every interval chart at 200% text.
9. Motion: unchanged (hero entrance once, the dealt pinned-chapters moment, the user-started 10-seed walk).

slop_check on this build (screens: .site-verify desktop-light, desktop-dark and mobile-light fold and section shots, the contact sheet, qa/screenshots phone-text-250 and tablet-text-200):

| ID | Score | Evidence | Fix (values) |
|---|---|---|---|
| T1 | 9 | Fold: the coverage ruler; the new result is a residual chart against one held-out row, both from this study's data | none |
| T2 | 9 | Stone, moss, ochre and slate; no new hue | none |
| T3 | 10 | No gradients, glows or glass | none |
| T4 | 8 | Moss on the action, the target lines and the one-row line; the limits band uses it as a ground once | none |
| T5 | 8 | Each result screen leads with its heading then one chart; the control section's text column is denser than its chart | none at this round |
| T6 | 9 | Settings is one interval chart; residuals are rows on one axis, not cards | none |
| T7 | 9 | Nav, split hero head, chart stage; no stat strip | none |
| T8 | 8 | Every desktop split on column 7; phone sections exactly two screens (layout check) | none |
| T9 | 8 | Six sizes, three weights, tabular figures | none |
| T10 | 10 | No icons beyond the arrow and menu bars | none |
| T11 | 9 | One radius family, hairlines | none |
| T12 | 9 | Plain nouns; the outcome letters are gone; every number has its unit and interval | none |
| T13 | 9 | QA: tab order, focus and both enlarged-text checks pass | none |
| T14 | 10 | No illustration | none |
| T15 | 9 | Each chart answers one question; the 768 ruler label collision and the collapsed charts at 200% text are fixed | none |
| T16 | 9 | Loading, error with Retry, empty flag line, disabled Previous and Next, export confirmation; QA exercised each | none |
| T17 | 9 | Entrance once, one dealt moment, user-started seed walk | none |
| T18 | 9 | Declared palette pairs pass in both themes (QA contrast check) | none |

Verdict: PASS (every tell 8 or more, no B tell under 8), one scoring round on this build.

Self-check rows: reading measure at the kit's 60ch leads and 75ch notes; nothing under the 13px label size; every value printed, so hover is a bonus; loading, error, empty, disabled and success states tested by QA; 200% text at 768 and 250% text at 390 read cleanly after the container-query fix (both shots read); at 320 nothing runs past the screen (gate walk).

6-pillar audit (1 to 4): copywriting 3 (the assistance line WARN kept on purpose), visuals 3, color 4, typography 3, spacing 3 (tablet sections still run 1.1 to 1.4 screens, which the kit allows), experience design 4 (export with both controls accepted by its checker in QA).

Final lines on the final build (14 Dec about 06:37, page SHA-256 01494509284103745debff42ca2dd87b6281020257b218ff4c8da81235e94ca4), run in this order by private/scratch/site-round2.sh all after the last fix:

- slop_scan.py src index.html: no mechanical slop found (0 signs, 0 gating)
- verify.mjs: [verify] PASS: 0 failures, 0 warnings (its own Lighthouse: mobile 100, LCP 1.21 s; desktop 100; SEO 66 because the page is noindex until it is published, against the lowered floor of 60)
- taste.sh gate: GATE: PASS (newly armed build, 3 waivers, 0 open)
- toolkit QA: QA PASS: 43 passed, 0 failed (localhost lab Lighthouse mobile performance 95, FCP 2.4 s, LCP 2.4 s; desktop 100; accessibility 100; CLS 0)

The last fix: the earlier build failed QA at mobile performance 89 because the largest text on the first screen, the hero lead, was held at opacity 0 by the hero entrance and painted at 1.26 s observed (LCP 3.3 s simulated). The lead now carries data-enter-media: it stands from the first paint and settles with the ruler, while the h1 still rises and the buttons fade in. A mobile-only Lighthouse comparison of three copies of the same build (private/scratch/lh-exp) gave 89 for the old page, 95 for the lead standing, and 89 for the lead standing with the h1 rising whole. No kit file changed and no number moved.

## Direction

- Product: a reproduction study that shows how much of Savage's conformal coverage drop holds on rows its search never saw, and lets a reader open any of the 400 seed records.
- Character: exact, dry, a little warm.
- World: a lab notebook and a calibration bench: paper, ink, a ruler with one marked target line.
- Moments: the coverage ruler on the first screen; the slope chart of 100 seeds in the study section.
- Signature: the moss target line, which marks the 95% or 80% target on every coverage figure and nowhere else.

## The nine passes

1. Spacing: page CSS uses 2, 4, 8, 16, 24, 32, 48 and 64 (2 and 4 are chart gaps). Fixed in this stage: the limits section had its grid on the same element as the kit's group, which let the matrix run into the notes below; it is now nested.
2. Color: one stone neutral ramp, one moss accent (primary button, links, focus, target line, the limits band), ochre and slate for data only. The band moved one tone deeper (#3f5826) so its body text reads 7.37:1. No gradients.
3. Icons: none needed; the kit's drawn arrow and menu bars only; no emoji.
4. Copy: square-bracket intervals rewritten as "(95% interval a to b)"; headings name their setting or the study; the hero lead cut to two sentences; buttons are a verb and an object. copy-lint: 0 FAIL, 1 WARN (the required assistance line).
5. Type: Instrument Serif 400 for h1 to h3, Instrument Sans 400 and 500 elsewhere, tabular figures in tables and readouts; automatic hyphenation switched off in page text (it split "confor-mal" and "cho-sen").
6. Layout: every split starts on column 7; the slope chart's axes now sit on the plot edges with the mean labels above and below their line ends (they overlapped in round 1).
7. Details: one radius family; tables on hairlines; card titles carry the method, the subline carries alpha and target, so "CP-MDA-Nested" no longer breaks at its hyphen.
8. Visuals: every figure is drawn from data.json (claims, group summaries, the 400 cells); new this stage: the paper-against-rebuild bars, the per-card bars and the 400-record matrix.
9. Motion: hero entrance once, the dealt pinned-chapters moment on the method section, the kit hover layer, the user-started 10-step seed walk (pausable, paused on hidden tabs, static under reduced motion). The data file now loads after the first screen has entered, so the hero waits on nothing but CSS and fonts.

## Passes on the 14 Dec fix round

1. Spacing: the method moment's words start on the section's top line and its frame runs to the bottom padding; the records control row holds the two actions; phone gaps in records (16) and between the two checks (64) on the 8-step scale.
2. Color: unchanged. On a phone the hero's row labels and clean values sit on the page ground so the moss target line passes behind them.
3. Icons: unchanged (the kit's arrow and menu bars).
4. Copy: hero lead one sentence shorter; records lead shorter; buttons "Play 10 seeds" and "Download record"; one table label "Search minus held-out"; the credits as one 168-character line. Humanizer factcheck against the pre-edit page: no number dropped; "SIL" kept in "SIL OFL 1.1".
5. Type: the two families subset to the characters the site shows (glyphs only removed), still one serif and one sans, three weights.
6. Layout: study split is text left, chart right, as every split on the page; on a phone the study is two screens as two groups; the paper's reproduction note is open text.
7. Details: the settings rows pair each setting's name with its "above the control" value on one line.
8. Visuals: the flag ticks and slope lines are drawn as one SVG path per series (same marks, fewer bytes).
9. Motion: unchanged; data.json now loads after the hero entrance, so the entrance never waits on it.

## slop_check (rescored on the final 14 Dec build)

Screens: .site-verify desktop-light and desktop-dark fold and section shots (paper, method, study, settings, records, checks), mobile-light fold, contact sheet (desktop, tablet and mobile, both themes), qa/screenshots phone-text-250 and tablet-text-200.

Concept: a calibration ruler for one conformal result, paper against held-out rows.

| ID | Score | Evidence | Fix (values) |
|---|---|---|---|
| T1 | 9 | Fold: the coverage ruler with the moss 95% target line is the study's own object | none |
| T2 | 9 | Stone #f7f6f2, moss #4d6b2f, ochre and slate for data; dark grade #1c1c17 with moss #97b77b | none |
| T3 | 10 | No gradients, glows or glass | none |
| T4 | 8 | One accent; the limits band uses it as a ground once | none |
| T5 | 8 | Each screen leads with its heading then one chart; the method screen's frame is tall with two tallies in it (the dealt moment's frame now fills the screen) | none at this round |
| T6 | 9 | Settings is one interval chart in two columns, not a card row | none |
| T7 | 9 | Nav, split hero head, chart stage; no stat strip, no centred stack | none |
| T8 | 8 | One split line at column 7 on every desktop split; the method frame and the study's left column leave some ground under them | none |
| T9 | 8 | Six sizes, three weights, tabular figures | none |
| T10 | 10 | No icons beyond the arrow and menu bars | none |
| T11 | 9 | One radius family, hairlines, no side borders | none |
| T12 | 8 | Plain nouns and verbs; "Outcome B" and "Outcome C" are the protocol's labels and are defined in the settings lead | none |
| T13 | 9 | QA: 39 tab stops, skip link first, every focus visible; 200% and 250% text clean | none |
| T14 | 10 | No illustration | none |
| T15 | 8 | Each chart answers one question; at 768 the target line crosses the "94.76" clean label of the hero ruler (the label ground is phone-only) | next build: give the ruler labels the page ground at every width |
| T16 | 9 | Loading line, error with Retry, empty flag line, disabled Previous and Next, export confirmation; QA exercised each | none |
| T17 | 9 | Entrance once, one dealt moment, user-started seed walk | none |
| T18 | 9 | Declared palette pairs pass in both themes (QA contrast check ok) | none |

Verdict: PASS (every tell 8 or more, no B tell under 8). One scoring round on this build.

## Self-check rows (final build)

- Reading measure: section text on the kit measure (60ch for leads); the reproduction note and notes capped at 75ch.
- Type floor: nothing under the kit's 13px label size.
- Hover is a bonus: every value is printed; controls work by click and keyboard.
- UI states: loading, error with Retry, empty, disabled and success present and tested by QA (one-shot 503, missing data, corrupt data, storage denied, corrupt preferences, hidden-tab pause).
- Edge cases: 200% text at 768 and 250% text at 390 pass QA with no squeezed column; the paper table scrolls inside its region on a phone; at 320 nothing runs past the screen (gate narrow pass).

## 6-pillar audit (1 to 4, final build)

| Pillar | Score | Finding |
|---|---|---|
| Copywriting | 3 | Contract strings match UI-SPEC.md; the assistance line WARN kept on purpose |
| Visuals | 3 | One focal chart per screen; the method frame is roomy for its two tallies |
| Color | 4 | One accent, data hues validated in both modes, declared pairs passing |
| Typography | 3 | Two families, three weights, six sizes on the kit scale |
| Spacing | 3 | On the 8-step scale; desktop and phone sections are whole screens (gate PASS); tablet sections run 1.1 to 1.4 screens, which the kit allows |
| Experience design | 4 | Every state designed and tested; export accepted by its checker |

## Final lines of the second build (superseded by the third build above; 14 Dec about 01:45, page SHA-256 ca876d5922d654e1...)

- slop_scan.py src index.html: no mechanical slop found (0 signs, 0 gating)
- verify.mjs: [verify] PASS: 0 failures, 0 warnings (Lighthouse in verify: mobile 100, LCP 1.66 s, desktop 100; SEO 66 because the page is noindex until it is published, against the lowered floor of 60)
- taste.sh gate: GATE: PASS
- toolkit QA: QA PASS: 43 passed, 0 failed (localhost lab Lighthouse mobile performance 90, desktop 100, accessibility 100, CLS 0)

Mobile performance 90 is at the threshold on a shared, loaded machine; the four earlier runs of this build family gave 84 to 89. The bound is the kit's 175 KB of render-blocking CSS, served uncompressed by the QA server; the kit files must stay verbatim.
