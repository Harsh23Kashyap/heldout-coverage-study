# src

The study code. Run with the environment in `environment/` from the package folder.

- `cpstress.py`: one cell of the study. It builds the 221/110/111 split, the Split CP or CP-MDA-Nested pipeline, runs the released Savage search on the search rows, rescores the chosen corruption on the held-out rows, and runs the same-look MCAR control, the noise redraw and the label-free flag.
- `worker.py`: one (seed, method, alpha) cell as a subprocess: `worker.py <seed> <method> <alpha> <out_json>`.
- `run_cohort.py`: every cell of a cohort with one gzip receipt per cell: `run_cohort.py dev|eval <run_dir> [--workers N]`. The eval cohort checks the protocol seal first, and both cohorts refuse an existing run folder.
- `analyze.py`: per-group drops with 95% bootstrap intervals: `analyze.py <run_dir> <out_json>`.
- `replay_notebook.py`: reruns the released example notebook's searches and compares them with its saved outputs: `replay_notebook.py <out_json>`.
- `third_party/savage/`: verbatim MIT files from github.com/lodino/savage at commit 1f787dd5 (licence beside them). Not edited.

Fix round 1 (14 Dec), each under its own sealed amendment:

- `colmatch.py <stored_cell_json> <out_json>`: the column-matched random control of AMENDMENT-3.md on one stored cell (Savage's column, missing count and number of looks; uniformly random rows from RandomState(30000 + seed)), with per-row held-out hits under both quantiles.
- `run_colmatch.py <stored_run_dir> <out_run_dir> [--workers N]`: every stored cell, one subprocess and one receipt each; checks the seals and refuses an existing folder.
- `analyze_colmatch.py <stored_run_dir> <colmatch_run_dir> <out_json>`: residuals with the seed and the crossed seed-and-row intervals, and the flag-to-drop correlation.
- `worker_os.py <seed> <alpha> <out_json>`, `run_os.py <run_dir> [--alphas 0.05 ...] [--workers N]` and `analyze_os.py <run_dir> <out_json>`: the order-statistic run of AMENDMENT-4.md on seeds 200 to 299.

`run_colmatch.py` and `run_os.py` add the study toolkit to the import path by its location on the machine that ran them; elsewhere, set `PYTHONPATH` to the toolkit.
