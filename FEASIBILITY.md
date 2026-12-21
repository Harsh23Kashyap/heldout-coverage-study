# Feasibility

Checked 2026-12-09 on an Apple M4 Pro (14 cores, 48 GB) running macOS 26.7.3, with about 51 GiB of disk free.

## Tools and versions

| Item | Version | Source |
|---|---|---|
| Python | 3.9.6, arm64 (macOS Command Line Tools interpreter, the version the notebook records) | /usr/bin/python3 |
| uv | 0.11.31 | Homebrew |
| numpy | 1.23.4 | pinned in the Savage repository's diffprep/requirements.txt |
| pandas | 1.5.0 | same |
| scikit-learn | 1.3.0 | same |
| scipy | 1.10.1 | chosen to match scikit-learn 1.3.0 |
| optuna | 4.0.0 | the notebook does not record it; this is a guess, and the replay verdict says whether it matches |
| tqdm | 4.66.5 | |
| pytest | 8.3.3 | |

Lockfile: `environment/uv.lock` (sha256 b75e92666751812a76cecaf77d096c42febf911dfa945fc9f45cd28eeba16ce6), resolved from `environment/pyproject.toml`.

## Install commands used

```
cd environment
uv lock -p /usr/bin/python3
uv sync -p /usr/bin/python3
```

The first attempt used `uv python install 3.9`, which resolved to an x86_64 CPython 3.9.25 build. I stopped that attempt before it finished and used the arm64 system interpreter instead.

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| savage.py (verbatim, MIT) | lodino/savage@1f787dd5 | 82fc4d2265d702153999fe3c2b200220f9ec69766df7f4eabd3733ba201e80d6 |
| err_injection.py (verbatim, MIT) | same | 2799234836c457180516cfd8a8f523cc920e1faa45749caa72cfaca71681b700 |
| load_dataset.py (verbatim, MIT) | same | e8af3bbdedf48c2585fb76cd5c51f426953f6ab9a19d28155bf577414dcd273c |
| data/adult.data (UCI Adult, CC BY 4.0, bundled in the repository) | same | 5b00264637dbfec36bdeaab5676b0b309ff9eb788d63554ca0a249491c86603d |
| data/adult.test | same | 3d91fd5daaf590849ce81c856a69278088349fbf7b6e39aa3e67141d067f2fe4 |
| diabetes_data_raw.csv.gz (scikit-learn 1.3.0 bundled, BSD-3-Clause) | scikit-learn 1.3.0 wheel | a3e94cc7cea00f8a84fa5f6345203913a68efa42df18f87ddf9bead721bfd503 |
| diabetes_target.csv.gz | same | 8e53f65eb811df43c206f3534bb3af0e5fed213bc37ed6ba36310157d6023803 |
| CP-MDA reference code (read, reimplemented, not copied) | mzaffran/ConformalPredictionMissingValues@e1ff0c83 | n/a |

## Preflight

- Smoke run, seed 999, Split CP, alpha 0.05: finished in 22.0 s on an idle machine, with 632 Savage evaluations, exit 0.
- Cost of one cell on the development slice, measured with 6 parallel workers: 52 to 60 s for Split CP and about 75 s or more for CP-MDA-Nested.
- Evaluation cohort: 50 seeds x 2 methods x 2 alphas = 200 cells. At about 70 s per cell with 6 workers, that is about 40 minutes of wall time.
- Disk: the venv is under 400 MB, and results are a few MB of JSON plus gzip receipts.
- Not feasible here: the H2O, AutoSklearn and Diffprep cleaners and the 3.2M-row HMDA runs. None is on the conformal path.
