# validate

A second implementation that imports nothing from `src/` or `scripts/`.

- `recompute.py <run_dir> <out_json> [--workers N]`: rebuilds every per-cell value from the data, PROTOCOL.md, the reference CP-MDA calibration and Savage's missing-value logic. `results/validation-recompute-run1c.json` covers the control on 45 of 400 cells; `results/validation-recompute-run1c-full.json` covers all 400 (about 18 minutes on 6 workers, 1,083 s).
- `validate_eval.py <out_json>`: 24 checks on the sealed run, including the recomputed values, the summaries, the outcome letters and the seal, plus 15 planted corruptions that must each be rejected. Prints `passed=True  checks 24/24  corruptions rejected 15/15` on the recorded run.
- `compare_rerun.py <out_json>`: compares the clean rerun with the primary run by the protocol's rule (every per-cell value equal).

`validate_eval_fullcontrol.py` is `validate_eval.py` with its recompute input pointed at `results/validation-recompute-run1c-full.json` (all 400 cells, recomputed 14 Dec). Its record is `results/extension-validation-fullcontrol.json` (passed, 24 of 24, 15 of 15 corruptions rejected). The first record stays as written.

Fix round 1 (AMENDMENT-3.md and AMENDMENT-4.md), also importing nothing from `src/` or `scripts/`:

- `recompute_colmatch.py <stored_run_dir> <out_json> [--workers N]`: rebuilds the column-matched control on every stored cell from the amendment text (Savage's column and missing count, K uniform row draws from RandomState(30000 + seed), first strict minimum), with every per-row held-out hit under both quantiles. Uses the data, split, fits and Savage injection of `recompute.py`.
- `recompute_os.py <os_run_dir> <out_json> [--workers N]`: rebuilds each order-statistic cell's clean, Savage, uniform-control and column-matched-control values from the recorded pattern. Savage's search itself is the released code and is not rewritten.
- `validate_colmatch.py <out_json>`: checks on both amendments (membership, design fields, split, hits, the two recomputes, receipts, every summary value and interval, the readings, the seals) and 23 planted corruptions (reorder, score change, membership change, label flip, design, summary, receipt, hash), each of which must be rejected.
- `compare_rerun_amendments.py <out_json>`: compares the clean rerun of both amendments with the first runs, exact on every value except timings and directory paths.

Records of 14 Dec:

- `results/validation-recompute-colmatch.json` (400 of 400 cells, 1,082.5 s) and `results/validation-recompute-os.json` (100 of 100 cells, 878 s).
- `results/amendment-3-4-validation.json`: passed, 18 of 18 checks, 23 of 23 planted corruptions rejected. Recomputed primary residual (Split CP, alpha 0.05, 100 seeds): 0.59 points, seed interval [0.15, 1.04], crossed interval [-0.02, 1.22], not separable from 0; order-statistic rescore 0.51, [0.09, 0.95], crossed [-0.06, 1.13], not separable.
- `results/rerun-amendments.json`: matched, 0 differences over 297,000 column-matched cell values, 4,208 order-statistic cell values and 1,897 summary values; 500 of 500 receipts name the fresh venv python. `results/rerun.json`, the first rerun record, is unchanged.
- `check_claims.py [pkg]`: re-reads every claims.json evidence pointer, checks that the file exists and the pointer resolves, and that each pointed number (or interval centre, and both bounds when a bound is shown) appears among the claim's display values at the claim's rounding. 14 Dec: 48 claims, 131 numeric leaves, 0 problems.
