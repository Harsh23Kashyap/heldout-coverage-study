# Claims

Every sentence and number meant for the site or the email, with its evidence label and evidence files. Labels follow the package evidence vocabulary. Bracketed ranges are 95% intervals, conditional on the one 442-row dataset.

## C1

For Split CP at alpha 0.05, choosing the corruption on the same rows that are then scored adds 1.41 coverage points [0.93, 1.90] to Savage's drop with numpy's quantile, and 0.91 [0.43, 1.36] when the same corruptions are rescored with the order statistic (optimism, 100 of 100 seeds, 95% bootstrap over seeds with 10,000 resamples, conditional on the one 442-row dataset).

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/optimism`, `results/extension-validation-fullcontrol.json#/observations/quantile_definition/split_cp|0.05/optimism_order_statistic`, `results/extension-validation-fullcontrol.json#/recomputed/primary_endpoint`, `results/rerun.json#/primary_optimism`

## C2

The in-sample drop on the 110 search rows is 3.95 points [3.57, 4.33]; scored on the 111 untouched held-out rows, the same corruption drops coverage by 2.53 points [2.07, 3.00]. So 2.53 of the 3.95 points hold.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/drop_in`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/drop_hold`, `results/extension-validation.json#/recomputed/groups/split_cp|0.05`

## C3

Held-out coverage for Split CP at alpha 0.05 is 94.76% [94.14, 95.33] clean and 92.23% [91.54, 92.87] under the Savage corruption.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/clean_holdout`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/savage_holdout`

## C4

1.41 plus 2.53 is 3.94; the 0.01 gap to 3.95 is rounding.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/optimism`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/drop_hold`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/drop_in`

## C5

The validator's own bootstrap gives 1.41 [0.92, 1.89]; the protocol expected a 95% half-width near 0.52 points at 100 seeds.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/recomputed/primary_interval`, `PROTOCOL.md`

## C6

A random-column, random-row best-of-K control, with as many draws as Savage evaluated (611.25 per seed on average) and the same missing count in one uniformly chosen column, drops coverage by 3.21 points [2.86, 3.58] on the search rows and 1.85 points [1.50, 2.21] on the held-out rows.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/placebo_drop_in`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/placebo_drop_hold`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/evaluations_mean`, `results/extension-validation-fullcontrol.json#/checks/15`

## C7

Savage's held-out drop exceeds this random-column, random-row best-of-K control's by 0.68 points [0.24, 1.13]. The control picks its column at random, so this excess mixes column choice with the row pattern and does not by itself measure the systematic-missingness part.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/excess_hold`, `results/extension-validation-fullcontrol.json#/checks/15`

## C8

One held-out row is worth 0.90 coverage points (1 of 111), so the 0.68-point excess and the 0.59-point column-matched residual are each smaller than one row per seed on average.

- Label: separately implemented local validation
- Evidence: `PROTOCOL.md`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/excess_hold`, `results/colmatch-run1-summary.json#/groups/split_cp|0.05/numpy/residual`

## C9

Possible reason the random control loses held-out coverage at all: Split CP gives every test row the same interval half-width, so a draw that lowers the calibration quantile lowers coverage on any rows. Not tested.

- Label: proposed
- Evidence: `src/cpstress.py`

## C10

Setting: scikit-learn Diabetes (442 rows), 221 training, 110 search and 111 held-out rows per seed, a 30% budget (66 rows), seeds 100 to 199 with 2 methods and 2 alphas for 400 cells, sealed on 2026-12-09 at 01:26:41 +0530 before any evaluation seed ran.

- Label: locally frozen
- Evidence: `results/freeze.json`, `PROTOCOL.md`, `results/extension-validation.json#/checks/5`

## C11

The paper's Table 7 reports Split CP coverage at alpha 0.05 of 96.2 ± 1.1% clean and 91.7 ± 2.1% corrupted over 5 seeds; the rebuild gave 95.27 and 91.82 on 5 development seeds and fell inside a two-sample 95% band on 12 of 12 rows of Tables 7 and 8.

- Label: separately implemented local validation
- Evidence: `BASELINE_FIDELITY.md`, `results/dev-slice-summary.json`, `READ_COVERAGE.json`

## C12

The paper reports clean to corrupted coverage in Tables 7 and 8 as 5-seed means: Split CP 96.2 to 91.7 (alpha 0.05) and 80 to 70.8 (alpha 0.2); CP-MDA-Nested 95 to 89 (alpha 0.05) and 81.6 to 73.5 (alpha 0.2).

- Label: authored diagnostic
- Evidence: `BASELINE_FIDELITY.md`, `results/extension-validation.json#/paper_comparison`

## C13

On the 100 cohort seeds the search-row coverage, clean to Savage, is 95.41 to 91.46 (Split CP, 0.05), 80.66 to 74.11 (Split CP, 0.2), 95.10 to 89.65 (CP-MDA-Nested, 0.05) and 80.14 to 70.95 (CP-MDA-Nested, 0.2).

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/paper_comparison`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/savage_search`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/savage_search`

## C14

Split CP at alpha 0.2 (exploratory, no outcome rule): in-sample drop 6.55 [5.93, 7.20], held-out drop 4.50 [3.83, 5.18], optimism 2.06 [1.41, 2.71], random-column control held-out drop 3.14 [2.68, 3.60], excess 1.35 [0.62, 2.09].

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.2`, `results/extension-validation-fullcontrol.json#/recomputed/groups/split_cp|0.2`

## C15

CP-MDA-Nested at alpha 0.05 (exploratory, no outcome rule): in-sample drop 5.45 [5.02, 5.92], held-out drop 2.71 [2.16, 3.26], optimism 2.74 [2.22, 3.27], random-column control held-out drop 2.22 [1.74, 2.70], excess 0.50 [-0.03, 1.00].

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05`, `results/extension-validation-fullcontrol.json#/recomputed/groups/cp_mda_nested|0.05`

## C16

CP-MDA-Nested at alpha 0.2 (exploratory, no outcome rule): in-sample drop 9.19 [8.54, 9.86], held-out drop 5.02 [4.17, 5.84], optimism 4.17 [3.38, 4.94], random-column control held-out drop 2.92 [2.23, 3.65], excess 2.10 [1.41, 2.82].

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.2`, `results/extension-validation-fullcontrol.json#/recomputed/groups/cp_mda_nested|0.2`

## C17

For CP-MDA-Nested at alpha 0.05 (exploratory), held-out coverage is 92.14% [91.48, 92.81] under the Savage corruption against 94.86% [94.23, 95.45] clean, and the excess over the random-column control, 0.50 [-0.03, 1.00], has an interval that includes 0.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/savage_holdout`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/clean_holdout`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/excess_hold`

## C18

In every group the optimism's lower end is above 0 (the three groups other than Split CP at alpha 0.05 are exploratory). For CP-MDA-Nested about half of the in-sample drop is optimism: 2.74 of 5.45 points at alpha 0.05 and 4.17 of 9.19 at alpha 0.2.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/optimism`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.2/optimism`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/drop_in`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.2/drop_in`

## C19

The released example notebook (Adult data, an AUC search and an EOD search) replays exactly: 8 of the 8 values it saves, including clean AUC 0.8248880584260958 and worst-case AUC 0.6849320375075483 for the pattern (hours, relationship, Y), with Python 3.9.6, numpy 1.23.4, pandas 1.5.0, scikit-learn 1.3.0 and optuna 4.0.0 (the optuna version is a guess the notebook does not record). This replay does not cover the Diabetes conformal tables, which are a reconstruction.

- Label: released-output replay
- Evidence: `results/baseline-notebook/replay.json#/saved_vs_ours`, `results/baseline-notebook/replay.json#/versions`

## C20

Re-injecting the selected pattern with 10 fresh draws of which matching rows go missing gives a held-out drop of 2.30 [1.85, 2.79] for Split CP at alpha 0.05, against 2.53 with Savage's own draw (seed 42); the difference has no interval of its own.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/drop_hold_redraw`, `results/extension-validation.json#/checks/10`

## C21

The label-free flag (5-fold cross-validated AUC predicting the missing rows of the corrupted column from the other 9 columns) averages 0.723 [0.704, 0.741] on Savage corruptions and 0.495 [0.480, 0.510] on the random control, over 99 seeds of Split CP at alpha 0.05; seed 111 had 1 missing row, too few for the flag.

- Label: clean rerun
- Evidence: `results/eval-run1c-flag-auc.json#/groups/split_cp|0.05`, `results/eval-run2-flag-auc.json#/groups/split_cp|0.05`, `results/extension-validation.json#/checks/21`

## C22

The flag scores below 0.6 on 10 of 99 Savage corruptions (Clopper-Pearson 95% interval 5.0% to 17.8%) and on 91 of 99 control corruptions.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-secondary.json#/groups/split_cp|0.05`, `results/extension-validation.json#/checks/21`

## C23

Savage flag means in the other groups: 0.718 (Split CP, 0.2), 0.695 (CP-MDA-Nested, 0.05) and 0.721 (CP-MDA-Nested, 0.2).

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-flag-auc.json#/groups`, `results/extension-validation.json#/checks/21`

## C24

Across 99 seeds of Split CP at alpha 0.05, the Spearman correlation between the flag AUC and the held-out drop is 0.09 [-0.09, 0.27] (chance 0), and against the in-sample drop 0.20 [0.004, 0.40]: the flag detects missingness that depends on the other columns, but its value does not track how much held-out coverage a seed loses.

- Label: separately implemented local validation
- Evidence: `results/colmatch-run1-summary.json#/groups/split_cp|0.05/flag_association/flag_vs_holdout_drop`, `results/colmatch-run1-summary.json#/groups/split_cp|0.05/flag_association/flag_vs_insample_drop`, `results/amendment-3-4-validation.json#/recomputed`

## C25

With the order-statistic quantile of the finite-sample guarantee instead of numpy's linear interpolation, clean held-out coverage for Split CP at alpha 0.05 rises from 94.76 to 95.32 and the optimism becomes 0.91 [0.43, 1.36] (quantiles differ in 57 of 100 cells); at alpha 0.2 it becomes 1.94 [1.29, 2.60]. These rescore the corruptions the linear-quantile search chose; the search was not rerun.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/observations/quantile_definition`

## C26

Two evaluation runs stopped early, at 233 of 400 cells (disk full) and 6 of 400 (its launching session was stopped); both are kept unanalysed, and all 239 of their finished cells equal the primary run on every field except timing.

- Label: actual local execution
- Evidence: `AMENDMENT-1.md`, `AMENDMENT-2.md`, `results/eval-run1c-vs-stopped-runs.json`

## C27

One analysis attempt waited about 36 minutes for a shared compute slot and was stopped before it started; two notebook replay attempts failed before the exact one.

- Label: actual local execution
- Evidence: `results/eval-run1c-analyze.log`, `results/baseline-notebook/attempt1-killed-thread-oversubscription.log`, `results/baseline-notebook/attempt2-json-error.log`

## C28

The released repository has no conformal prediction code and no Diabetes loader, and the imputer branch of its pipelines.py raises NameError; the conformal pipelines here are rebuilt from the paper and the MIT reference code of Zaffran et al. (ICML 2023, commit e1ff0c83), and no released file was patched.

- Label: authored diagnostic
- Evidence: `READ_COVERAGE.json`, `SOURCES.md`, `THIRD_PARTY_NOTICES.md`

## C29

A second implementation that imports none of the study code rescored the recorded patterns from the data: 2800 of 2800 per-cell values equal on all 400 cells and the random-column control recomputed on 400 of 400 cells, 24 of 24 checks passed and 15 of 15 planted corruptions rejected. It does not rerun the Savage search or check the design.

- Label: separately implemented local validation
- Evidence: `results/extension-validation-fullcontrol.json#/checks`, `results/extension-validation-fullcontrol.json#/corruption_tests`, `results/extension-validation-fullcontrol.json#/independent_recompute`

## C30

A clean rerun in a fresh environment built from the sealed lockfile matched 10,000 of 10,000 cell values, and the summary, secondary and flag outputs were equal on every field. It uses the same code and seeds, so it shows determinism, not independent confirmation.

- Label: clean rerun
- Evidence: `results/rerun.json#/values_compared`, `results/rerun.json#/matched`, `results/rerun.json#/analysis_differences`

## C31

Unrun: Split CP at alpha 0.2 end to end under the order statistic, the random-column excess under the order-statistic rescore, a split check behind the clean row-set gap, a test-row corruption arm, a calibration-source ablation, an MCAR to MNAR dose-response, a budget curve, and the paper's other datasets including HMDA at 3.2 million rows.

- Label: unrun
- Evidence: `AMENDMENT-4.md`, `IDEAS.md`, `PROTOCOL.md`

## C32

Limits: one dataset, one 30% budget, linear base models and missing values only; every interval is conditional on the one 442-row dataset; the paper's test-set size, base regressor and calibration source are unstated, and the optimism depends on how many rows score each candidate and how many candidates are compared, so these numbers describe this setup, not the paper's.

- Label: authored diagnostic
- Evidence: `PROTOCOL.md`, `BASELINE_FIDELITY.md`, `READ_COVERAGE.json`

## C33

Seed 102, Split CP at alpha 0.05: Savage blanked sex in 66 of 221 training rows where sex is 2 and Y is 74.9 to 282.6. Coverage on the search rows fell from 106 to 102 of 110, and on the held-out rows from 105 to 103 of 111. The best of 635 random draws (age blanked in 66 rows) left 104 of 111 held-out rows covered.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c/cells/s102_split_cp_a0.05.json`, `results/validation-recompute-run1c.json`, `results/extension-validation.json#/independent_recompute`

## C34

Held-out coverage for Split CP at alpha 0.05 under the random-column control is 92.91% [92.21, 93.58], over 100 of 100 seeds.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/placebo_holdout`, `results/extension-validation-fullcontrol.json#/checks/15`

## C35

The paper: Zhu, Xu, Lorenzi, Glavic and Salimi, Stress-Testing ML Pipelines with Adversarial Data Corruption, PVLDB 18(11): 4668-4681, 2025 (arXiv 2506.01230), Section 5.3.2 and Tables 7 and 8, one dataset of 442 rows at a 30% budget.

- Label: authored diagnostic
- Evidence: `SOURCES.md`, `READ_COVERAGE.json`

## C36

The seed records shown in the explorer are the 400 cells of the primary run (100 seeds, 2 methods, 2 alphas), read from results/eval-run1c/cells, whose per-cell values the validator recomputed 2800 of 2800 exactly.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c/summary.json`, `results/validation-recompute-run1c.json`, `results/extension-validation.json#/independent_recompute`

## C37

Against a column-matched random control (Savage's own column, missing count and number of looks, uniformly random rows), Savage's held-out drop for Split CP at alpha 0.05 is larger by 0.59 points, seed interval [0.15, 1.04], crossed seed-and-row interval [-0.02, 1.22], over 100 of 100 seeds: not separable from 0 under the reading sealed before the run.

- Label: separately implemented local validation
- Evidence: `results/colmatch-run1-summary.json#/groups/split_cp|0.05/numpy/residual`, `results/colmatch-run1-summary.json#/groups/split_cp|0.05/numpy/residual_crossed`, `results/amendment-3-4-validation.json#/recomputed/primary_endpoint/numpy`, `results/rerun-amendments.json#/matched`, `AMENDMENT-3.md`

## C38

Rescored with the order statistic, the column-matched residual is 0.51 points, seed interval [0.09, 0.95], crossed interval [-0.06, 1.13], also not separable from 0.

- Label: separately implemented local validation
- Evidence: `results/colmatch-run1-summary.json#/groups/split_cp|0.05/orderstat_rescore/residual`, `results/colmatch-run1-summary.json#/groups/split_cp|0.05/orderstat_rescore/residual_crossed`, `results/amendment-3-4-validation.json#/recomputed/primary_endpoint/orderstat_rescore`

## C39

The column-matched control's held-out drop is 1.95 points [1.58, 2.32] against Savage's 2.53, and the uniform-column control minus the column-matched control is -0.10 [-0.44, 0.25]: in this group, matching the column hardly moves the control.

- Label: separately implemented local validation
- Evidence: `results/colmatch-run1-summary.json#/groups/split_cp|0.05/numpy/control_drop_hold`, `results/colmatch-run1-summary.json#/groups/split_cp|0.05/numpy/savage_drop_hold`, `results/colmatch-run1-summary.json#/groups/split_cp|0.05/uniform_minus_colmatched_control_drop_hold`

## C40

End to end under the order statistic on fresh seeds 200 to 299 (100 of 100 cells, Split CP at alpha 0.05): optimism 1.21 [0.66, 1.72], held-out drop 2.83 [2.31, 3.38], excess over the random-column control 0.76 [0.32, 1.22], column-matched residual 0.48 [0.07, 0.88] on the seed interval only.

- Label: separately implemented local validation
- Evidence: `results/os-run1-summary.json#/groups/split_cp_os|0.05/optimism`, `results/os-run1-summary.json#/groups/split_cp_os|0.05/drop_hold`, `results/os-run1-summary.json#/groups/split_cp_os|0.05/excess_hold`, `results/os-run1-summary.json#/groups/split_cp_os|0.05/colmatch_residual`, `results/amendment-3-4-validation.json#/recomputed`, `results/rerun-amendments.json#/matched`

## C41

Column-matched residuals in the exploratory groups, seed and crossed intervals with no reading: Split CP at alpha 0.2 1.32 [0.68, 1.98] and [0.41, 2.32]; CP-MDA-Nested at alpha 0.05 0.56 [0.05, 1.07] and [-0.23, 1.35]; CP-MDA-Nested at alpha 0.2 1.55 [0.78, 2.34] and [0.22, 2.87].

- Label: separately implemented local validation
- Evidence: `results/colmatch-run1-summary.json#/groups/split_cp|0.2/numpy/residual`, `results/colmatch-run1-summary.json#/groups/split_cp|0.2/numpy/residual_crossed`, `results/colmatch-run1-summary.json#/groups/cp_mda_nested|0.05/numpy/residual`, `results/colmatch-run1-summary.json#/groups/cp_mda_nested|0.05/numpy/residual_crossed`, `results/colmatch-run1-summary.json#/groups/cp_mda_nested|0.2/numpy/residual`, `results/colmatch-run1-summary.json#/groups/cp_mda_nested|0.2/numpy/residual_crossed`

## C42

Post-hoc negative control: clean coverage on the search rows exceeds clean coverage on the exchangeable held-out rows by 0.65 points [0.05, 1.24] for Split CP at alpha 0.05 (100 seeds), and Savage's held-out minus search coverage is 0.76 [0.05, 1.45]; the optimism of 1.41 is the sum of the two, and the column-matched residual cancels the clean term.

- Label: actual local execution
- Evidence: `results/clean-gap-posthoc.json#/groups/split_cp|0.05/clean_search_minus_clean_holdout`, `results/clean-gap-posthoc.json#/groups/split_cp|0.05/savage_holdout_minus_savage_search`, `scripts/clean_gap.py`

## C43

Drop against drop, paper then rebuild (search rows, 100 seeds): Split CP 4.5 and 3.95 (alpha 0.05), 9.2 and 6.55 (alpha 0.2); CP-MDA-Nested 6.0 and 5.45 (alpha 0.05), 8.1 and 9.19 (alpha 0.2). The fidelity check covered coverage levels, not drops.

- Label: authored diagnostic
- Evidence: `BASELINE_FIDELITY.md`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/drop_in`, `results/eval-run1c-summary.json#/groups/split_cp|0.2/drop_in`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/drop_in`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.2/drop_in`

## C44

Savage's selected corruption blanks on average 20.82% [19.07, 22.48] of the 221 training rows for Split CP at alpha 0.05, 20.05% for Split CP at alpha 0.2, 15.40% for CP-MDA-Nested at alpha 0.05 and 17.57% for CP-MDA-Nested at alpha 0.2.

- Label: separately implemented local validation
- Evidence: `results/eval-run1c-summary.json#/groups/split_cp|0.05/missing_rate`, `results/eval-run1c-summary.json#/groups/split_cp|0.2/missing_rate`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.05/missing_rate`, `results/eval-run1c-summary.json#/groups/cp_mda_nested|0.2/missing_rate`, `results/extension-validation-fullcontrol.json#/checks/8`

## C45

Under the order-statistic rescore of seeds 100 to 199, Savage's held-out drop for Split CP at alpha 0.05 is 2.58 points [2.12, 3.04].

- Label: separately implemented local validation
- Evidence: `results/colmatch-run1-summary.json#/groups/split_cp|0.05/orderstat_rescore/savage_drop_hold`

## C46

The sealed outcome rule's cases B and C overlap for the primary group, so optimism, held-out drop and excess are reported as three separate estimates instead of a letter; the three groups other than Split CP at alpha 0.05 carry no outcome rule.

- Label: authored diagnostic
- Evidence: `PROTOCOL.md`, `results/eval-run1c-summary.json#/groups/split_cp|0.05/outcome`

## C47

The paper does not state whether its reported coverage was scored on the rows the search used. This study infers that it was and asks the authors.

- Label: authored diagnostic
- Evidence: `GAP.md`, `READ_COVERAGE.json`

## C48

The second implementation of the two amendments passed 18 of 18 checks and rejected 23 of 23 planted corruptions, and a clean rerun of both in a fresh environment found 0 differences over 297,000 plus 4,208 cell values and 1,897 summary values.

- Label: separately implemented local validation
- Evidence: `results/amendment-3-4-validation.json#/checks`, `results/amendment-3-4-validation.json#/corruption_tests`, `results/rerun-amendments.json#/counts`, `results/rerun-amendments.json#/n_differences`
