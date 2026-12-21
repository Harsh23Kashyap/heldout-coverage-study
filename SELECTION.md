# Paper selection

Checked 2026-12-09. Authorship comes from the arXiv author list and the first-page affiliations of each PDF. The publication list comes from https://bsalimi.github.io/publication.html. Licenses come from the LICENSE file at the repository head, or from its absence.

Feasibility gate: an Apple M4 Pro laptop with CPU and MPS only, free tools, no Docker, and a scale at which the reported effect still shows. The study prefers a primary experiment that runs in under an hour from pip-installable code on public data.

Substance score out of 100: scientific value (30), centrality to the professor (25), headroom for a new result (20), scale invariance (15), application and fit (10).

The paper was fixed in advance by the study brief. It is considered first and is chosen unless it fails the gate.

## 1. Stress-Testing ML Pipelines with Adversarial Data Corruption (Savage)

- Venue and year: PVLDB 18(11):4668-4681, 2025 (DOI 10.14778/3749646.3749721); arXiv 2506.01230v1, 2 Jun 2025.
- Authors: Jiongli Zhu, Geyang Xu, Felipe Lorenzi (UC San Diego), Boris Glavic (University of Illinois Chicago), Babak Salimi (UC San Diego). Salimi is author 5 of 5, the last position.
- Open access: https://arxiv.org/abs/2506.01230 and https://www.vldb.org/pvldb/vol18/p4668-zhu.pdf
- Code: https://github.com/lodino/savage, main branch at commit 1f787dd5ed47d37900606811378bf979c77c91da. MIT License, Copyright (c) 2025 Jiongli Zhu.
- Data: CSVs bundled in the repository. Adult comes from the UCI repository (CC BY 4.0). The 442-row, 10-feature "Diabetes" regression set behind the conformal prediction result matches the shape of the diabetes data bundled with scikit-learn (BSD-3-Clause package). That match is my inference, because the paper does not name the source.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: partial. The repository has the error injection templates, the TPE and beam search code, the cleaning pipelines and an example notebook with saved outputs. The conformal prediction experiment (Tables 7 and 8) has no released code, and the repository does not mention conformal prediction. CP-MDA-Nested has a public reference implementation (https://github.com/mzaffran/ConformalPredictionMissingValues, MIT), so that experiment can be rebuilt.
  - data: pass
  - compute fit: pass. The notebook's saved output shows a full beam search on a 5% Adult sample finishing in 33.94 s on the authors' machine. Diabetes has 442 rows.
  - scale: pass. The conformal result can run at the paper's own scale.
- Scores: scientific value 26, centrality 24, headroom 18, scale invariance 15, application and fit 10. Total 93.

## 2. KAIROS: Scalable Model-Agnostic Data Valuation

- Venue and year: NeurIPS 2025; arXiv 2506.23799v2.
- Authors: Jiongli Zhu, Parjanya Prashant, Alex Cloninger, Babak Salimi, all UC San Diego. Salimi is author 4 of 4.
- Open access: https://arxiv.org/abs/2506.23799
- Code: https://github.com/lodino/kairos, MIT License, Copyright (c) 2025 Jiongli Zhu.
- Data: the paper says it evaluates on "four widely used datasets, including CIFAR-10, STL-10, IMDB, and AG" News. Licenses not checked at this stage.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: pass
  - data: pass, with licenses to confirm
  - compute fit: uncertain. Image and text embeddings would need a pretrained encoder on MPS.
  - scale: uncertain
- Scores: 25, 22, 14, 10, 5. Total 76. It does not address conformal prediction or missing values.

## 3. Learning from Uncertain Data: From Possible Worlds to Possible Models

- Venue and year: NeurIPS 2024; arXiv 2405.18549v1.
- Authors: Jiongli Zhu (UC San Diego), Su Feng, Boris Glavic (University of Illinois Chicago), Babak Salimi (UC San Diego). Salimi is author 4 of 4.
- Open access: https://arxiv.org/abs/2405.18549
- Code: https://anonymous.4open.science/r/Zorro-C8F3 (cited in the paper) and https://github.com/lodino/zorro. The GitHub head (8ab1247) has no LICENSE file, so the code could be used only in private/.
- Data: UCI sets such as Auto MPG (CC BY 4.0, as the paper states).
- Gate:
  - authorship: pass
  - access: pass
  - artifact: fail for public reuse (no license)
  - data: pass
  - compute fit: pass (linear models)
  - scale: pass
- Scores: 24, 22, 14, 13, 6. Total 79.

## 4. Stress-Testing Causal Claims via Cardinality Repairs

- Venue and year: SIGMOD 2026 (DOI 10.1145/3786700); arXiv 2512.02491v2.
- Authors: Yarden Gabbay, Haoquan Guan (UC San Diego), Shaull Almagor, El Kindi Rezig, Brit Youngmann, Babak Salimi (UC San Diego). Salimi is author 6 of 6.
- Open access: https://arxiv.org/abs/2512.02491
- Code: https://anonymous.4open.science/r/SubCuRe-662F (anonymous mirror). License not checked.
- Data: public tabular sets. Licenses not checked.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: unverified license
  - data: unverified
  - compute fit: likely pass
  - scale: unknown
- Scores: 23, 20, 14, 12, 6. Total 75.

## 5. OTClean: Data Cleaning for Conditional Independence Violations using Optimal Transport

- Venue and year: SIGMOD 2024; arXiv 2403.02372v1.
- Authors: Alireza Pirhadi, Mohammad Hossein Moslemi, Alexander Cloninger (UC San Diego), Mostafa Milani, Babak Salimi (UC San Diego). Salimi is author 5 of 5.
- Open access: https://arxiv.org/abs/2403.02372
- Code: no code link found in the paper text.
- Data: COMPAS (ProPublica) and UCI sets.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: fail (no code located)
  - data: pass
  - compute fit: likely pass
  - scale: unknown
- Scores: 22, 18, 12, 10, 5. Total 67.

## 6. Causal DAG Summarization

- Venue and year: PVLDB 18, 2025 (https://www.vldb.org/pvldb/vol18/p1933-youngmann.pdf); arXiv 2504.14937v1 (full version).
- Authors: Anna Zeng, Michael Cafarella, Batya Kenig, Markos Markakis, Brit Youngmann, Babak Salimi (UC San Diego). Salimi is author 6 of 6.
- Open access: https://arxiv.org/abs/2504.14937
- Code: https://github.com/TechnionTDK/causalens. The head (0291d87) has no LICENSE file.
- Data: six real datasets named in the paper. Licenses not checked.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: fail for public reuse (no license)
  - data: unverified
  - compute fit: pass
  - scale: pass
- Scores: 22, 16, 12, 12, 3. Total 65.

## 7. Residual Skill Optimization for Text-to-SQL Ensembles

- Venue and year: arXiv preprint 2605.21792v1, 2026.
- Authors: Jiongli Zhu, Haoquan Guan, Parjanya Prajakta Prashant, Nikki Lijing Kuang, Seyedeh Baharan Khatami, Canwen Xu, Xiaodong Yu, Yingyu Lin, Zhewei Yao, Yuxiong He, Babak Salimi. Affiliations are UC San Diego and Snowflake AI Research. Salimi is author 11 of 11.
- Open access: https://arxiv.org/abs/2605.21792
- Code: no code link found in the paper text.
- Data: Text-to-SQL benchmarks.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: fail (no code located)
  - data: unverified
  - compute fit: fail (an ensemble of large language models)
  - scale: unknown
- Scores: 22, 18, 14, 6, 7. Total 67.

## 8. Scalable Out-of-distribution Robustness in the Presence of Unobserved Confounders

- Venue and year: AISTATS 2025, PMLR 258:3763-3771; arXiv 2411.19923v2.
- Authors: Parjanya Prashant, Seyedeh Baharan Khatami, Bruno Ribeiro, Babak Salimi (UC San Diego). Salimi is author 4 of 4.
- Open access: https://arxiv.org/abs/2411.19923
- Code: no code link for the authors' own method found in the paper text.
- Data: not checked.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: fail (no code located)
  - data: unverified
  - compute fit: likely pass
  - scale: unknown
- Scores: 22, 15, 12, 10, 4. Total 63.

## Chosen paper

Chosen: Savage, "Stress-Testing ML Pipelines with Adversarial Data Corruption" (PVLDB 2025, arXiv 2506.01230v1). It is the paper fixed by the study brief, and it passes the gate.

Reasons it won:

- It scores 93 of 100 against 79 for the runner-up.
- Its code is MIT licensed.
- The example notebook ships saved outputs that can be replayed exactly: clean AUC 0.8248880584260958 and worst-case AUC 0.6849320375075483 on a 5% Adult sample at a 10% missing-value budget.
- The conformal prediction result runs on 442 rows, so the paper's own scale fits this laptop.

Risk: the conformal prediction code is not released, so that table can only be matched within tolerance by a separate implementation, not replayed exactly.

Backup if the conformal rebuild fails: the released Adult notebook pipeline from this same paper. Another paper is not needed.
