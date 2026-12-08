# Baseline fidelity

Written on 2026-12-05 before the baseline ran. The Verdict section is filled after the run.

## Reported

Fig. 3(a), page 9 of arXiv 2606.24095v2: long-run consensus belief b* against prestige bias p_s on Erdos-Renyi networks (N = 5000, p = 0.01, 100 realizations, error bars +/- 1 SD), at the Evaluative point E, (T_T, U_T) = (0.2, 0.8), and the Friction-averse point F, (-0.8, 0.0). The authors release code but no per-realization outputs for this figure, so there is nothing to replay; the baseline is a small fresh run.

Values read off the figure image (plot reading, about +/- 0.1 of reading error), rho = -0.4:

| Point | x | b* at p_s = 0.05 | b* at p_s = 1 |
| --- | --- | --- | --- |
| E | 0.05 | near 0 | about 0.6 |
| E | 0.10 | near 0 | about 1.2 |
| E | 0.15 | near 0 | about 1.8 |
| E | 0.20 | near 0 | about 2.3 |
| F | 0.05 | near 0 | about -0.25 |
| F | 0.10 | near 0 | about -0.5 |
| F | 0.15 | near 0 | about -0.74 |
| F | 0.20 | near 0 | about -0.97 |

Reported ordering: in E, b* rises with p_s; in F, b* falls with p_s.

## Ours

- Same model code (gnc_core.py at commit e9c458d, unchanged), same seeds (SeedSequence([20260819, r])), same N = 5000 and p = 0.01, same horizon T = 10 and settled check.
- 10 realizations (ids 0 to 9) instead of 100. These 10 ids are the development slice and are never part of the evaluation cohort.
- Only rho = -0.4 is evaluated. All four rho values are still drawn in the authors' order so the trust streams match their run; the other three are skipped after drawing.
- All six p_s values and all four x values.
- Our own realization loop (src/gated_runs.py) mirrors run_trends.py and writes JSON instead of pickle.

## Tolerance

Stated before running:

1. Ordering: b*(p_s = 1) minus b*(p_s = 0.05) at x = 0.2 is positive in E and negative in F in at least 9 of 10 realizations.
2. Level: the 10-realization mean of b* at p_s = 1 is within 0.25 of the plot reading for each of the 8 (point, x) rows above.
3. Consensus: K = 1 in every cell, as the authors' diagnostics report for ER at E and F.

All three hold: within tolerance. Ordering holds but a level misses: the shape is reproduced and the level gap is reported. Ordering fails: the baseline fails and no extension is sealed on top of it.

## Verdict

Ran 2026-12-05 (actual local execution): `scripts/run_cohort.py baseline` through prt heavy, 10 of 10 realizations exited 0, receipts in results/baseline/receipt-r*.json.gz, summary in results/baseline-summary.json. Worker time 3.9 to 4.3 s per realization for 12 cells (the job waited about 29 minutes for the heavy lock first).

| Point | x | Reported at p_s = 1 (plot reading) | Ours, mean of 10 (SD) | Gap |
| --- | --- | --- | --- | --- |
| E | 0.05 | about 0.6 | 0.608 (0.056) | +0.01 |
| E | 0.10 | about 1.2 | 1.238 (0.053) | +0.04 |
| E | 0.15 | about 1.8 | 1.827 (0.045) | +0.03 |
| E | 0.20 | about 2.3 | 2.381 (0.051) | +0.08 |
| F | 0.05 | about -0.25 | -0.265 (0.055) | -0.02 |
| F | 0.10 | about -0.5 | -0.517 (0.055) | -0.02 |
| F | 0.15 | about -0.74 | -0.762 (0.062) | -0.02 |
| F | 0.20 | about -0.97 | -1.017 (0.055) | -0.05 |

At p_s = 0.05 our means lie between -0.06 and +0.04 for all 8 rows (reported: near 0).

1. Ordering: Delta = b*(1) - b*(0.05) at x = 0.2 was positive in 10 of 10 realizations in E (mean 2.339, 95% interval 2.307 to 2.372) and negative in 10 of 10 in F (mean -0.958, interval -0.980 to -0.935). Pass.
2. Level: all 8 gaps are at most 0.08 in absolute value, inside the 0.25 tolerance. Pass.
3. Consensus: K = 1 in 60 of 60 cells at E and 60 of 60 at F; all 120 cells settled. Pass.

Verdict: within tolerance. The reported ordering and levels of Fig. 3(a) at rho = -0.4 are reproduced on 10 of the paper's 100 realization seeds.

Mechanism readout from the same run: in F the hub-sourced tie admission rate (top 20% of nodes by degree as sources) fell from 0.482 at p_s = 0.05 to 0.005 at p_s = 1, and the hubs' share of the long-run weight vector fell from 0.206 to 0.002. In E the admission rate rose from 0.375 to 0.969 and the weight share from 0.226 to 0.718. This matches the paper's Fig. 3(b) account.

## Discriminating-power check

On the development slice the SD of Delta across realizations is 0.045 (E) and 0.031 (F), against means of 2.339 and -0.958, so effect to SD ratios are about 52 and 31. The design shows the paper's ordering in every single realization. For the extension the precision floor is a 95% half-width of at most 0.1 on Delta. Allowing the row-normalized arm an SD up to 3 times the larger observed value (0.135), 10 realizations give a half-width of 0.097 and 9 give 0.104, so the evaluation cohort was cut from a planned 30 to 10 realizations (ids 100 to 109) before the seal. Recorded in PROTOCOL.md.
