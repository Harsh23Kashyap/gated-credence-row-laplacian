# Claims

Every sentence and number intended for the site or the email, with its evidence. Pointers are JSON pointers into the named file (`~1` encodes `/` in a key).

## C1 (measured, extension)

The E/F sign reversal held under the row-normalized Laplacian on 10 of 10 evaluation realizations (ids 100 to 109; Erdos-Renyi, N = 5000, p = 0.01, rho = -0.4, x = 0.2).

Evidence: `results/extension-summary.json#/arms/E~1row/delta_x0.2/n_positive`; `results/extension-summary.json#/arms/F~1row/delta_x0.2/n_negative`; `PROTOCOL.md`

Display values: 10, 100, 109, 5000, 0.01, -0.4, 0.2

## C2 (measured, extension)

In E, Delta = b*(p_s = 1) minus b*(p_s = 0.05) had mean 2.225, 95% interval 2.197 to 2.253, positive in 10 of 10 realizations.

Evidence: `results/extension-summary.json#/arms/E~1row/delta_x0.2/mean`; `results/extension-summary.json#/arms/E~1row/delta_x0.2/ci95`; `results/extension-summary.json#/arms/E~1row/delta_x0.2/n_positive`

Display values: 1, 0.05, 2.225, 95, 2.197, 2.253, 10

## C3 (measured, extension)

In F, Delta had mean -1.144, 95% interval -1.159 to -1.128, negative in 10 of 10 realizations.

Evidence: `results/extension-summary.json#/arms/F~1row/delta_x0.2/mean`; `results/extension-summary.json#/arms/F~1row/delta_x0.2/ci95`; `results/extension-summary.json#/arms/F~1row/delta_x0.2/n_negative`

Display values: -1.144, 95, -1.159, -1.128, 10

## C4 (measured, extension)

Both half-widths (0.028 and 0.015) are under the registered precision floor of 0.1, so the outcome by the protocol is held.

Evidence: `results/extension-summary.json#/arms/E~1row/delta_x0.2/half_width`; `results/extension-summary.json#/arms/F~1row/delta_x0.2/half_width`; `PROTOCOL.md`

Display values: 0.028, 0.015, 0.1

## C5 (measured, control)

Control, the paper's unnormalized Laplacian on the same realizations: E mean 2.300, 95% interval 2.271 to 2.329; F mean -0.940, 95% interval -0.957 to -0.924; expected sign in 10 of 10 each.

Evidence: `results/extension-summary.json#/arms/E~1unnormalized/delta_x0.2`; `results/extension-summary.json#/arms/F~1unnormalized/delta_x0.2`

Display values: 2.300, 95, 2.271, 2.329, -0.940, -0.957, -0.924, 10

## C6 (measured, paired comparison)

Paired row-normalized minus unnormalized: E -0.075 (interval -0.083 to -0.067), inside the plus or minus 0.2 equivalence margin; F -0.204 (interval -0.205 to -0.202), outside it, so the row-normalized F effect is about 0.2 larger in magnitude.

Evidence: `results/extension-summary.json#/arms/E~1row_minus_unnormalized/ci95`; `results/extension-summary.json#/arms/F~1row_minus_unnormalized/ci95`; `PROTOCOL.md`

Display values: -0.075, -0.083, -0.067, 0.2, -0.204, -0.205, -0.202

## C7 (measured, mechanism)

In F the hubs' (top 20% by degree) share of the long-run weight vector fell from 0.246 to 0.002 (row-normalized) and from 0.205 to 0.002 (unnormalized) as p_s went from 0.05 to 1; hub-sourced tie admission fell from 0.480 to 0.005.

Evidence: `results/extension-summary.json#/arms/F~1row/hub_weight_share`; `results/extension-summary.json#/arms/F~1unnormalized/hub_weight_share`; `results/extension-summary.json#/arms/F~1row/hub_source_admit_rate`

Display values: 20, 0.246, 0.002, 0.205, 0.05, 1, 0.480, 0.005

## C8 (measured, mechanism)

In E the row-normalized hub weight share rose from 0.272 to 0.738 and hub-sourced admission rose from 0.377 to 0.970.

Evidence: `results/extension-summary.json#/arms/E~1row/hub_weight_share`; `results/extension-summary.json#/arms/E~1row/hub_source_admit_rate`

Display values: 0.272, 0.738, 0.377, 0.970

## C9 (reproduced, baseline)

A fresh baseline on the paper's code (realizations 0 to 9) matched Fig. 3(a) at rho = -0.4: Delta +2.339 in E and -0.958 in F, expected sign in 10 of 10 each, and all 8 levels at p_s = 1 within 0.08 of the plot reading against a 0.25 tolerance.

Evidence: `BASELINE_FIDELITY.md`; `results/baseline-summary.json`

Display values: 0, 9, 3, -0.4, +2.339, 2.339, -0.958, 10, 8, 1, 0.08, 0.25

## C10 (measured, extension)

Settled in 60 of 60 cells per arm and K = 1 (one reach, the paper's condition for global consensus) in 60 of 60.

Evidence: `results/extension-summary.json#/arms/E~1row/settled`; `results/extension-summary.json#/arms/E~1row/K_equal_1`; `results/extension-summary.json#/arms/F~1row/settled`; `results/extension-summary.json#/arms/F~1row/K_equal_1`

Display values: 60, 1

## C11 (validated)

An independent standard-library validator passed 16 of 16 checks, recomputed every mean, interval and sign count within 1e-12, and rejected 5 of 5 deliberate corruptions.

Evidence: `results/extension-validation.json#/passed`; `results/extension-validation.json#/checks`; `results/extension-validation.json#/corruption_tests`

Display values: 16, 1e-12, 5

## C12 (rerun)

A clean rerun of ids 100 to 109 under both Laplacians reproduced 960 of 960 b* values within 1e-9 (largest difference 4.5e-14), and K, settled flag and admitted-tie count exactly in 240 of 240 cells.

Evidence: `results/rerun.json#/n_b_star_values_compared`; `results/rerun.json#/max_abs_b_star_difference`; `results/rerun.json#/matched`

Display values: 100, 109, 960, 1e-9, 4.5e-14, 240

## C13 (limit)

Limits: one rho (-0.4), one topology (Erdos-Renyi), points E and F only, 10 evaluation realizations against the paper's 100, horizon T = 40 for the row-normalized arm against T = 10 for the unnormalized arm, and one disclosed look at the row-normalized arm on a 1000-node smoke graph before the seal.

Evidence: `PROTOCOL.md`; `results/exposure-ledger.md`

Display values: -0.4, 10, 100, 40, 1000
