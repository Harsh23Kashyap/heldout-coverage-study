# Amendment 4: Savage search rerun end to end under the order-statistic quantile, fresh seeds

Written 2026-12-14 at 02:41 +0530, before any seed from 200 to 299 was run. No sealed file changes; results/freeze.json and results/freeze-amendment-3.json both returned PASS from `prt check-seal` before this file was written. This amendment adds a run and does not replace any earlier result.

## Why

The sealed pipelines take numpy.quantile with linear interpolation at level (1 - alpha)(1 + 1/n). The finite-sample conformal guarantee holds for the ceil((1 - alpha)(n + 1))-th smallest calibration score. The earlier order-statistic figures rescore corruptions that the linear-quantile search chose. This run lets Savage's search, the uniform-column control and the column-matched control all choose under the order statistic.

## Design

- Seeds 200 to 299 (100 seeds), none used by any earlier step. Split CP at alpha 0.05 only (the primary group). Split CP at alpha 0.2 is left unrun to keep this stage inside its time box; the runner takes `--alphas 0.05 0.2` for it.
- Pipeline: Split CP exactly as `cpstress.split_cp`, with the calibration quantile replaced by the order statistic (`src/worker_os.py`, using `colmatch.order_stat`). It runs through the sealed `cpstress.run_seed`, so the data, split, Savage search (released code, verbatim), held-out rescoring, noise redraw, uniform-column control (RandomState(10000 + seed)) and flag are as sealed.
- Column-matched control as in AMENDMENT-3.md (Savage's column and missing count, K looks, RandomState(30000 + seed)), choosing and scoring under the order statistic.
- One subprocess and one gzip receipt per cell, progress JSONL, refuses an existing directory, checks all three seals (`src/run_os.py`).

## Estimates

`src/analyze_os.py` runs the sealed `analyze.summarise` (10,000 seed resamples, RandomState(20261209)) and adds the column-matched control drops and the residual (control held-out coverage minus Savage held-out coverage). Reported as estimates with intervals, without the sealed outcome letter:

- in-sample drop, held-out drop and optimism (in-sample drop minus held-out drop), each with its interval
- held-out excess over the uniform-column control
- column-matched residual

Reading, fixed now: an optimism interval with lower end above 0 means the selection optimism holds when the search itself uses the order statistic; otherwise it is not resolved at 100 seeds. The residual reading is that of AMENDMENT-3.md using the seed interval only (this run keeps no per-row hits). These seeds differ from the cohort's, so a difference from the seeds 100 to 199 figures is not read as an effect of the quantile; the two are reported side by side.

## Looks before this seal

One smoke cell on seed 998 (a smoke seed already listed in results/exposure-ledger.md), output in private/scratch and deleted after. It ran in 47 s.

## Commands

```
cd <workspace>/toolkit && PRT_HEAVY_GB=2 python3 -m prt heavy -- ./environment/.venv/bin/python ./src/run_os.py ./results/os-run1 --alphas 0.05 --workers 6
./environment/.venv/bin/python ./src/analyze_os.py ./results/os-run1 ./results/os-run1-summary.json
```

A failed cell is rerun once into results/os-run2 and both are kept.

## Costs

About 47 s per cell, so about 1.3 CPU hours for 100 cells, about 15 minutes of wall time with 6 workers. CPU only, PRT_HEAVY_GB=2, no network.

## What does not change

PROTOCOL.md, AMENDMENT-1.md to AMENDMENT-3.md, every stored cell and summary.
