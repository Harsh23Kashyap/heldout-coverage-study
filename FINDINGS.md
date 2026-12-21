# Findings

Paper: Zhu, Xu, Lorenzi, Glavic and Salimi, "Stress-Testing ML Pipelines with Adversarial Data Corruption" (Savage), PVLDB 18(11):4668-4681, 2025, arXiv 2506.01230. Section 5.3.2 and Tables 7 and 8 report that Savage's systematic missing values lower conformal coverage on the 442-row Diabetes data at a 30% budget. One example is Split CP at alpha 0.05, which falls from 96.2 ± 1.1 to 91.7 ± 2.1 percent over 5 seeds. Section 5.3.2 names the cause: CP-MDA-Nested assumes that missingness is independent of the label, and Savage's patterns condition on the label.

The question: Savage searches for the corruption that gives the lowest coverage. How much of that drop holds on clean rows the search never saw? And how much of what holds also appears when random missing values get the same number of looks? The paper does not say whether its reported coverage was scored on the rows the search used. Our inference is that it was, and we put that question to the authors.

Setting: both conformal methods are reimplemented here, because the released repository has no conformal code. The Savage search itself is the released code, run verbatim at commit 1f787dd5. The study uses one dataset (scikit-learn Diabetes, 442 rows) and one budget (30% of training rows, 66 rows). Base models are linear. Missing values go into training and calibration rows only. Each seed splits the data into 221 training rows, 110 search rows (where Savage minimises coverage) and 111 held-out rows. The protocol was locally hash-sealed on 2026-12-09 at 01:26:41 +0530, before any evaluation seed ran. The cohort is seeds 100 to 199, with 2 methods and 2 alphas, for 400 cells. Intervals are 95% percentile bootstraps over seeds with 10,000 resamples. They are conditional on the one fixed 442-row dataset: they cover variation over splits and searches, not over new datasets, and the bootstrap over seeds mixes the two. Coverage is in percent and drops are in coverage points. Savage's selected corruption blanks on average 20.82% [19.07, 22.48] of the 221 training rows for Split CP at alpha 0.05.

## New result: a column-matched random control

AMENDMENT-3.md was sealed at 02:29:33 on 14 Dec, before this control was computed on any cohort cell. For each stored cell, the control uses Savage's own selected column, Savage's missing count and Savage's number of looks (K). It blanks uniformly random training rows in that column, keeps the draw with the lowest search-row coverage and scores that draw on the 111 held-out rows. Only the row pattern differs from Savage's corruption. That row pattern depends on Y and on the other columns, and Section 5.3.2 names it as the cause. The residual is Savage's held-out drop minus this control's held-out drop. The seed interval resamples seeds. The crossed interval also resamples the 442 dataset rows, which adds test-row sampling variance. The reading was fixed before the run. If both intervals sit above 0, that is held-out, control-matched support for the Section 5.3.2 takeaway. If both sit below 0, the control lowers coverage more than Savage does. Anything else is not separable from 0, and the authors would need this baseline beside their table.

Split CP at alpha 0.05, 100 of 100 seeds, 400 of 400 cells reproduced on 5 of 5 stored fields:

- Residual: 0.59 points, seed interval [0.15, 1.04], crossed interval [-0.02, 1.22]. Sealed reading: not separable from 0.
- Order-statistic rescore of the same draws: 0.51 points, seed [0.09, 0.95], crossed [-0.06, 1.13]. Sealed reading: not separable from 0.
- Column-matched control held-out drop: 1.95 [1.58, 2.32], against Savage's 2.53. (The amendment's own resampling gives Savage's held-out drop as 2.53 [2.08, 3.00]; the sealed summary gives [2.07, 3.00]. The two analyses draw their resamples in a different order.)
- The uniform-column control minus the column-matched control, held-out: -0.10 [-0.44, 0.25]. In this group, matching the column hardly moves the control.

At this scale the part of Savage's held-out drop that a random-row control with Savage's column, missing count and looks does not reach is between about 0 and 1.2 points. One held-out row is worth 0.90 points (1 of 111). The takeaway may still hold. On these row counts it cannot yet be told apart from a best-of-K random search, which is why this baseline belongs beside the paper's table.

End to end under the order statistic (AMENDMENT-4.md, sealed at 02:34:34 on 14 Dec; fresh seeds 200 to 299, 100 of 100 cells). Savage's search, the uniform control and the column-matched control all choose under the ceil((1 - alpha)(n + 1))-th smallest calibration score. The column-matched residual is 0.48 [0.07, 0.88], on the seed interval only, since this run keeps no per-row hits. AMENDMENT-4 reads the seed interval only, and under that reading the residual is above 0. On the cohort, though, it was the crossed interval that brought the lower end below 0, so the two results are reported side by side and neither is preferred. Because these seeds differ from seeds 100 to 199, no quantile effect is read from the difference.

The three exploratory groups get intervals and no reading:

| Method, alpha | Residual | Seed interval | Crossed interval | Column-matched control held-out drop |
|---|---|---|---|---|
| Split CP, 0.2 | 1.32 | [0.68, 1.98] | [0.41, 2.32] | 3.17 [2.65, 3.68] |
| CP-MDA-Nested, 0.05 | 0.56 | [0.05, 1.07] | [-0.23, 1.35] | 2.15 [1.68, 2.65] |
| CP-MDA-Nested, 0.2 | 1.55 | [0.78, 2.34] | [0.22, 2.87] | 3.47 [2.77, 4.18] |

## Primary result: three separate estimates

Split CP at alpha 0.05, 100 of 100 seeds. The sealed rule is kept as history (see Errata), and the three estimates are reported separately:

- Optimism (in-sample drop minus held-out drop, per seed): 1.41 points [0.93, 1.90] with numpy's linear-interpolation quantile. Rescored under the order statistic, it is 0.91 [0.43, 1.36]. The sealed target was a lower end above 0, and both meet it. The optimism grows with how few rows score each candidate (110 search rows) and with how many candidates are compared (611.25 looks per seed on average).
- Held-out drop (the same corrupted training rows, scored on the 111 untouched rows): 2.53 points [2.07, 3.00]. Under the order-statistic rescore it is 2.58 [2.12, 3.04].
- Excess over this random-column, random-row best-of-K control: 0.68 points [0.24, 1.13]. This excess was not computed under the order-statistic rescore.
- In-sample drop (clean minus Savage coverage on the 110 search rows): 3.95 points [3.57, 4.33].
- Held-out coverage: 94.76 [94.14, 95.33] clean and 92.23 [91.54, 92.87] under the Savage corruption.

End to end under the order statistic on fresh seeds 200 to 299 (AMENDMENT-4.md): optimism 1.21 [0.66, 1.72], held-out drop 2.83 [2.31, 3.38], excess over the uniform control 0.76 [0.32, 1.22], in-sample drop 4.04 [3.62, 4.48], clean held-out coverage 95.53 [95.02, 96.02].

The 0.68 contrast mixes column choice with the row pattern, so it does not measure the systematic-missingness component. The column-matched residual above is the control for that. Before the run, the protocol expected a 95% half-width near 0.52 points at 100 seeds.

## The random-column control beside it

The sealed control is a same-look random search. In each cell it draws as many random corruptions as Savage evaluated (611.25 per seed on average in this group). Each draw blanks the same number of training rows as Savage's selected corruption, in one uniformly chosen column. The control keeps its lowest-coverage draw on the search rows and scores it on the held-out rows.

- Control in-sample drop: 3.21 points [2.86, 3.58].
- Control held-out drop: 1.85 points [1.50, 2.21].
- Control held-out coverage: 92.91 [92.21, 93.58].

One possible reason the random control loses coverage on held-out rows at all: Split CP gives every test row the same interval half-width, so a draw that lowers the calibration quantile lowers coverage on any rows. This explanation was not tested.

## The other three groups (exploratory)

PROTOCOL.md applies the outcome rule to the primary group only, so these groups carry no outcome letter. The paper's values are 5-seed means from Tables 7 and 8, and the paper drop is our subtraction of its two means. Our values are means over 100 seeds with 95% intervals. The in-sample drop is the fidelity row, drop against drop.

| Method, alpha | Paper clean to corrupted | Paper drop | Ours, search rows | In-sample drop | Held-out drop | Optimism | Random-column control held-out drop | Excess over that control |
|---|---|---|---|---|---|---|---|---|
| Split CP, 0.05 (primary) | 96.2 to 91.7 | 4.5 | 95.41 to 91.46 | 3.95 [3.57, 4.33] | 2.53 [2.07, 3.00] | 1.41 [0.93, 1.90] | 1.85 [1.50, 2.21] | 0.68 [0.24, 1.13] |
| Split CP, 0.2 | 80 to 70.8 | 9.2 | 80.66 to 74.11 | 6.55 [5.93, 7.20] | 4.50 [3.83, 5.18] | 2.06 [1.41, 2.71] | 3.14 [2.68, 3.60] | 1.35 [0.62, 2.09] |
| CP-MDA-Nested, 0.05 | 95 to 89 | 6.0 | 95.10 to 89.65 | 5.45 [5.02, 5.92] | 2.71 [2.16, 3.26] | 2.74 [2.22, 3.27] | 2.22 [1.74, 2.70] | 0.50 [-0.03, 1.00] |
| CP-MDA-Nested, 0.2 | 81.6 to 73.5 | 8.1 | 80.14 to 70.95 | 9.19 [8.54, 9.86] | 5.02 [4.17, 5.84] | 4.17 [3.38, 4.94] | 2.92 [2.23, 3.65] | 2.10 [1.41, 2.82] |

The rebuild's drop is smaller than the paper's in three groups and larger in one. The 5-seed paper means carry their own spread, which the fidelity check covered on levels (12 of 12 rows within a two-sample band) and never on drops.

The missing rate of Savage's selected corruption, as a share of the 221 training rows: 20.82% [19.07, 22.48] (Split CP, 0.05), 20.05% [18.40, 21.60] (Split CP, 0.2), 15.40% [13.51, 17.29] (CP-MDA-Nested, 0.05) and 17.57% [15.85, 19.29] (CP-MDA-Nested, 0.2).

For CP-MDA-Nested at alpha 0.05, the held-out coverage is 92.14 [91.48, 92.81] under the Savage corruption against 94.86 [94.23, 95.45] clean. Its excess over the random-column control, 0.50 [-0.03, 1.00], has an interval that includes 0.

## Reproduction of the paper

- Released-output replay: the released example notebook (Adult data, a 10% budget, an AUC search and an EOD search) reproduces all 8 of the values it saves, exactly. These include clean AUC 0.8248880584260958 and worst-case AUC 0.6849320375075483 for the pattern (hours, relationship, Y). The environment was Python 3.9.6, numpy 1.23.4, pandas 1.5.0, scikit-learn 1.3.0 and optuna 4.0.0. The notebook does not record its optuna version, so 4.0.0 is a guess that happened to match. This replay covers the Adult notebook. It does not cover the Diabetes conformal tables, which are a reconstruction.
- Paper scale: on 5 development seeds (0 to 4, kept out of the cohort), the rebuilt pipelines fall within a two-sample 95% band of the paper's coverage levels on 12 of 12 rows of Tables 7 and 8. Split CP at alpha 0.05 gave 95.27 clean and 91.82 corrupted, against the paper's 96.2 and 91.7. On the 100 cohort seeds, the search-row values are 95.41 and 91.46.

## Secondary measures

Noise redraw. Savage's search scores each candidate with one random draw (seed 42) of which matching rows go missing. Re-injecting the selected pattern with 10 fresh draws gives a held-out drop of 2.30 [1.85, 2.79] for Split CP at alpha 0.05, against 2.53 with Savage's own draw. The difference between the two was not given its own interval.

Label-free flag. The flag is the 5-fold cross-validated AUC of a logistic regression that predicts, without the label, which rows are missing in the corrupted column from the other 9 columns. Chance is an AUC of 0.5. For Split CP at alpha 0.05 the flag averages 0.723 [0.704, 0.741] on Savage corruptions and 0.495 [0.480, 0.510] on the control, over 99 seeds (seed 111 had 1 missing row, too few for the flag). It scores below 0.6 on 10 of 99 Savage corruptions (Clopper-Pearson 95% interval 5.0% to 17.8%) and on 91 of 99 control corruptions. The other groups have similar Savage means: 0.718 (Split CP, 0.2), 0.695 (CP-MDA-Nested, 0.05) and 0.721 (CP-MDA-Nested, 0.2).

Flag against drop (AMENDMENT-3.md, secondary). Across 99 seeds of Split CP at alpha 0.05, the Spearman correlation between the flag AUC and the held-out drop is 0.09 [-0.09, 0.27], where chance is 0. Against the in-sample drop it is 0.20 [0.004, 0.40]. The flag detects that missingness depends on the other columns, but in this data its value does not track how much held-out coverage a seed loses. The random control loses 1.85 held-out points while its flag sits at chance.

Clean row-set gap (post-hoc negative control, not sealed; scripts/clean_gap.py). The search rows and the held-out rows are exchangeable, so clean coverage on the two should agree in expectation. For Split CP at alpha 0.05, clean search-row coverage minus clean held-out coverage is 0.65 [0.05, 1.24] over 100 seeds (95.41 against 94.76). The same gap under Savage's corruption (held-out minus search rows) is 0.76 [0.05, 1.45]. The optimism of 1.41 is the sum of the two, so about half of it is a gap that clean coverage shows too. This may be chance at 100 seeds, and no split property behind it was found. The column-matched residual is a held-out contrast, so the clean term cancels out of it. For the other groups the clean gap is 0.92 [-0.16, 1.99] (Split CP, 0.2), 0.24 [-0.35, 0.83] (CP-MDA-Nested, 0.05) and 0.86 [-0.24, 1.94] (CP-MDA-Nested, 0.2).

Quantile definition. The pipelines take numpy.quantile with linear interpolation at level (1 - alpha)(1 + 1/n). The finite-sample conformal guarantee holds for the ceil((1 - alpha)(n + 1))-th smallest score. Rescoring the same selected corruptions with that order statistic raises clean held-out coverage for Split CP at alpha 0.05 from 94.76 to 95.32. The two quantiles differ in 57 of 100 primary cells. At alpha 0.2 the rescored optimism is 1.94 [1.29, 2.60].

## Errata for sealed sentences

Sealed files are never edited. These corrections apply to them:

- PROTOCOL.md, Outcome rule: rules B and C overlap. For the primary group, the excess of 0.68 [0.24, 1.13] meets B (lower ends above 0) and also C (excess upper end below 1.5). Under the order-statistic rescore, the optimism [0.43, 1.36] would also meet A. The stored letter B comes from the order of checks in analyze.classify. The rule is kept as sealed history, and the findings report the three estimates instead of a letter. The gloss of C ("the drop is mostly selection") does not follow from its own condition.
- AMENDMENT-2.md, title "stopped by a machine restart": the laptop restarted at 06:11:30, before that run started at 06:21:50. The run stopped when the session that launched it was stopped, which is what the amendment's own body says.
- AMENDMENT-4.md, "Written 2026-12-14 at 02:41": the seal in results/freeze-amendment-4.json is 02:34:34, and the run started at 02:34:43. The seal time is the correct one.
- results/colmatch-run1-summary.json, residual_reading: "the column-matched random control reaches Savage's held-out drop at this scale" overstates the sealed reading, which is "not separable from 0". The "above 0" strings stored for the three exploratory groups are computed labels, and AMENDMENT-3.md gives them no reading.

The earlier version of this file said "the part specific to systematic missing values is 0.68 points" and "the sealed outcome rule gives B: part of the drop is real". Both sentences are withdrawn for the reasons above.

## What failed

- The first evaluation run stopped at 233 of 400 cells when the shared disk filled (AMENDMENT-1.md). The second stopped at 6 of 400 cells when its launching session was stopped (AMENDMENT-2.md, with the erratum above). Both runs are kept and not analysed. All 239 of their finished cells equal the primary run on every field except timing.
- One analysis attempt waited about 36 minutes for a shared compute slot and was stopped before it started. The analysis then ran directly with the same command.
- Two notebook replay attempts failed before the exact one. One was stopped for BLAS thread oversubscription, and one hit a JSON type error after printing the same values.
- The released repository has no conformal prediction code and no Diabetes loader, and the imputer branch of its pipelines.py raises NameError (X_tr_s is never assigned). The conformal pipelines here are rebuilt from the paper and from the MIT reference code of Zaffran et al. (ICML 2023, commit e1ff0c83). Nothing in the released files was patched.

## Limits

- Setup differences from the paper: the paper does not state its test-set size, base regressor or calibration source. The choices here (110 search rows, linear models, calibration rows drawn from the corrupted training rows) were fixed before any run. The optimism depends on how many rows score each candidate and on how many candidates are compared, so a larger test set in the paper's own setup would leave less room for it. These numbers describe this setup, not the paper's unstated one.
- All intervals are conditional on the one 442-row dataset. The seed bootstrap mixes split variance with search variance. The crossed interval adds test-row sampling but still holds the training-side refits fixed.
- The study covers one dataset, one budget and missing values only. The Diabetes source is inferred from its shape (442 by 10), since the paper does not name it.
- The column-matched residual for the primary group, 0.59 points, is smaller than one held-out row per seed (0.90 points).
- CP-MDA-Nested is a reimplementation of the reference code's calibrate_masking_predict_intervals with exact=False. It is not the authors' own code, which is unreleased, so whether their code uses the same quantile is unknown.
- Coverage is marginal over held-out rows and averaged over seeds. Under numpy's quantile, the upper end of the clean Split CP held-out interval at alpha 0.05 is 95.33.

## Checks on these numbers

- Second implementation, sealed cohort: validate/recompute.py, which imports none of the study code, rescored the recorded patterns from the data. It recomputed 2800 of 2800 per-cell values on all 400 cells, and the random-column control on 400 of 400 cells. The record passed 24 of 24 checks and rejected 15 of 15 planted corruptions (results/extension-validation-fullcontrol.json). It does not rerun the Savage search or check the design. The first record (results/extension-validation.json, control on 45 of 400 cells) is kept unchanged.
- Second implementation, AMENDMENT-3 and AMENDMENT-4: the record passed 18 of 18 checks and rejected 23 of 23 planted corruptions (results/amendment-3-4-validation.json). The recomputed primary residual is 0.5856 points, seed [0.1532, 1.0360], crossed [-0.0174, 1.2235].
- Clean rerun of the sealed cohort in a fresh environment built from the sealed lockfile: 10,000 of 10,000 cell values equal, and the summary, secondary and flag outputs equal on every field. A clean rerun of AMENDMENT-3 and AMENDMENT-4 in another fresh environment found 0 differences over 297,000 plus 4,208 cell values and 1,897 summary values (results/rerun-amendments.json). A clean rerun uses the same code and seeds. It shows that the numbers are deterministic in a fresh environment. It is not independent confirmation.

## Unrun

- Split CP at alpha 0.2 end to end under the order statistic: `cd toolkit && PRT_HEAVY_GB=2 python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/src/run_os.py <pkg>/results/os-run2-a0.2 --alphas 0.2 --workers 6`.
- The excess over the random-column control under the order-statistic rescore of seeds 100 to 199. No script exists yet.
- A split check behind the clean row-set gap of 0.65 points. No script exists yet.
- An arm that also corrupts the test rows, a calibration-source ablation (clean calibration rows), an MCAR to MNAR dose-response and a budget curve. These are proposed in IDEAS.md and have no code.
- The paper's other datasets, budgets and cleaners, including HMDA at 3.2 million rows.
