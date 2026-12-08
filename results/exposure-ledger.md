# Exposure ledger

Every look at outputs before the seal, so the evaluation cohort's independence can be judged.

| When (2026-12-05) | What ran | Realizations | Arms seen | Used for |
| --- | --- | --- | --- | --- |
| before the baseline | smoke run of src/gated_runs.py at N = 1000, p = 0.05 (not the paper's setting) | id 0 | unnormalized and row-normalized, E and F, rho = -0.4, all p_s | checking the code runs and settles; the row-normalized values were seen (same sign pattern as unnormalized at this small size) |
| before the baseline | unit tests, N = 300, p = 0.1 | id 3 | unnormalized and row-normalized | determinism and settled checks; values not inspected |
| baseline | scripts/run_cohort.py baseline, N = 5000, p = 0.01 | ids 0 to 9 | unnormalized only, E and F, rho = -0.4 | BASELINE_FIDELITY.md and the discriminating-power check |

The evaluation cohort (ids 100 to 109, N = 5000) is disjoint from every id above. The row-normalized arm was seen once on a 1000-node smoke graph; this is a disclosed exposure, and the hypothesis direction in IDEAS.md was written from the mechanism, with that smoke output already in view.
