# Ideas

## Candidates

1. Row-normalized Laplacian (DeGroot averaging) in place of the unnormalized one, same gate, same networks. Mentioned but not used in the paper's Methods. Cost: one extra matrix exponential per cell.
2. Positive trust-distrust coupling (rho > 0). The paper covers rho from -1 to -0.01 only and names positive coupling as a limitation. Under positive coupling, high-trust sources would carry high distrust as well, which changes which ties the uncertainty gate removes. Cost: one more rho value.
3. Heterogeneous thresholds: draw (T_T, U_T) per receiver around E or F instead of one shared pair. Named as a limitation in the paper. Cost: a change to the gate only.
4. Prestige by a signal other than degree (for example a random subset of nodes labeled prestigious), to separate prestige from structural position. Cost: a new prestige score; seeding stays degree-based.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the source paper itself (arXiv 2606.24095v2), which mentions candidate 1 without running it (Methods) and lists homogeneous thresholds (candidate 3) as a limitation (Discussion). No claim of novelty beyond that statement is made.

## Chosen hypothesis

Candidate 1. Mechanism: in F the uncertainty gate removes ties sourced at high-degree nodes (they receive the highest trust and, under inverse coupling, the highest conflict), so the positively seeded hubs lose outgoing influence. That removal happens in A_IN before any dynamics, so it should not depend on how a receiver weights its admitted sources.

Prediction: under the row-normalized Laplacian, at rho = -0.4 and x = 0.2, the change in b* from p_s = 0.05 to p_s = 1 stays positive in E and negative in F.

Outcomes that can be told apart:
- Reversal held: E change > 0 and F change < 0, both 95% intervals excluding 0.
- Reversal lost: the F change interval includes 0 or lies above it while E stays positive. That would mean additive exposure is needed for the Friction-averse loss.
- Inconclusive: intervals too wide to place either change (rule in PROTOCOL.md).

Mechanism check: the hub-sourced tie admission rate and the hubs' share of the long-run weight vector w at p_s = 1 versus 0.05 in F. If the reversal holds but the hub weight share does not fall, the stated mechanism is not what carries it.
