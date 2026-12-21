# Exposure ledger

Every look at data or outcomes before the seal, in order.

| When (2026-12-09) | What ran | Seeds | Data seen | Outcome seen |
|---|---|---|---|---|
| 01:05 | smoke run of cpstress.run_seed, Split CP, alpha 0.05 | 999 | Diabetes, one split | yes: clean, Savage and placebo coverage for that seed |
| 01:03 to 01:13 | development slice, results/dev-slice (code before the noise-redraw field was added) | 0 to 4 | Diabetes, 5 splits | yes: all 20 cells, summarised in results/dev-slice-summary.json |
| 01:03 to 01:05 | notebook replay attempt 1, stopped before any search finished | n/a | Adult 5% sample | no: no output was written |
| 01:16 | smoke run of the updated worker, CP-MDA-Nested, alpha 0.05 | 998 | Diabetes, one split | yes: one cell, results/smoke |
| from 01:14 | notebook replay attempt 2, single BLAS thread | n/a | Adult 5% sample | yes, once it finishes: results/baseline-notebook/replay.json |

No evaluation-cohort seed (100 to 199) has been run or looked at.
