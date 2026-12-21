# Amendment 1: evaluation run interrupted by a full disk

Written 2026-12-09, after the first evaluation run stopped and before any of its cells were analysed. No sealed file changes; the seal in results/freeze.json still matches (checked with `prt.integrity.check_seal` before writing this file).

## What happened

- results/eval-run1 started 2026-12-09T01:28:20+0530 with the PROTOCOL.md Methods command.
- At 02:49:29 the laptop disk filled (several packages share it). The runner raised `OSError: [Errno 28] No space left on device` while opening the receipt for cell s157_cp_mda_nested_a0.05, and exited 1 (results/eval-run1.log).
- 233 of the 400 cells finished. All 233 have a cell JSON that parses and a receipt with return code 0. The other 167 cells never ran or never wrote output. No summary.json was written.
- The cause is the shared disk, not the code: no worker raised an error, and the stop came from the receipt write.

## Correction

- results/eval-run1 is kept as it is, with its log, and is not analysed for the primary endpoint.
- The runner has no resume and refuses an existing directory, so the full cohort (seeds 100 to 199, 400 cells) runs again, unchanged, into a new directory: results/eval-run1b. Same command as PROTOCOL.md Methods with only the run directory changed:

```
cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./src/run_cohort.py eval ./results/eval-run1b --workers 6
./environment/.venv/bin/python ./src/analyze.py ./results/eval-run1b ./results/eval-run1b-summary.json
```

- results/eval-run1b is the primary run. The full clean rerun stays as PROTOCOL.md says, into results/eval-run2.
- Extra check, no decision attached: the 233 finished cells of results/eval-run1 must match the same cells of results/eval-run1b exactly on every coverage field (timings excluded), since all randomness is seeded. Any difference is reported.
- Free disk was 19 GiB before the new run started; `prt heavy` pauses below 15 GB.

## What does not change

Cohort, seeds, methods, alphas, primary endpoint, outcome rule, margin, bootstrap settings and the 90-seed floor are as sealed.
