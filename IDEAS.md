# Ideas

## Candidates

1. Held-out rescoring of Savage's conformal result. Savage minimises coverage on one set of test rows. The idea is to score the selected corruption, applied to the same corrupted training rows, on a second set of clean rows that the search never saw. An MCAR control with the same number of looks and the same missing count measures how much drop selection alone produces. Cost: one extra pipeline call per seed, plus one call per look for the control. It asks whether a stress-test number is reliable enough to act on.
2. A dose-response from MCAR to MNAR. Fix the missing rate and move the label dependence of missingness from 0 to 1 in steps, then measure Split CP and CP-MDA-Nested coverage on held-out rows over 50 seeds. This maps where coverage starts to fall. It needs no search, so it carries no selection bias, but it does not test the paper's own number.
3. A label-free flag. Measure how well missingness can be predicted from the other observed columns (cross-validated AUC), and check whether it rises in the corruptions that lower held-out coverage. This fits question 2, which asks how to measure what a checker misses without the correct answers. It is weak when a pattern conditions on Y alone, because the inputs then carry no trace.
4. Noise-draw re-evaluation. Re-inject the selected pattern with 10 fresh random draws of which matching rows go missing, then score each on held-out rows. This separates noise-draw selection, the point the public review makes, from test-row selection.
5. Calibration-source ablation. Draw calibration rows from clean data instead of corrupted training rows. If coverage then holds, the drop comes from broken calibration-test exchangeability, not from the model. This tests the paper's stated cause against a simpler one.
6. Budget curve. Run Savage at 5%, 10%, 20% and 30% budgets to see whether the coverage drop grows with the budget faster than the MCAR control does.

## Novelty check

Searched on 2026-12-09 for about 10 minutes (web search for papers citing or close to arXiv 2506.01230, plus conformal and missing-data work). The 5 closest:

- Automated public review of arXiv 2506.01230, https://pith.science/paper/2506.01230. It names noise-draw selection as an overestimate risk and proposes re-evaluation over seeds. It has no experiment and does not cover test-row selection (candidate 1). It is the closest prior point to candidate 4.
- Zaffran et al., "Conformal Prediction with Missing Values", ICML 2023, https://proceedings.mlr.press/v202/zaffran23a.html. It proves marginal validity on imputed data under exchangeability, and its MNAR experiments are synthetic. It has no adversarial or held-out stress test.
- Fan et al., "Mask-Conditional Conformal Prediction", AISTATS 2026, https://proceedings.mlr.press/v300/fan26a.html. It proposes methods that hold under MAR and MNAR masks. Its MNAR settings are fixed, not searched, and it does not test Savage-style corruption of training and calibration rows.
- Li et al., "Data Poisoning Attacks against Conformal Prediction", ICML 2024, https://proceedings.mlr.press/v235/li24l.html, and Zargarbashi et al., arXiv 2407.09165. These are norm-ball and label poisoning of calibration data, with no missing-value patterns and no held-out check of the attack effect.
- Cawley and Talbot, JMLR 11 (2010), https://jmlr.org/papers/volume11/cawley10a/cawley10a.pdf, and the CASH meta-overfitting study, https://ada.liacs.leidenuniv.nl/papers/SchEtAl25.pdf. Both show optimism from selecting the best of many configurations on one validation set. Neither applies this to adversarial corruption search.

I found no paper that rescored Savage's patterns on held-out rows or compared them with a same-look MCAR control. Candidate 1 is new as far as this search reached. Candidates 2 and 3 have close relatives in the conformal missing-data literature.

## Chosen hypothesis

Candidate 1, with candidates 3 and 4 as secondary measures.

Mechanism. Savage evaluates several hundred corruptions (632 on one smoke seed) and keeps the one with the lowest coverage on about 110 search rows. At alpha 0.05 one such coverage estimate has a sampling SD of about 2 points, so the kept minimum sits below its own expected value. Scoring the same corrupted pipeline on new clean rows removes that selection, because those rows are an independent draw from the same distribution.

Hypothesis: for Split CP at alpha 0.05, the held-out coverage drop of the Savage-selected corruption is smaller than its in-sample drop on the same seeds (optimism above zero).

Outcomes that can be told apart:

- A: optimism interval includes zero, inside the equivalence margin. The paper's drop generalises.
- B: optimism above zero, and the held-out drop interval excludes zero and exceeds the MCAR control's held-out drop. Part of the drop is real.
- C: optimism above zero, and the held-out drop is no larger than the control's. The drop is mostly selection.

The development slice in BASELINE_FIDELITY.md checks that the design can separate these before the seal.
