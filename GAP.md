# Gap analysis

Paper: Zhu, Xu, Lorenzi, Glavic, Salimi, "Stress-Testing ML Pipelines with Adversarial Data Corruption" (Savage), PVLDB 18(11), 2025, arXiv 2506.01230v1. Page numbers refer to arXiv v1.

## Demonstrated

- Savage searches for systematic corruption patterns. These are missing values, label errors or selection bias, conditioned on range predicates over a few columns and the label. The search is a beam over which columns enter the pattern (Algorithm 1), with TPE tuning the bounds and the corruption fraction (Algorithm 2). Only training data are corrupted, and the metric is scored on clean test data.
- Section 5.3.2 and Tables 7 and 8 (p11) cover conformal prediction. On the 442-row Diabetes regression data at a 30% budget, over 5 seeds, Savage-found missing values lower Split CP coverage from 96.2 ± 1.1 to 91.7 ± 2.1 at alpha 0.05, and from 80 ± 5.2 to 70.8 ± 4.4 at alpha 0.2. CP-MDA-Nested, which is designed for missing values, falls from 95 ± 2.3 to 89 ± 2.2 and from 81.6 ± 4.8 to 73.5 ± 4.2. The key takeaway reads: "Even CP approaches designed to be robust against MVs fail to maintain the coverage guarantee when MVs are systematic."
- The stated cause is that CP-MDA-Nested assumes missingness is independent of the label, and Savage's patterns condition on the label.
- Elsewhere the paper shows large AUC drops for imputers and cleaners (Figures 6 and 8, Tables 9 and 11), fairness interventions that backfire (Tables 5 and 6), and runtime figures (Table 12).
- Assumptions: the expectation in Eq. 1 is dropped "as a heuristic choice", so each candidate corruption is scored by one pipeline run on one test set. The Diabetes split sizes, base regressor and calibration source are not stated.

## Reproducible here

- Exact replay: the released notebook `savage-example.ipynb` (commit 1f787dd5) saves its outputs. These are clean AUC 0.8248880584260958 and worst AUC 0.6849320375075483 for pattern (hours, relationship, Y) on a 5% Adult sample, plus an EOD search. The code, the Adult data and the pins in the repository are enough to rerun it on this laptop in about a minute.
- Paper scale: the Diabetes data has 442 rows, so Tables 7 and 8 run at full size on CPU. One Savage search with Split CP takes about 22 s, measured on a smoke seed. The repository has no conformal code, so both CP methods are rebuilt from the paper's description and the MIT reference code of Zaffran et al. 2023. The match can only be "separately implemented", not exact.
- Not reproduced: HMDA at 3.2M rows (Table 12), and the H2O, AutoSklearn and Diffprep cleaners. They need heavy dependencies and hours of runtime, and they are not on the conformal path.

## Weakness

1. Selection on the scoring set. Savage picks the corruption that gives the lowest coverage on the same test rows that it then reports. With about 110 test rows, one coverage estimate at alpha 0.05 has a binomial SD near 2 points. The minimum over several hundred evaluated corruptions is biased downward even if no corruption had any real effect. Tables 7 and 8 report means over 5 seeds of these in-sample minima. The paper reports no held-out evaluation of the found pattern.
2. No random-corruption control at the same number of looks. The paper compares Savage with random dependency-graph search (Table 9, AUC) and with SubPop (Figure 10). For conformal coverage it gives only clean against Savage, so the share of the drop that comes from selection alone is unknown.
3. Small scale: one dataset, 5 seeds and one budget. The SDs (2.1 to 5.2 points) are as large as the alpha 0.05 drops.
4. Detection is not studied. Nothing in the paper says whether the systematic missingness could be seen from the inputs before coverage fell.
5. The conformal setup is underspecified (open questions in READ_COVERAGE.json), and the released pipelines.py imputer branch raises NameError.

## Prior work

- An automated public review of the arXiv version (https://pith.science/paper/2506.01230) raises a related point. Because TPE scores each candidate with one random noise draw, the selected corruption "is probably an overestimate of its expected value". It suggests re-evaluating selected patterns over several noise seeds. That review addresses noise-draw selection. It does not address selection on the test rows, and it ran no experiment.
- Selection-induced optimism in model selection is well studied: Cawley and Talbot, JMLR 11 (2010), https://jmlr.org/papers/volume11/cawley10a/cawley10a.pdf, and the CASH meta-overfitting study at https://ada.liacs.leidenuniv.nl/papers/SchEtAl25.pdf. I found no work that applies it to adversarial data-corruption search or to conformal stress tests.
- Conformal prediction with missing covariates: Zaffran et al., ICML 2023 (https://proceedings.mlr.press/v202/zaffran23a.html) proves marginal validity on imputed data for any missingness when calibration and test are exchangeable. Mask-conditional and nonignorable variants include https://proceedings.mlr.press/v300/fan26a.html and https://doi.org/10.5705/ss.202025.0156. None stress-tests a corruption that hits training and calibration rows but not test rows.
- Conformal poisoning attacks (Li et al., ICML 2024, https://proceedings.mlr.press/v235/li24l.html; Zargarbashi et al. 2024, https://arxiv.org/abs/2407.09165) perturb calibration data inside a norm ball. They do not use missing-value patterns and do not run held-out checks of the attack's effect.

## Outcomes

- Useful: a 95% interval for the held-out coverage drop of Savage-found patterns, set against the in-sample drop on the same seeds and against an MCAR control given the same number of looks. Each outcome below tells the authors something specific.
  - Held-out drop near the in-sample drop: the Table 7 number stands out of sample.
  - Held-out drop near zero, with in-sample drop near the control's: the table's drop is mostly selection.
  - Held-out drop between the two and clearly above the control: part of the drop is a real effect of systematic missingness, and the rest is optimism, with each share quantified.
- Tie: if the held-out drop for Savage and for the control differ by less than the equivalence margin set in PROTOCOL.md, systematic and random missingness cannot be told apart at this scale.
- Failure: if the rebuilt pipelines cannot show the paper's ordering (corrupted below clean) on the search rows, no held-out claim can be made. In that case the study reports the fidelity gap only.
