# Savage coverage drops on held-out rows

[Open the website](https://harsh-heldout-coverage-study.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/heldout-coverage-study)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md)

An independent reproduction and extension of "Stress-Testing ML Pipelines with Adversarial Data Corruption" (Savage) by Zhu, Xu, Lorenzi, Glavic and Salimi, PVLDB 18(11):4668-4681, 2025 (arXiv 2506.01230). Not affiliated with or endorsed by its authors.

## The question

Savage searches for the systematic missing-value pattern that lowers a pipeline's metric most. For conformal prediction on the 442-row Diabetes data, the paper reports Split CP at alpha 0.05 falling from 96.2 to 91.7 percent coverage (Table 7, 5 seeds). How much of that drop holds on clean rows the search never saw? And how much of what holds also appears with a random search that keeps Savage's column, missing count and number of looks but picks the rows at random? The paper does not state whether its reported coverage was scored on the rows the search used; this study infers that it was and asks the authors.

## The finding

Split CP at alpha 0.05, 100 of 100 seeds, each with 221 training rows, 110 search rows and 111 held-out rows. Intervals are 95% percentile bootstraps over seeds with 10,000 resamples, conditional on the one 442-row dataset; drops are in coverage points.

- Column-matched random control (AMENDMENT-3.md, locally hash-sealed before it was computed): Savage's held-out drop exceeds this control's by 0.59 points, seed interval [0.15, 1.04], crossed seed-and-row interval [-0.02, 1.22]. Under the reading sealed before the run, this is not separable from 0. Rescored with the order statistic: 0.51, crossed [-0.06, 1.13], also not separable. The control's held-out drop is 1.95 [1.58, 2.32].
- End to end under the order statistic on fresh seeds 200 to 299 (AMENDMENT-4.md): column-matched residual 0.48 [0.07, 0.88] on the seed interval only, optimism 1.21 [0.66, 1.72].
- Three separate estimates from the first sealed run: optimism (in-sample minus held-out drop) 1.41 [0.93, 1.90], or 0.91 [0.43, 1.36] rescored with the order statistic; held-out drop 2.53 [2.07, 3.00] of an in-sample 3.95 [3.57, 4.33]; excess over a random-column, random-row best-of-K control 0.68 [0.24, 1.13]. That control picks its column at random, so the 0.68 mixes column choice with the row pattern.
- Held-out coverage is 94.76 [94.14, 95.33] clean and 92.23 [91.54, 92.87] corrupted, against a 95 target. One held-out row is worth 0.90 points (1 of 111).

The three other method and alpha groups are exploratory, with intervals and no reading. FINDINGS.md has all four groups and the errata; CLAIMS.md and claims.json point every number at its source file, and `validate/check_claims.py` re-reads each pointer.

## What was done

- Reproduced (released-output replay): the released example notebook (Adult data, an AUC and an EOD search) gives 8 of 8 saved values exactly, including clean AUC 0.8248880584260958. This does not cover the Diabetes conformal tables.
- Reproduced (paper scale, rebuilt): Split CP and CP-MDA-Nested on Diabetes at a 30% budget fall within a two-sample 95% band of Tables 7 and 8 on 12 of 12 rows (5 development seeds kept out of the cohort). The fidelity check covered coverage levels, not drops: the paper's Split CP drop at alpha 0.05 is 4.5 and the rebuild's is 3.95. The repository has no conformal code, so both methods are rebuilt; CP-MDA-Nested follows the MIT reference code of Zaffran et al. at commit e1ff0c83.
- Extended and measured: held-out rescoring of Savage's chosen corruption on 400 cells (2 methods, 2 alphas, 100 seeds), the random-column control, the column-matched control on the same 400 cells, an order-statistic run end to end on 100 fresh seeds, a noise redraw, and a label-free flag with its correlation to the held-out drop (Spearman 0.09 [-0.09, 0.27], chance 0). The protocol was locally hash-sealed on 2026-12-09 before any cohort seed ran (results/freeze.json); the two amendments were sealed on 14 Dec (results/freeze-amendment-3.json, results/freeze-amendment-4.json).
- Checked: a second implementation (validate/) recomputed 2800 of 2800 per-cell values and the random-column control on 400 of 400 cells, passing 24 of 24 checks and rejecting 15 of 15 planted corruptions. A second implementation of the two amendments passed 18 of 18 checks and rejected 23 of 23 planted corruptions. Clean reruns in fresh environments found 0 differences (10,000 values for the first run; 297,000 plus 4,208 cell values for the amendments). The reruns show determinism, not independent confirmation.

The [full-control validation report](results/extension-validation-fullcontrol.json) records random-column controls for all 400 cells. Its final scope note carries over wording from the earlier [45-control report](results/extension-validation.json). Both reports rescore saved corruption patterns. The original search was outside these validation runs.
- The website shows the result and a record explorer, one seed at a time, with an export that `website/tools/check_export.py` checks against the results.

## Original experiment runbook

The commands below describe the original experiment environment. They require the original receipts and interpreter locations; the historical rerun comparators do not pass solely by relocating this checkout. For current public saved-artifact checks, use the portable commands under Public release checks below.

### Install and run

From this folder, on an Apple-silicon Mac with uv and /usr/bin/python3 3.9.6 (see environment/README.md):

```
cd environment && uv sync -p /usr/bin/python3 && cd ..
environment/.venv/bin/python -m pytest tests -q
out=$(mktemp -d)
environment/.venv/bin/python validate/validate_eval_fullcontrol.py "$out/validation.json"
environment/.venv/bin/python validate/compare_rerun.py "$out/rerun.json"
environment/.venv/bin/python validate/validate_colmatch.py "$out/amendments.json"
environment/.venv/bin/python validate/compare_rerun_amendments.py "$out/rerun-amendments.json"
python3 validate/check_claims.py .
```

Expected: `13 passed`; `passed=True  checks 24/24  corruptions rejected 15/15`; `matched=True cells 400/400 values 10000 differences 0`; `passed=True  checks 18/18  corruptions rejected 23/23`; `matched=True  differences 0`; `claims 48, numeric leaves compared 131, problems 0`. The amendment validator takes about 45 seconds. Every script refuses to overwrite an existing file, so the recorded results in results/ stay as they are.

The cohort run takes about 4.3 CPU hours: `environment/.venv/bin/python src/run_cohort.py eval results/<new-run-dir> --workers 6`, then `environment/.venv/bin/python src/analyze.py results/<new-run-dir> results/<new-run-dir>-summary.json`. The column-matched control takes about 25 minutes on 6 workers: `src/run_colmatch.py results/eval-run1c results/<new-dir> --workers 6`, then `src/analyze_colmatch.py results/eval-run1c results/<new-dir> <out_json>`. The runners check the seals and refuse an existing run folder; they import the study toolkit, so set `PYTHONPATH` to it if it is not at the path the runner expects.

Website:

```
cd website && npm ci && SITE_URL=https://harsh-heldout-coverage-study.dhruv249983.chatgpt.site/ npm run build && npm run check
npm run preview
```

## Evidence labels

Per-cell values, summaries and both controls: separately implemented local validation. The post-hoc clean row-set gap (0.65 [0.05, 1.24]): actual local execution, with no second implementation. Notebook values: released-output replay. Site: locally QA checked. Hosting: tracked separately from local research execution; public links are listed below.

## Limits

- One dataset (scikit-learn Diabetes, matched to the paper by shape only), one budget (30%), missing values only, linear base models. Every interval is conditional on that dataset.
- The paper does not state its test-set size, base regressor or calibration source. The choices here were fixed before any run, and the optimism depends on how many rows score each candidate and how many candidates are compared, so these numbers describe this setup, not the paper's.
- The first run uses numpy's interpolated quantile, not the order statistic the conformal guarantee is stated for; the order-statistic run covers Split CP at alpha 0.05 only.
- Unrun: Split CP at alpha 0.2 end to end under the order statistic, the random-column excess under the order-statistic rescore, a larger held-out set, and the paper's other datasets (FINDINGS.md, Unrun).

## Licences and credits

Our code is MIT (LICENSE). The Savage files in src/third_party/savage are verbatim MIT copies (Copyright (c) 2025 Jiongli Zhu). Data and other licences: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Study by Harsh Kashyap.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

## Public release checks

This release includes saved outputs and a browser explorer. It runs no new search, model fitting or experiment. The original frozen inputs and scientific results remain preserved. The original rerun comparator is retained: it checks historical interpreter locations against the current checkout and does not pass after relocation. Its earlier failure is not presented as a pass.

For a portable comparison of the saved runs and their historical execution receipts, use:

```
python3 validate/compare_saved_runs.py /tmp/coverage-saved-runs-new.json
python3 website/build/check_projection.py
```

The first command refuses an existing output path. It compares the 400 cohort, 400 column-matched and 100 order-statistic saved cells, checks their receipt commands/outcomes against the archival run records and verifies inputs against the distribution manifest. It also rejects 18 planted in-memory corruptions. This demonstrates consistency of archived outputs, not a new clean-environment execution or independent reproduction of the original search. All 2,039 receipt copies, including 900 rerun receipts and 1,139 validation-input receipts, replace only original project/workspace path prefixes. Original and public hashes are listed in RECEIPT_PROVENANCE.json. The eight path-only metadata/protocol copies and validation receipt copies have exact hash pairs in DISTRIBUTION_INPUTS.json; numeric cells never receive a hash exception. Private originals are unchanged.

The export checker now rejects malformed JSON, incomplete evidence IDs and non-finite derived differences. The original score values, uncertainty intervals, exploratory labels, interrupted runs and limitations are unchanged. Spoken screen-reader, OS-level motion and complete original-file reading reviews remain open.

Archived receipt-level validators retain their original expectations. Full original-byte receipt validation still uses the private originals; the portable public comparator checks the transformed copies and is labelled separately. The distribution input-pair check never changes the historical validation records or accepts changed numeric results.

Website: https://harsh-heldout-coverage-study.dhruv249983.chatgpt.site

Repository: https://github.com/Harsh23Kashyap/heldout-coverage-study
