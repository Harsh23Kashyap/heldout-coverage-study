# tests

`test_study.py` holds 13 unit tests of the study code (disjoint splits and cohorts, the quantile with too few scores, both pipelines with missing values, coverage at interval endpoints, the flag without missing rows, the trial log, the outcome letters, refusal to overwrite, and the seal checks). Run from the package folder: `environment/.venv/bin/python -m pytest tests -q`, which prints `13 passed`.
