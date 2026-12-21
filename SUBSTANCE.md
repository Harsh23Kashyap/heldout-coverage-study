# Substance

## What an expert learns

In a rebuild of Savage's Diabetes conformal test (Split CP, alpha 0.05, 100 seeds), a random control that keeps Savage's own column, missing count and number of looks reaches most of Savage's held-out coverage drop. The residual is 0.59 points, seed interval [0.15, 1.04] and crossed seed-and-row interval [-0.02, 1.22], so at this scale the label-dependent row pattern is not separable from 0 without that baseline.

## Strongest objection

A stress test is meant to find a worst case, and the paper's qualitative claim holds on held-out rows: Split CP falls to 92.23% [91.54, 92.87] against a 95% target. That objection is fair, and none of these numbers says the paper's table is wrong. What they measure is how much of the drop carries to new rows in one setup, and how much of that a matched random search also produces. The setup (110 search rows, linear models, calibration rows taken from the corrupted training rows) fills in details the paper leaves unstated. A larger test set would shrink both the selection optimism (1.41 [0.93, 1.90], or 0.91 [0.43, 1.36] under the order statistic) and the noise that keeps the residual's crossed interval from clearing 0. On fresh seeds with the order statistic used end to end, the residual's seed interval is [0.07, 0.88], which has no row-level interval. So the residual may well turn out positive at a larger scale. Every interval is conditional on the one 442-row dataset. A post-hoc negative control also shows clean coverage 0.65 [0.05, 1.24] points higher on the search rows than on the exchangeable held-out rows. That gap sits inside the optimism and cancels out of the residual.

## Auditor verdict

Accept (fix round 1 audit, 14 Dec). The column-matched control is the baseline a reader would ask for, it was sealed before it was computed, and its residual of 0.59 points (crossed interval [-0.02, 1.22], 100 of 100 seeds) agrees across two implementations and a clean rerun. The result is narrow (one 442-row dataset, one method at one alpha as primary) and says so; it is not thin, because it changes what an expert can conclude from Table 7 for this setup. The earlier verdict (accept) covered the version before AMENDMENT-3.md and AMENDMENT-4.md.
