# scripts

Helpers written after the sealed run. They read a run folder and write one JSON file, and refuse to overwrite it.

- `secondary.py <run_dir> <out_json>`: share of seeds with flag AUC below 0.6, for Savage and the control, with Clopper-Pearson 95% intervals, and the 90-seed floor check.
- `flag_auc.py <run_dir> <out_json>`: mean flag AUC per group with 95% bootstrap intervals (seeds with fewer than 5 missing rows have no AUC).
- `compare_runs.py <primary_run_dir> <out_json> <other_run_dir> ...`: checks that the finished cells of the stopped runs equal the primary run on every field except `seconds`.
- `clean_gap.py <run_dir> <out_json>`: post-hoc negative control added 14 Dec (not sealed). Per group, clean search-row minus clean held-out coverage and Savage held-out minus search-row coverage, with 95% seed bootstrap intervals. Output: `results/clean-gap-posthoc.json`.
