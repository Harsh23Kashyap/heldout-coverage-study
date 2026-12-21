# Amendment 3: column-matched random control on the stored 400 cells

Written 2026-12-14 at 02:29 +0530, before any part of this control was computed on a cohort cell. No sealed file changes; `prt check-seal` returned PASS for results/freeze.json before this file was written. This amendment adds an analysis and does not replace the primary endpoint, the outcome rule or any result of results/eval-run1c.

## Why

The sealed control (PROTOCOL.md, Control) blanks one uniformly chosen column. Savage blanks the first column of its selected pattern, and the column choice alone can move coverage. The sealed excess over that control (0.68 [0.24, 1.13] points for Split CP at alpha 0.05) therefore mixes column choice with the row pattern that depends on Y and on other columns, which is what Section 5.3.2 of the paper names as the cause. This control holds the column fixed so that only the row pattern differs.

## Design

For each of the 400 stored cells of results/eval-run1c (`src/colmatch.py`):

- Column: Savage's selected column, `savage_cols[0]` (the column `run_beam_search` blanks).
- Missing count: Savage's `missing_rows` for that cell.
- Looks: Savage's `evaluations` for that cell (K).
- Rows: K draws of `missing_rows` training rows, uniformly without replacement, from `numpy.random.RandomState(30000 + seed)`, a stream not used by any earlier step.
- Scoring: the sealed pipelines (`cpstress.PIPELINES`) and the sealed numpy quantile. The control keeps the draw with the lowest search-row coverage (strict <, the first minimum is kept, as in the sealed control) and scores it on the 111 held-out rows.
- Order statistic (Split CP only): the same Split CP fit with the ceil((1 - alpha)(n + 1))-th smallest calibration score. The numpy-selected control draw and Savage's selected corruption are both rescored under it; this rescore is the order-statistic figure. A second minimum taken under the order statistic over the same K draws is kept as descriptive only. CP-MDA-Nested is reported under the numpy quantile only.
- Reproduction checks per cell: clean search and held-out coverage, Savage search and held-out coverage (rebuilt from the recorded pattern through `savage.create_pattern` and `MissingValueError`, draw 42), and the missing count must equal the stored cell. The count of equal cells is reported for each check.
- Per-row held-out hits are stored for the clean pipeline, Savage and the control, with the dataset row indices.

## Estimand and intervals

- Residual per seed: Savage held-out drop minus column-matched control held-out drop, in coverage points. The clean term cancels, so it equals control held-out coverage minus Savage held-out coverage.
- Seed interval: the sealed method, a 95% percentile bootstrap over seeds with 10,000 resamples and RandomState(20261209), the same resamples for every metric.
- Crossed interval: a 95% percentile bootstrap that resamples the seeds and the 442 dataset rows independently (multinomial weights, RandomState(20261214), 10,000 resamples), with the residual as a ratio of weighted sums over each seed's held-out rows. It adds test-row sampling variance. It still holds the training rows' refits fixed, so it remains conditional on the 442-row dataset for the training side.
- Also reported: Savage held-out drop, control in-sample and held-out drops, the uniform-column control held-out drop from the stored cells, and the uniform-column minus column-matched control held-out drop, each with a seed interval.

## Reading, fixed now

Applied to Split CP at alpha 0.05, under the numpy quantile and separately under the order-statistic rescore:

- Both intervals (seed and crossed) have lower ends above 0: held-out, control-matched support for the paper's Section 5.3.2 takeaway.
- Both intervals have upper ends below 0: the column-matched random control lowers held-out coverage more than Savage.
- Otherwise: not separable from 0, and the authors need this baseline beside their table.

The three cases cannot overlap. If the numpy and order-statistic readings differ, both are reported and neither is preferred. The other three groups are exploratory: their intervals are reported with no reading.

## Flag-to-drop association (secondary, PANEL_FIXES ruling 4)

From the stored cells only, per group: Spearman correlation between the label-free flag AUC on Savage's corruption and the per-seed held-out drop (and, second, the in-sample drop), over seeds with a flag value, with a 95% seed bootstrap (RandomState(20261209)). The chance baseline is a correlation of 0. Mean held-out drop for flag below 0.6 and at least 0.6 is descriptive only. Split CP at alpha 0.05 is the group of interest; no decision rule.

## Looks before this seal

Two development-slice cells (seed 0, Split CP and CP-MDA-Nested at alpha 0.05) were run through `src/colmatch.py` and `src/analyze_colmatch.py` as a smoke test (outputs in private/scratch, deleted after). All five reproduction checks were equal on both. No cohort cell (seeds 100 to 199) was run through this code before the seal.

## Commands

```
cd <workspace>/toolkit && PRT_HEAVY_GB=2 python3 -m prt heavy -- ./environment/.venv/bin/python ./src/run_colmatch.py ./results/eval-run1c ./results/colmatch-run1 --workers 6
./environment/.venv/bin/python ./src/analyze_colmatch.py ./results/eval-run1c ./results/colmatch-run1 ./results/colmatch-run1-summary.json
```

The runner checks both seals (results/freeze.json and results/freeze-amendment-3.json), refuses an existing directory and writes one gzip receipt per cell and a progress JSONL. A failed cell is rerun once into results/colmatch-run2 and both are kept.

## Costs

The two smoke cells took 7 and 10 s. The 400 cells come to about 1.1 CPU hours, about 12 minutes of wall time with 6 workers. CPU only, PRT_HEAVY_GB=2, no network.

## What does not change

PROTOCOL.md, AMENDMENT-1.md, AMENDMENT-2.md, the cohort, the primary endpoint, the outcome rule and every stored cell and summary.

## Unrun at this seal

- A second implementation of this control with planted corruptions, and a clean rerun in a fresh environment (later stages).
- An end-to-end Savage search under the order-statistic quantile on fresh seeds (PANEL_FIXES ruling 3), which needs its own amendment and seal.
