# Gap

Paper: Masoumi, Biswas and Lin, "Regimes of Influence under Trust-Distrust Gating", arXiv 2606.24095v2. Read at express depth: 20 of 31 pages read, 11 skimmed.

## Demonstrated

- A tie from source j to receiver i is kept only if net trust T_ij is at least T_T and uncertainty U_ij is at most U_T. Beliefs then follow db/dt = -L b with the unnormalized Laplacian L = D_row - A_IN, so each admitted tie adds one unit of pull.
- On ER networks (N = 5000, p = 0.01, 100 realizations), with high-degree nodes seeded with the most positive beliefs, the long-run consensus belief b* rises with prestige bias p_s at the Evaluative point E = (0.2, 0.8) and falls with p_s at the Friction-averse point F = (-0.8, 0.0) (Fig. 3(a), page 9). At rho = -0.4, x = 0.2 and p_s = 1, the figure reads about +2.3 in E and about -0.97 in F.
- Fig. 3(b) gives the account: in F, high-degree sources receive the highest trust and, under inverse coupling, the highest trust-distrust conflict, so the uncertainty gate removes their ties.
- The same E/F pattern is reported on Bitcoin-OTC (trust from ratings, distrust modeled) and a legislator follow network (both proxies), pages 14 to 15.
- Assumptions: one conflict coordinate, coupling only from inverse to weak, degree-based prestige, homogeneous thresholds, additive (unnormalized) exposure.

## Reproducible here

- The ER experiment is synthetic and the MIT code runs on one CPU core. The authors report about 25 s per realization at N = 5000 for the full 24-cell sweep; our baseline evaluates 6 of the 24 (rho, p_s) cells (rho = -0.4) at each of the two points, and took 3.9 to 4.3 s per realization (10 of 10).
- No released per-realization outputs exist for Fig. 3(a), so the check is a fresh 10-realization run at E and F (BASELINE_FIDELITY.md).
- The empirical networks ship in the repository but are out of scope at quick depth.

## Weakness

The Methods name the unnormalized Laplacian as a modeling choice ("additive social pull") and mention a row-normalized variant without using it; the Discussion lists additive-exposure dynamics among the assumptions whose alternatives "may produce different quantitative boundaries or qualitative regimes". The paper does not test the row-normalized form. Under the unnormalized form, a receiver with many admitted sources moves faster; under row normalization (DeGroot-style averaging), every receiver moves at the same rate and splits its attention across its sources. Whether the E/F sign reversal needs additive exposure, or follows from the gate alone, is open.

## Prior work

- The paper itself mentions the row-normalized variant without running it (Methods) and lists the dynamics choice as a limitation (Discussion, scope and future directions). No search of citing or later work was run at quick depth.
- The row-normalized Laplacian is the continuous-time DeGroot model; the closest paper met in the reading is this one.

## Outcomes

- Useful: under row normalization the reversal either holds (mean change in b* from p_s = 0.05 to p_s = 1 is positive in E and negative in F, with 95% intervals excluding 0) or is lost (the F change is not negative). Either answer says whether the headline result depends on additive exposure.
- Tie: the row-normalized change matches the unnormalized change within the equivalence margin in PROTOCOL.md. This says the normalization does not matter at this setting.
- Failure: the baseline does not reproduce the reported ordering, or the evaluation intervals are too wide to decide (inconclusive under PROTOCOL.md).
