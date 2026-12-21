# Amendment 2: second evaluation run stopped by a machine restart

Written 2026-12-09 at 06:26 +0530, before any cell of results/eval-run1b was analysed. No sealed file changes; `prt.integrity.check_seal` returned no changes before this file was written.

## What happened

- results/eval-run1b started 2026-12-09T06:21:50+0530 with the AMENDMENT-1.md command.
- The laptop had restarted at 06:11:30 (kern.boottime) after the 9 Dec disk and swap stop, and the session that launched results/eval-run1b was stopped soon after it started. Its last progress line is 06:23:02. At 06:24 no runner or worker process was alive.
- 6 of the 400 cells finished (seeds 100 and 101; seed 100 for both methods, seed 101 for Split CP only). Each has a cell JSON and a receipt with return code 0. results/eval-run1b.log is empty and no summary.json was written.
- The cause is the stopped session, not the code: none of the 6 receipts records an error.

## Correction

- results/eval-run1b is kept as it is and is not analysed for the primary endpoint.
- The full cohort (seeds 100 to 199, 400 cells) runs again, unchanged, into a new directory, results/eval-run1c. Same command as PROTOCOL.md Methods with only the run directory changed:

```
cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./src/run_cohort.py eval ./results/eval-run1c --workers 6
./environment/.venv/bin/python ./src/analyze.py ./results/eval-run1c ./results/eval-run1c-summary.json
```

- results/eval-run1c is the primary run. The full clean rerun stays as PROTOCOL.md says, into results/eval-run2.
- The extra check from AMENDMENT-1.md now covers both stopped runs: every finished cell of results/eval-run1 (233) and results/eval-run1b (6) must match the same cell of results/eval-run1c exactly on every field except `seconds`. Any difference is reported.
- Free disk was 16 GiB before the new run started; the 233-cell run used 1.8 MB, so the run itself does not threaten the disk.

## What does not change

Cohort, seeds, methods, alphas, primary endpoint, outcome rule, margin, bootstrap settings and the 90-seed floor are as sealed.
