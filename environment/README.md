# Environment

Setup on a fresh Apple-silicon Mac:

1. Install uv (https://docs.astral.sh/uv/) and the Xcode Command Line Tools. The tools provide /usr/bin/python3 3.9.6, which is the Python version the Savage notebook records.
2. `cd environment && uv sync -p /usr/bin/python3`. This installs the exact versions in `uv.lock`.
3. Check the install with `.venv/bin/python -c "import sklearn, optuna; print(sklearn.__version__, optuna.__version__)"`. It should print `1.3.0 4.0.0`.
4. Run the tests: `.venv/bin/python -m pytest ../tests -q`.

On another platform, any CPython 3.9 works with `uv sync -p 3.9`. BLAS builds differ across platforms, so the exact notebook replay may then differ in the last digits.

Runs use one BLAS thread (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`), set by `src/run_cohort.py` for each worker.

No credentials, network access or GPU are needed once the wheels are installed.
