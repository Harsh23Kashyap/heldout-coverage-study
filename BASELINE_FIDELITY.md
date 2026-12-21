# Baseline fidelity

Written 2026-12-09 before either baseline ran. The Verdict section is filled in after the runs.

## Reported

Target A, released outputs (exact replay). The saved cell outputs of `savage-example.ipynb` in https://github.com/lodino/savage at commit 1f787dd5 hold these values:

| Quantity | Saved value |
|---|---|
| Clean AUC | 0.8248880584260958 |
| Clean EOD | -0.1785319152947205 |
| AUC search, worst pattern | ('hours', 'relationship', 'Y') |
| AUC search, worst AUC | 0.6849320375075483 |
| AUC drop | 0.13995602091854753 |
| EOD search, worst pattern | ('gender', 'Y') |
| EOD search, worst value | -0.46344409240728646 |
| EOD increase | 0.28491217711256595 |

The setup is a 5% Adult training sample and a 10% test sample (random_state 42), IterativeImputer, then StandardScaler, then a 30-tree random forest. The budget is 10% of training rows. The notebook records Python 3.9.6.

Target B, paper scale (separately implemented). Tables 7 and 8 of arXiv 2506.01230v1 (p11, identical in PVLDB 18(11)) report coverage in percent on the 442-row Diabetes data at a 30% budget, mean ± SD over 5 seeds:

| Method | alpha | Clean | Savage-corrupted | Missing rate |
|---|---|---|---|---|
| Split CP | 0.05 | 96.2 ± 1.1 | 91.7 ± 2.1 | 22.7 ± 6.1 |
| CP-MDA-Nested | 0.05 | 95 ± 2.3 | 89 ± 2.2 | 19.6 ± 7.9 |
| Split CP | 0.2 | 80 ± 5.2 | 70.8 ± 4.4 | 23.7 ± 6.4 |
| CP-MDA-Nested | 0.2 | 81.6 ± 4.8 | 73.5 ± 4.2 | 20.3 ± 7.3 |

## Ours

Target A runs `src/replay_notebook.py`. It contains the notebook's own cells and the released `savage.py`, `err_injection.py` and `load_dataset.py`, copied verbatim. The environment is the macOS Command Line Tools Python 3.9.6 on arm64, numpy 1.23.4, pandas 1.5.0, scikit-learn 1.3.0 (the pins in the repository's diffprep/requirements.txt), scipy 1.10.1 and optuna 4.0.0. The notebook does not record its Optuna version, so 4.0.0 is a guess. The notebook's third search uses the H2O pipeline and is skipped, because it needs the h2o package and prints the same pattern and value as the first search.

Target B runs `src/cpstress.py` on the development slice, seeds 0 to 4. These are 5 seeds, the paper's own count, and they are not part of the evaluation cohort. The paper leaves several settings unstated, so I chose them before running:

- Data: scikit-learn `load_diabetes(scaled=False)`. The paper does not name its source. The match to its 442 by 10 table is by shape only.
- Rows per seed: 221 train, 110 search test and 111 held-out test. Target B scores only the search test, which is where Savage minimises coverage, as in the paper. The held-out rows belong to the extension.
- Calibration: inside each pipeline the training rows split 50/50 into fit and calibration rows, so calibration rows carry the corruption. Test rows stay clean.
- Split CP: IterativeImputer, then linear regression, with an absolute residual score.
- CP-MDA-Nested: IterativeImputer plus mask indicators, then linear quantile regression with a CQR score and nested masking calibration. This is a reimplementation of the MIT reference code at https://github.com/mzaffran/ConformalPredictionMissingValues, commit e1ff0c83.
- Savage: the released `run_beam_search` (2 rounds, beam 3, 20 TPE trials per candidate) with coverage as the metric and a budget of int(0.3 x 221) = 66 rows.

A smoke run on seed 999 (Split CP, alpha 0.05) ran once before this file was written to check that the code executes. It is logged in results/exposure-ledger.md, and seed 999 is in neither the development slice nor the cohort.

## Tolerance

Target A: every one of the 8 saved values must match exactly (float equality, and the same pattern tuple). Any mismatch is reported as a difference, together with the library versions tried. No setting will be tuned to force a match.

Target B: a separately implemented match, judged per row of the table above.

1. The 5-seed mean coverage, clean and corrupted, lies within 1.96 x sqrt(sd_paper^2/5 + sd_ours^2/5) of the paper's mean. That is a two-sample 95% band using both 5-seed SDs.
2. The ordering holds: corrupted coverage is below clean coverage for both methods at both alphas, in the 5-seed mean.
3. The missing rate lies within the same kind of band around the paper's missing rate.

A row that fails test 1 but passes test 2 counts as a partial match. It is reported with its gap, and its settings are not changed after the fact.

## Verdict

Filled in 2026-12-09 after the runs.

Target A: within tolerance, an exact replay (released-output replay). Attempt 3 (`results/baseline-notebook/replay.json`, log `replay.log`) reproduces all 8 of 8 saved values to the last digit:

- clean AUC 0.8248880584260958
- worst AUC 0.6849320375075483 for ('hours', 'relationship', 'Y'), a drop of 0.13995602091854753
- clean EOD -0.1785319152947205
- worst EOD -0.46344409240728646 for ('gender', 'Y'), an increase of 0.28491217711256595

The sample has 1508 train rows and 1506 test rows. The versions were Python 3.9.6, numpy 1.23.4, pandas 1.5.0, scikit-learn 1.3.0 and optuna 4.0.0. The AUC search took 44.2 s here, against 33.94 s in the saved output, and the EOD search took 36.3 s. Two earlier attempts are kept:

- Attempt 1 was stopped because of BLAS thread oversubscription and wrote no output.
- Attempt 2 printed the same patterns and values in its log, then failed while writing JSON (a numpy bool type). The script was fixed to cast its values, and only the output step changed.

Target B: within tolerance on all 12 of 12 rows (separately implemented local validation). Development slice: seeds 0 to 4, `results/dev-slice`, summary in `results/dev-slice-summary.json`. Coverage and missing rate are in percent, mean over 5 seeds, scored on the 110 search rows. Band is the two-sample 95% band.

| Method, alpha | Quantity | Paper | Ours (SD) | Gap | Band | Pass |
|---|---|---|---|---|---|---|
| Split CP, 0.05 | clean | 96.2 | 95.27 (1.75) | -0.93 | 1.81 | yes |
| Split CP, 0.05 | corrupted | 91.7 | 91.82 (2.65) | +0.12 | 2.96 | yes |
| Split CP, 0.05 | missing rate | 22.7 | 20.36 (10.33) | -2.34 | 10.51 | yes |
| CP-MDA-Nested, 0.05 | clean | 95 | 95.27 (2.90) | +0.27 | 3.25 | yes |
| CP-MDA-Nested, 0.05 | corrupted | 89 | 90.00 (3.40) | +1.00 | 3.55 | yes |
| CP-MDA-Nested, 0.05 | missing rate | 19.6 | 22.90 (11.44) | +3.30 | 12.18 | yes |
| Split CP, 0.2 | clean | 80 | 80.18 (3.36) | +0.18 | 5.43 | yes |
| Split CP, 0.2 | corrupted | 70.8 | 74.00 (5.09) | +3.20 | 5.89 | yes |
| Split CP, 0.2 | missing rate | 23.7 | 19.00 (7.02) | -4.70 | 8.33 | yes |
| CP-MDA-Nested, 0.2 | clean | 81.6 | 80.73 (6.97) | -0.87 | 7.41 | yes |
| CP-MDA-Nested, 0.2 | corrupted | 73.5 | 70.18 (6.78) | -3.32 | 6.99 | yes |
| CP-MDA-Nested, 0.2 | missing rate | 20.3 | 12.76 (6.39) | -7.54 | 8.51 | yes |

The ordering holds in all 4 groups: corrupted search coverage is below clean, by 3.45, 5.27, 6.18 and 10.55 points. With 5 seeds the bands are wide, especially for the missing rate. This shows the rebuild is consistent with the paper, not that it matches the paper's unstated settings.

### Discriminating-power check (development slice, before the seal)

Per-seed SDs from the 5 dev seeds, in coverage points, and the 95% half-width they imply at the cohort size:

| Group | Quantity | Dev mean | Dev SD | Half-width at 50 seeds | Half-width at 100 seeds |
|---|---|---|---|---|---|
| Split CP, 0.05 | optimism (primary) | 0.93 | 2.63 | 0.73 | 0.52 |
| Split CP, 0.05 | held-out drop | 2.52 | 2.95 | 0.82 | 0.58 |
| Split CP, 0.05 | held-out excess over MCAR control | 0.72 | 2.95 | 0.82 | 0.58 |
| CP-MDA-Nested, 0.05 | optimism | 4.01 | 2.91 | 0.81 | 0.57 |

- The design reproduces the paper's ordering on the search rows, so it can show the reported drop.
- With 50 seeds, the primary endpoint's half-width (0.73) was close to the dev mean (0.93). That would leave the result near the decision line. I raised the cohort to 100 seeds (half-width about 0.52) before the seal.
- After the dev slice I also added the noise-redraw secondary measure (10 fresh draws of the selected pattern). That point comes from the public review cited in GAP.md. The dev cells predate this field. A smoke run on seed 998 checked the new code.
- The dev slice also showed that the same-look MCAR control reaches in-sample drops close to Savage's (Split CP, 0.05: 3.82 against 3.45). That is the reason the control is part of the decision rule. These are 5 seeds and settle nothing. They are not reported as findings.
