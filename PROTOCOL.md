# Protocol: held-out rescoring of Savage's conformal coverage drop

## Status at registration

UNRUN; locally frozen. Registered 2026-12-09, before any seed of the evaluation cohort (seeds 100 to 199) was run. Before the seal, the only data looked at were the development slice (seeds 0 to 4), two smoke seeds (998 and 999) and the notebook replay. All of them are listed in results/exposure-ledger.md.

## Question

Savage (Zhu et al., PVLDB 2025, Tables 7 and 8) reports that systematic missing values lower conformal coverage, for example Split CP at alpha 0.05 from 96.2 to 91.7 percent on the 442-row Diabetes data. The corruption is chosen as the one with the lowest coverage on the same test rows on which coverage is then reported. How much of that drop survives on clean rows that the search never saw? Is the surviving part larger than the drop a random-pattern (MCAR) control achieves with the same number of looks and the same missing count?

## Hypothesis

Savage keeps the minimum of about 600 coverage estimates, each from 110 rows with a sampling SD near 2 points at alpha 0.05. The kept minimum therefore sits below the expected coverage of the corrupted pipeline. Prediction: for Split CP at alpha 0.05, the in-sample drop exceeds the held-out drop on the same seeds, so the optimism (in-sample drop minus held-out drop) is above zero.

## Data

- scikit-learn 1.3.0 `load_diabetes(scaled=False)`: 442 rows, 10 numeric features, continuous target. File hashes are in FEASIBILITY.md.
- Per seed s, `numpy.random.RandomState(s).permutation(442)` gives 221 train rows, 110 search-test rows and 111 held-out rows.
- Savage corrupts only train rows. Inside each pipeline, train rows split 50/50 into fit and calibration rows with a fixed permutation (RandomState(0)), so calibration rows carry the corruption. Search and held-out rows stay clean.

## Evaluation cohort

- The rule, fixed now: seeds 100 to 199 inclusive (100 seeds), each with both methods (Split CP, CP-MDA-Nested) and both alphas (0.05, 0.2), for 400 cells. Every cell that finishes is analysed. A cell that fails is rerun once with the same arguments into a new run directory, and that failure is reported.
- The development slice (seeds 0 to 4) was used before the seal for the fidelity check and the power estimate. It is not part of the cohort, and it is reported separately.

## Methods

For each cell (`src/cpstress.py` `run_seed`):

1. Clean coverage: fit the pipeline on clean train rows, then score coverage on the search rows and on the held-out rows.
2. Savage: the released `run_beam_search` (commit 1f787dd5, verbatim; 2 rounds, beam 3, 20 TPE trials per candidate, MNAR missing values in one column with a pattern over columns and Y). The metric is search-row coverage, and the budget is int(0.3 x 221) = 66 rows. A wrapper records every completed trial, and the trial that gives the reported minimum is re-injected with its own draw (seed 42).
3. Held-out rescoring: the same corrupted training rows are scored on the held-out rows.
4. Noise redraw (secondary): the selected pattern is re-injected with draws 1 to 10 of which matching rows go missing, and each draw is scored on the held-out rows.
5. MCAR control (see Control).
6. Label-free flag (secondary): the 5-fold cross-validated AUC of a logistic regression that predicts the missing indicator of the corrupted column from the other 9 standardised columns, without using Y.

Pipelines:

- Split CP: IterativeImputer(random_state 0) fit on the fit rows, then LinearRegression, an absolute residual score and the (1 - alpha)(1 + 1/n) empirical quantile.
- CP-MDA-Nested: IterativeImputer plus mask indicators, linear QuantileRegressor at alpha/2 and 1 - alpha/2 (highs solver, no penalty), a CQR score and nested masking calibration. It follows `calibrate_masking_predict_intervals` with exact=False in https://github.com/mzaffran/ConformalPredictionMissingValues at e1ff0c83.

Run command, after the seal and only in a later stage:

```
cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./src/run_cohort.py eval ./results/eval-run1 --workers 6
./environment/.venv/bin/python ./src/analyze.py ./results/eval-run1 ./results/eval-run1-summary.json
```

## Control

The strongest equally informed control is a same-look MCAR search. For each cell it draws as many random corruptions as Savage evaluated in that cell (K, about 600). Each one sets the same number of training rows missing as Savage's selected corruption, in one uniformly chosen column, with rows chosen uniformly (RandomState(10000 + seed)). It keeps the corruption with the lowest search-row coverage and then scores it on the held-out rows. This control has the same selection opportunity, the same scoring rows and the same missing count as Savage, but no dependence on Y or on other columns.

## Primary endpoint

Optimism for Split CP at alpha 0.05: the mean over the 100 seeds of (clean search coverage minus Savage search coverage) minus (clean held-out coverage minus Savage held-out coverage), in coverage points, with a 95% percentile bootstrap interval over seeds. Numerical target: the hypothesis is supported if the interval's lower end is above 0.

## Analysis plan

- Independent unit: the seed, since each seed has its own split, search and control. There is no clustering beyond the seed, and each method and alpha is analysed separately.
- Interval: 10,000 bootstrap resamples of seeds, numpy RandomState(20261209), percentile 2.5 and 97.5 (`src/analyze.py`).
- Minimum detectable effect: on the development slice, the per-seed SD of the optimism for Split CP at alpha 0.05 was 2.63 points. With 100 seeds the 95% half-width is about 1.96 x 2.63 / 10 = 0.52 points, so an optimism of about 0.6 points or more is resolvable. For the held-out excess over the control the dev SD was 2.95, giving a half-width of about 0.58.
- Equivalence margin for a tie: 1.5 coverage points, a little more than 1 of the 110 search rows (0.91 points).
- Outcome rule (`analyze.classify`), applied to the primary group:
  - A: the optimism interval lies inside plus or minus 1.5. The drop generalises.
  - B: the optimism lower end is above 0, and both the held-out drop and the held-out excess over the control have lower ends above 0. Part of the drop is real.
  - C: the optimism lower end is above 0, and the excess's upper end is below 1.5. The held-out drop is no larger than the control's, so the drop is mostly selection.
  - Anything else is inconclusive and is reported as such.
- Discordant-pair floor: not applicable, since the endpoint is a continuous paired difference. As a safeguard, a group with fewer than 90 of its 100 seeds finished is reported as inconclusive.
- Seeds: 100, which is 20 times the paper's 5.

## Secondary measures

For each of the 4 method and alpha groups:

- in-sample drop, held-out drop, optimism and held-out excess over the control, each with a 95% interval
- clean and Savage search coverage set against Tables 7 and 8
- missing rate
- held-out drop after noise redraw (mean of 10 draws)
- control in-sample and held-out drops
- the label-free flag AUC for Savage and for the control, and the share of Savage seeds where the flag AUC is below 0.6 (systematic missingness the flag misses)

Secondary results are reported with intervals and carry no decision rule.

## Costs

The development slice took 52 to 75 s per cell with 6 workers. At about 70 s per cell, the 400 cells come to about 7.8 CPU hours, or about 80 minutes of wall time with 6 workers. Each cell gets one subprocess and one gzip receipt. The run uses no GPU, no network and no paid service.

## Rerun tolerance

A full clean rerun into a new directory (results/eval-run2), with the same code and seeds, must reproduce every per-cell coverage exactly, because all randomness is seeded and each worker uses one BLAS thread. If any value differs, the primary optimism of the two runs must agree within 0.1 points, and the difference is reported.

## Failure handling

- A cell that fails is rerun once into a new run directory, and both logs are kept. If it fails again, it is reported as missing and the 90-seed floor applies.
- If the seal is broken, the runner refuses to start. Any change to sealed files needs AMENDMENT-1.md and a new seal label before running.
- Results are never overwritten: the runner, worker and analysis all refuse to write to an existing path.

## Validation scope

- The fidelity check (BASELINE_FIDELITY.md) covers the rebuilt pipelines against Tables 7 and 8 on 5 development seeds, and the exact replay of the released notebook.
- A validator written separately from these runners must recompute every reported number from the raw cell JSON files before the numbers are used in any public file.
- This study covers one dataset, one budget (30%), linear base models, and the paper's protocol of a clean test set. It says nothing about the other datasets, budgets or cleaners in the paper.

## Unrun

- The evaluation cohort and its analysis (the commands under Methods).
- The full clean rerun (the same commands with results/eval-run2).
- The calibration-source ablation (IDEAS candidate 5), the MCAR to MNAR dose-response (candidate 2) and the budget curve (candidate 6). These are not part of this protocol.
