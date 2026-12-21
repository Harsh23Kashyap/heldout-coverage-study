# Data and licences

| Item | Source | Licence | Where it is used |
|---|---|---|---|
| Diabetes data (442 rows, 10 features) | scikit-learn 1.3.0 `load_diabetes(scaled=False)`, bundled with the library | BSD-3-Clause (scikit-learn) | every cohort cell; matched to the paper's Diabetes set by shape only, since the paper does not name its source |
| UCI Adult data | `src/third_party/savage/data/adult.data` and `adult.test`, as bundled in github.com/lodino/savage at commit 1f787dd5; original at https://archive.ics.uci.edu/dataset/2/adult | CC BY 4.0 | the notebook replay only |
| Savage code | https://github.com/lodino/savage at commit 1f787dd5 | MIT, Copyright (c) 2025 Jiongli Zhu | `src/third_party/savage/`, verbatim |
| CP-MDA reference code | https://github.com/mzaffran/ConformalPredictionMissingValues at commit e1ff0c83 | MIT, Copyright (c) 2023 Margaux Zaffran | reimplemented in `src/cpstress.py` and `validate/recompute.py`; nothing copied |
| The paper | arXiv 2506.01230 (CC BY 4.0); PVLDB 18(11) PDF (CC BY-NC-ND 4.0) | as stated | cited and quoted only; no PDF in the public files |
| Study outputs | `results/` (cell records, receipts, summaries, validation and rerun records) | MIT, with the code | produced here |
| Website kit and fonts | tasteskill 2.5.1 (MIT); Instrument Serif and Instrument Sans (SIL OFL 1.1), subset | as stated | `website/`; details in THIRD_PARTY_NOTICES.md |

The Diabetes rows are de-identified measurements of 442 patients (age, sex, body mass index, blood pressure and six serum values; Efron, Hastie, Johnstone and Tibshirani, Annals of Statistics 2004), as distributed with scikit-learn; no row carries a name or identifier, and no new data about people was collected. Python packages are pinned in `environment/uv.lock` and installed from PyPI under their own licences; npm packages are pinned in `website/package-lock.json` and only the fonts ship in the built site.
