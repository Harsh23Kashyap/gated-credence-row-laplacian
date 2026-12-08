# Findings

Study of arXiv 2606.24095v2, "Regimes of Influence under Trust-Distrust Gating". Question: does the sign reversal in Fig. 3(a), where the long-run consensus belief b* rises with prestige bias p_s at the Evaluative point E and falls with it at the Friction-averse point F, still hold when the paper's unnormalized Laplacian is replaced by the row-normalized one? The paper mentions that form but does not run it.

## Primary result

The reversal held under the row-normalized Laplacian on 10 of 10 evaluation realizations (ids 100 to 109; Erdos-Renyi, N = 5000, p = 0.01, rho = -0.4, seed fraction x = 0.2). Delta = b*(p_s = 1) minus b*(p_s = 0.05):

- E: mean 2.225, 95% interval 2.197 to 2.253, positive in 10 of 10 realizations.
- F: mean -1.144, 95% interval -1.159 to -1.128, negative in 10 of 10 realizations.

Both half-widths (0.028 and 0.015) are under the registered precision floor of 0.1, so the outcome by the protocol is "held".

## Control

The control is the paper's unnormalized Laplacian on the same realizations, with the same admitted ties and the same initial beliefs:

- E: mean 2.300, 95% interval 2.271 to 2.329, positive in 10 of 10.
- F: mean -0.940, 95% interval -0.957 to -0.924, negative in 10 of 10.

Paired difference, row-normalized minus unnormalized:

- E: -0.075, interval -0.083 to -0.067, inside the registered equivalence margin of plus or minus 0.2.
- F: -0.204, interval -0.205 to -0.202, entirely outside the margin. The two Laplacians are not equivalent in F: the row-normalized F effect is about 0.2 larger in magnitude.

## Mechanism check

In F the hubs (top 20% of nodes by degree) lose almost all their weight as p_s goes from 0.05 to 1. Their share of the long-run weight vector falls from 0.246 to 0.002 under the row-normalized Laplacian and from 0.205 to 0.002 under the unnormalized one. Hub-sourced tie admission falls from 0.480 to 0.005. In E the row-normalized hub weight share rises from 0.272 to 0.738 and admission rises from 0.377 to 0.970. The stated mechanism predicts both directions: the gate decides which ties are admitted, and the hubs' weight follows the admitted ties under either Laplacian.

## Reproduction before the extension

A fresh baseline on the paper's code (realizations 0 to 9, a development slice kept out of the evaluation cohort) matched Fig. 3(a) at rho = -0.4 within the stated tolerance. Delta at x = 0.2 was +2.339 in E and -0.958 in F, each with the expected sign in 10 of 10 realizations. All 8 levels at p_s = 1 were within 0.08 of the plot reading, against a tolerance of 0.25.

## Checks

- Settled: 60 of 60 cells per arm, and one reach in the admitted-tie graph (K = 1, the paper's condition for global consensus) in 60 of 60.
- Independent validator (standard library only, no project imports): 16 of 16 checks pass. It recomputes every mean, interval and sign count within 1e-12 and rejects 5 of 5 deliberate corruptions.
- Clean rerun of ids 100 to 109 under both Laplacians: 960 of 960 b* values within 1e-9 (largest difference 4.5e-14), and K, settled flag and admitted-tie count exact in 240 of 240 cells. The validator also passes 16 of 16 checks on the rerun directory (results/rerun-validation.json, run 2026-12-05).

## What failed

Nothing in the registered analysis failed. The equivalence test in F did not show a tie between the two Laplacians. The reversal held, and the F effect size differs by about 0.2.

## Limits

- One trust-distrust correlation (rho = -0.4), one topology (Erdos-Renyi) and two points of the phase diagram (E and F). The paper also covers other rho values, Barabasi-Albert and modular networks and empirical networks; none were run here.
- 10 evaluation realizations against the paper's 100. The intervals are narrow, but rare realizations would be missed at this count.
- The row-normalized arm uses a horizon of T = 40 against T = 10 for the unnormalized arm, because its rates are per receiver rather than per tie. Every cell passed the settled check (drift below 1e-6 between T and 2T), but the horizons differ.
- The baseline levels were compared with values read off a plotted figure, not with released numbers; the authors release code but no per-realization outputs.
- The row-normalized arm was seen once on a 1000-node smoke graph before the seal (recorded in the exposure ledger).

## Unrun

- Other rho values, Barabasi-Albert and modular topologies, and the empirical networks: out of scope at this depth.
- A 100-realization baseline: not run; the baseline used 10.
