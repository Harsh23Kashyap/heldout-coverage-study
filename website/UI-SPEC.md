# UI design contract: Savage coverage study site

## Audience and job

Reader: a data-management researcher who knows conformal prediction and the Savage paper. Job of the page: show what the paper measured, what was rebuilt, what happens on rows the search never saw, and let the reader open any of the 400 seed records and download one with its provenance. Main action: "Compare seed records".

## The deal and what was kept

- Kind tech, page type product (taste GUIDE section 1). Dealt hero: `product` (one object on a stage under a head row). Kept: the object on the stage is the study's own coverage ruler, drawn from results, not a photograph.
- Dealt palette `white-mint-tiles` (white ground, mint #a1ffcb accent). Not kept: mint on white is 1.2:1, so it cannot carry links, focus rings or chart marks, and the owner's calm, earthy palette wins on a free axis. Replaced through `start.mjs brand` with the moss palette below.
- Dealt type `instrument-serif` (Instrument Serif headings, Instrument Sans text). Kept, self-hosted through @fontsource (OFL 1.1).
- Dealt moment `pinned-chapters`. Kept, on the method section: three steps of the search, each with a drawn window from seed 102.
- Dealt parts: nav-cards (re-dealt to nav-centre: the panel needs photographs this study does not have), footer-columns, close-type, brand-band (the study section on the brand ground), buttons solid, mark wordmark.

## Token plan

Color (light / dark):
- paper `#f7f6f2` / `#1c1c17` (ground)
- ink `#26261f` / `#f2f1ea` (text, hairlines at 14%)
- muted `#5d5c52` / `#a8a79c` (labels, axis text)
- moss `#4d6b2f` / `#97b77b` (the one accent: primary button, links, focus, the 95% target line)
- ochre `#a3600a` / `#b98430` (data: Savage corruption marks)
- slate `#2f6aa8` / `#4a83bf` (data: random-missingness control marks)
- surface `#ecebe4` / `#26261f` (stage and panels)

Type: Instrument Serif 400 for h1 and h2 only; Instrument Sans 400 and 500 for everything else, tabular figures in tables and readouts. Two families, three weights in use at most (400 serif, 400 and 500 sans).

Layout concept: a stack of screens on one 12-column wrap; every figure starts on the left line; the paper half comes before our half, and the application sits after the study so a reader has the method before the records.

```
| nav: name ............ Paper  Method  Study  Records ...... [Compare seed records] |
| H1 (cols 1-7, 2 lines)                      | lead (cols 9-12)  [buttons]         |
| STAGE: coverage ruler across the wrap                                            |
|   88 ......... 92 ....... 95 (target) ....... 98                                 |
|   Paper, Table 7      o-------------------o                                      |
|   Held-out, Savage        o--------o                                             |
|   Held-out, random         o------o                                              |
| saved example: seed 102 line                                                     |
```

Alignment: everything left-aligned on the wrap's left line; the split line is column 7 (x 732 at 1440) on every split.

Signature: the coverage ruler. A horizontal coverage axis with the 1 - alpha target drawn as one moss line, and each condition a dumbbell from clean to corrupted coverage with 95% interval whiskers. It comes from Table 7 and from results/eval-run1c-summary.json, and it returns in the study section (search rows against held-out rows) and in the record explorer (the chosen seed's own dumbbell beside its group's).

## Critique against the defaults, and the revision

- Cream ground plus serif plus terracotta (AI look 1): the first plan had `#f4f1ea` and a clay accent. Revised to a cooler stone `#f7f6f2` and a moss accent, with ochre used only as a data colour.
- SaaS-card kit (look 4): the first plan had three stat cards under the hero. Cut: the numbers live on the ruler, as labelled marks, and the record explorer is one working panel, not a card row.
- Template chrome (look 5): no eyebrows, no tracked capitals, no arrow on every link; numbered markers only on the three method steps, which are a real sequence.
- Big-number hero: rejected. The first screen leads with the question and the paper's result on the ruler, as plan 5.8 asks for a sensitive finding; the share of the drop that comes from selection sits in the study section.
- Broadsheet (look 3): avoided by keeping the 12-column card radius `soft` and one surface tone, not hairline columns.

## Two first-screen directions

- A (dealt): product hero, head row over the full-width coverage ruler.
- B (own concept from the paper's object): split hero, h1 left and a 110-row coverage ledger right for seed 102 (one square per search row, covered or not, clean against Savage).
Both were rendered at 1440 x 900 on 9 Dec (design/directions/a-fold.png and b-fold.png; B came from build/direction_b.py, a throwaway copy of the built page with only the hero swapped). Kept: A. Reason: A puts the paper's Table 7 drop and our held-out result on one coverage axis against the 95% target, so the first screen states the question and what the paper showed; B shows one seed's 110 and 111 squares, which say nothing about the 100-seed result or the paper, breaks the h1 as "held- / out", and leaves a third of its panel empty.

## Spacing

Only 8, 16, 24, 32, 48, 64, 96 in page CSS (the kit's own rhythm tokens keep its 4 and 12 steps inside its files). Heading to content 48px; card gap 24px; panel padding 24px.

## Typography

| Role | Size 1440 / 390 | Weight | Line height |
|---|---|---|---|
| Display h1 | kit `--t-h1` 72 / 40 | 400 serif | 1.02 |
| h2 | kit `--t-h2` 48 / 30 | 400 serif | 1.1 |
| h3, readout title | 20 / 18 | 500 sans | 1.3 |
| Body | 16 / 16 | 400 sans | 1.6 |
| Label, axis | 13 | 500 sans | 1.3 |

## Color roles (60/30/10)

| Role | Light | Dark | Usage |
|---|---|---|---|
| Dominant | `#f7f6f2` | `#1c1c17` | page ground |
| Secondary | `#ecebe4` | `#26261f` | stage, record panel |
| Accent | `#4d6b2f` | `#97b77b` | primary button, links, focus ring, target line only |
| On-accent | `#f7f6f2` | `#1c1c17` | button label (5.6:1 light) |
| Muted fg | `#5d5c52` | `#a8a79c` | labels, axis text |
| Ring | `#4d6b2f` | `#97b77b` | focus, 3:1 or more on both grounds |
| Data A | `#a3600a` | `#b98430` | Savage marks (validated with the dataviz validator, both modes) |
| Data B | `#2f6aa8` | `#4a83bf` | random-control marks |

Contrast pairs are declared in website/palette.json and checked by `prt contrast`.

## Copywriting contract

| Element | Copy |
|---|---|
| Primary action | Compare seed records |
| Secondary action | Read the method |
| Export | Download record |
| Loading | Loading the 400 seed records |
| Error | The seed records did not load. Check the connection and try again. [Retry] |
| Empty (no flag value) | No flag value for this seed: fewer than 5 rows went missing. |
| Export done | Saved {file}. Check it with tools/check_export.py. |

Voice: technical-dry. "We" for the work, the method is the subject in method lines; 8 to 16 word sentences, one longer one where a mechanism needs it; no humour.

## UI states

- Data: loading (`aria-busy` on the status line, the record panel and charts hold their size), error with Retry, success.
- Record explorer: method and alpha segmented controls (APG radio pattern, kit `navigation/segmented-control`), seed select (native select), previous and next seed buttons (disabled at 100 and 199), a seed with no flag value shows the empty line above.
- Export: one button; disabled until data loads; the status line confirms the file name.
- Preferences (last method, alpha, seed) in localStorage under `savage-coverage-prefs`, read and written in try/catch.
- Motion: the hero enters once (kit `data-enter`); the moment pins only from 1024 wide and rests under reduced motion; the ruler draws its dumbbells once on a user click of "Replay the drop", finite (3 steps), pausable, paused on hidden tabs, static under reduced motion.

## References used and the decision each informed

1. The taste deal (hero-product, pinned-chapters): the stage-under-head-row first screen and the three-step method section.
2. PVLDB 2025 Table 7: the ruler's rows are its rows (method, alpha, clean and corrupted coverage with spread).
3. Zaffran et al. 2023 coverage figures (reference code repository): coverage shown against the 1 - alpha line, not as bars from zero.
4. The /ui kit segmented control: the method and alpha switches use its radio pattern and keyboard rules.
5. The dataviz skill marks spec: 2px lines, 8px end dots with a surface ring, a legend for two or more series, text in text tokens, never the series colour.

## Page plan of the second build (13 Dec)

The first build closed at GATE: OPEN 12. Most open items were on the phone: two sections ran to about three and four screens there, and three sections were text with a small chart. The page plan was changed rather than waived:

| Screen | Section | One idea | Picture |
|---|---|---|---|
| 1 | hero | the question and the paper's Table 7 drop on the coverage ruler | coverage ruler |
| 2 | paper | what the paper did and how close the rebuild came | paper against rebuild bars, Tables 7 and 8 |
| 3 to 4 | method | the three steps on seed 102 (dealt pinned-chapters moment) | drawn windows |
| 5 | study | Split CP at alpha 0.05: search rows against untouched rows | 100-seed slope chart |
| 6 | settings | all four settings on one axis | one interval chart, two columns of two settings |
| 7 | records | the application: pick a seed, read it, export it | record window, 100-seed strip of the open setting, group table |
| 8 | checks | flag, quantile definition and noise redraw | per-seed flag ticks with the chance line; interval chart of the two checks |
| 9 | limits (brand band) | scope, validation, evidence labels, unrun work | 400-record matrix |
| 10 | close and footer | the action again; credits in one footer line | none |

- The four settings cards became one interval chart (dataviz: one shared axis makes the settings comparable at a glance, four cards with their own bar scales did not).
- The record explorer gained a 100-seed strip of held-out rows lost, the open seed in ink, so a reader sees where the open seed sits in its setting; Previous and Next move the mark one bar.
- Licence credits moved from a limits note into one footer line (house rule 1).
- Phones: sections whose stacked content runs past one and a half screens take exactly two (`--hm: 2`).
- Accent re-claimed in the design registry on 13 Dec (unchanged moss #4d6b2f, CIEDE2000 16.1 from the nearest entry in the current window; the first claim had been checked against an older window).

## Fix round on the second build (14 Dec)

Gate round 1 of the second build left 12 FAILs; these changes answer them without a new page plan:

- Study: text in columns 1 to 6 and the slope chart in 7 to 12, the kit's split order (text left, visual right). On a phone the section is two screens as two groups (`.g2m`): the heading and the two findings, then the slope chart, which grows to fill its screen.
- Settings: each setting's name and its "above the control" line share one row; the chart's unit sits on the key row; the section fits one screen at 1440.
- Records: Play 10 seeds and Download record moved into the control row (they ran 36px past the screen at 1440); the group line sits in the record card; the strip is 64px tall; on a phone Method and Alpha share a row.
- Method moment, live: its words start on the section's top line and its frame runs to the bottom padding, so the screens before and after it keep one gap.
- Paper: the reproduction note is open text under the table (the disclosure is gone; Chrome measured its closed paragraph as content past the section); on a phone the table rows hold one line and scroll inside their region.
- Hero on a phone: one sentence shorter lead, the key under the ruler so the target label has its own space, and the row labels and clean values on the page ground so the target line passes behind them.
- Footer: the credits are one line of 168 characters.
- Performance: data.json (237 KB) is fetched once the hero entrance has finished (or when the records come within a screen, or 2.5 s after load), so it is never requested while the first screen paints; the flag chart draws its 198 ticks as one SVG path per row and the matrix uses 400 bare cells, which took the built index.html from 68.6 KB to 48.6 KB (with the slope path and the font preloads). The kit stylesheets ship verbatim (a trimmed copy failed the gate's kit-edited check).

## Fix round 1 of the findings (14 Dec, third build): contract before markup

The findings were rewritten (claims C37 to C48 added; C7 and C14 to C17 lost their outcome letters). The page must show the column-matched result first among our results, no outcome letters and no "specific to systematic missing values". The token plan, type, deal and moment stay; this section is the contract for what changes.

Token plan check: no new colour. The column-matched control is a random control, so it keeps slate (`--random`) and is told apart by a hollow mark (a 2px slate ring on the page ground), never a sixth hue. The residual chart (Savage minus a control) is a difference, drawn in ink with a dashed zero line and a dotted line at 0.90 points (one held-out row of 111), both from claims C8 and C37.

Page plan (screen at 1440 x 900, one idea each):

| Screen | Section | One idea | Picture |
|---|---|---|---|
| 1 | hero | the question and the paper's Table 7 drop (unchanged) | coverage ruler |
| 2 | paper | what the paper did; levels and now drops against the rebuild | paper against rebuild bars, Tables 7 and 8 with a drop column |
| 3 to 4 | method | the three steps on seed 102 (dealt pinned-chapters moment) | drawn windows |
| 5 | control (new, leads the results) | Split CP at alpha 0.05: Savage minus a control with Savage's own column, missing count and looks | residual interval chart: 5 rows, zero line, one-row line |
| 6 | study | Split CP at alpha 0.05: three separate estimates (search rows, untouched rows, selection) and the random-column excess | 100-seed slope chart |
| 7 | settings | all four settings, the primary named, the other three exploratory, no letters | one interval chart |
| 8 | records | the application, now with the column-matched control in each record | record window, strip, group table |
| 9 | checks | flag with its drop association; quantile rescore and the end-to-end run | flag ticks; interval chart |
| 10 | limits | scope, conditional intervals, both second implementations, determinism of the reruns, unrun work | 400-record matrix |

```
| #control  h2 (cols 1-12): Split CP at alpha 0.05: Savage against a column-matched random control |
| text (cols 1-6)                          | residual chart (cols 7-12)                         |
|  what the control keeps the same         |  key: interval . zero . one held-out row           |
|  h3 the residual and the sealed reading  |  -0.5 ...... 0 ...... 0.5 ... 0.90 ... 1.5          |
|  h3 under the order statistic            |  linear, seeds          |   [----o----]             |
|                                          |  linear, seeds and rows |  [-----o-----]            |
|                                          |  order stat., seeds     |   [---o---]               |
|                                          |  order stat., seeds+rows|  [----o----]              |
|                                          |  end to end, 200 to 299 |   [---o---]               |
```

Alignment: the same split as the study section (text left on columns 1 to 6, chart right on 7 to 12, both on the wrap lines); on a phone two screens as two groups, words then chart.

Signature element: unchanged (the coverage ruler drawn from results). The new chart is the second object from this study's own data: the residual's five intervals against one row's worth of coverage, which is the scale question the email asks.

Critique of the change against the defaults and the five AI-default looks: a new result is tempting to put in the hero as a big number; that is the "giant stat" default and it would headline the sensitive finding, so the hero stays the paper's question. A card per interval would be the "three equal cards" look; one shared axis is the honest comparison. A green or red verdict colour on the residual would turn a sealed reading into a traffic light; the reading is stated in words under a heading that names the setting. Revised: no verdict colour, no stat tile, one axis.

Copy rules for this round: every heading names its own setting (method, alpha, seeds); "excess over this random-column, random-row best-of-K control" for the 0.68; the 'same test rows' premise as an inference with the question to the authors; every interval described as conditional on the one 442-row dataset once on the page (limits) and in the control section; clean reruns described as determinism.

Also fixed in this build: at 768 the hero ruler's target line crossed the "94.76" clean label; the value labels now sit on the page ground at every width.

Changes made during the rounds of this build (from the checks, not new direction): the paper table stacks each method name above its three values on a phone; the reproduction facts list folded into its paragraph; record table without its heading and the optimism row (the study section states it); interval charts stack their rows when narrower than 30rem (200% text on a tablet had collapsed them); data.json carries the column-matched control as an integer count of covered held-out rows and no claim texts (270 KB to 249 KB; the explorer needs only ids and display values); the built page drops its source indentation (built index.html 54.2 KB to about 52 KB), for mobile Lighthouse, which sat at 89. Dropping the charts' role=img and aria-labels was tried and reverted: the gate then no longer counted them as visuals (no-visual) and read their dots as text off the grid.

### Last change of the third build (14 Dec, after QA)

- Hero entrance: the lead stands from the first paint and settles with the ruler (data-enter-media on the lead); the h1 still rises out of its word masks and the buttons fade in. The lead is the largest paint on a phone, and held at opacity 0 it held mobile Lighthouse at 89 (LCP 3.3 s simulated); standing, it gives 95 (LCP 2.4 s). Nothing else on the page changed.
