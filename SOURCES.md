# Sources

All sources below were accessed on 2026-12-09.

## Chosen paper and its versions

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Zhu, Xu, Lorenzi, Glavic, Salimi. Stress-Testing ML Pipelines with Adversarial Data Corruption | https://arxiv.org/abs/2506.01230 | arXiv v1, 2 Jun 2025, PDF sha256 67ac07f4...51f1 | CC BY 4.0 (arXiv abstract page) | full read of all 15 pages, 12 figures and 12 tables |
| Same paper, PVLDB camera-ready | https://www.vldb.org/pvldb/vol18/p4668-zhu.pdf | PVLDB 18(11):4668-4681, DOI 10.14778/3749646.3749721, sha256 9268d1a4...6326 | CC BY-NC-ND 4.0 (PVLDB policy) | checking that Tables 7 and 8 match arXiv v1 |
| Same paper, arXiv source bundle | https://arxiv.org/e-print/2506.01230v1 | v1 | CC BY 4.0 | figure files and table source |
| Savage technical report in the code repository | https://github.com/lodino/savage/blob/albert/techreport/techreport.pdf | albert branch, commit 07355aab8a27841334ee7f7f6bfb2fd371db2e55 | MIT (repository) | checking for an extended appendix; the text matches arXiv v1 |
| OpenAlex record | https://api.openalex.org/works/doi:10.14778/3749646.3749721 | fetched 2026-12-09 | CC0 metadata | volume, issue, pages, author affiliations |

## Code

| Source | URL | Commit | License | Used for |
|---|---|---|---|---|
| Savage code | https://github.com/lodino/savage | main, 1f787dd5ed47d37900606811378bf979c77c91da | MIT, Copyright (c) 2025 Jiongli Zhu | read savage.py, err_injection.py, pipelines.py, the example notebook and its saved outputs, and the Adult loader |
| Conformal prediction with missing values, reference code | https://github.com/mzaffran/ConformalPredictionMissingValues | main, e1ff0c83a4943e6468b78bfec49af64fc61c3561 | MIT, Copyright (c) 2023 Margaux Zaffran | read the split CP and CP-MDA calibration functions, which the Savage paper evaluates but does not release |
| Zaffran, Dieuleveut, Josse, Romano. Conformal Prediction with Missing Values. ICML 2023, PMLR 202:40578-40604 | https://proceedings.mlr.press/v202/zaffran23a.html | proceedings version | PMLR open access | the CP-MDA-Nested method and its stated assumption |

## Data

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Adult (Census Income), UCI Machine Learning Repository | https://archive.ics.uci.edu/dataset/2/adult | copy bundled in the Savage repository: adult.data sha256 5b002646...603d, adult.test sha256 3d91fd5d...2fe4 | CC BY 4.0 | the dataset behind the replayable notebook output |
| Diabetes data (Efron, Hastie, Johnstone, Tibshirani 2004), as bundled in scikit-learn | https://scikit-learn.org/stable/datasets/toy_dataset.html#diabetes-dataset | scikit-learn package data | BSD-3-Clause (scikit-learn) | inferred source of the paper's 442-row Diabetes regression set (shape match only) |

## Professor pages

| Source | URL | Used for |
|---|---|---|
| Personal site | https://bsalimi.github.io/ | title, affiliation, research summary |
| Research and students page | https://bsalimi.github.io/research.html | students and research line |
| Publication list | https://bsalimi.github.io/publication.html | candidate papers since 2023 and venues |
| HDSI profile | https://datascience.ucsd.edu/people/babak-salimi/ | official title |
| CSE faculty profile | https://cse.ucsd.edu/people/faculty-profiles/babak-salimi | CSE affiliation |
| CSE graduate admissions FAQ | https://cse.ucsd.edu/graduate/graduate-admissions-faq | how MS and PhD applications are evaluated |

## Candidate papers (selection only)

| Paper | URL | Code checked |
|---|---|---|
| KAIROS: Scalable Model-Agnostic Data Valuation (NeurIPS 2025) | https://arxiv.org/abs/2506.23799 | https://github.com/lodino/kairos, MIT |
| Learning from Uncertain Data: From Possible Worlds to Possible Models (NeurIPS 2024) | https://arxiv.org/abs/2405.18549 | https://github.com/lodino/zorro at 8ab1247, no LICENSE file |
| Stress-Testing Causal Claims via Cardinality Repairs (SIGMOD 2026) | https://arxiv.org/abs/2512.02491 | anonymous mirror, license not checked |
| OTClean (SIGMOD 2024) | https://arxiv.org/abs/2403.02372 | no code link found |
| Causal DAG Summarization (PVLDB 2025) | https://arxiv.org/abs/2504.14937 | https://github.com/TechnionTDK/causalens at 0291d87, no LICENSE file |
| Residual Skill Optimization for Text-to-SQL Ensembles (arXiv 2026) | https://arxiv.org/abs/2605.21792 | no code link found |
| Scalable Out-of-distribution Robustness in the Presence of Unobserved Confounders (AISTATS 2025) | https://arxiv.org/abs/2411.19923 | no code link found |

## Design-stage sources (novelty check and environment, 2026-12-09)

| Source | URL | Version or licence | Used for |
|---|---|---|---|
| Automated public review of arXiv 2506.01230 | https://pith.science/paper/2506.01230 | page read 2026-12-09 | prior statement of the noise-draw selection point |
| Zaffran et al., Conformal Prediction with Missing Values, ICML 2023 | https://proceedings.mlr.press/v202/zaffran23a.html | PMLR v202 | CP-MDA-Nested definition and validity conditions |
| Fan et al., Mask-Conditional Conformal Prediction, AISTATS 2026 | https://proceedings.mlr.press/v300/fan26a.html | PMLR v300 | novelty check |
| Yi et al., Conformal Prediction Under Nonignorable Missingness, Statistica Sinica | https://doi.org/10.5705/ss.202025.0156 | DOI | novelty check |
| Li et al., Data Poisoning Attacks against Conformal Prediction, ICML 2024 | https://proceedings.mlr.press/v235/li24l.html | PMLR v235 | novelty check |
| Zargarbashi et al., Robust Yet Efficient Conformal Prediction Sets | https://arxiv.org/abs/2407.09165 | arXiv v1 | novelty check |
| Cawley and Talbot, On Over-fitting in Model Selection, JMLR 11 (2010) | https://jmlr.org/papers/volume11/cawley10a/cawley10a.pdf | JMLR | selection-optimism background |
| Overfitting in Combined Algorithm Selection and Hyperparameter Optimization | https://ada.liacs.leidenuniv.nl/papers/SchEtAl25.pdf | PDF read 2026-12-09 | selection-optimism background |
| scikit-learn 1.3.0 bundled Diabetes data | https://scikit-learn.org/1.3/modules/generated/sklearn.datasets.load_diabetes.html | BSD-3-Clause; file hashes in FEASIBILITY.md | Target B and the extension |
| uv | https://docs.astral.sh/uv/ | 0.11.31 | environment and lockfile |
