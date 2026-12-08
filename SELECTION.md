# Paper selection

Speed-first shortlist (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidates came from the arXiv author listing for "Yu-Ru Lin" (export.arxiv.org API, 40 entries, checked 2026-12-05), filtered to recent network or polarization work with no LLM generation.

## Candidate 1: Regimes of Influence under Trust-Distrust Gating

- Venue and year: arXiv preprint 2606.24095, v2 (revised manuscript, 2026)
- Authors: Razieh Masoumi, Ahana Biswas, Yu-Ru Lin (last author). All three list "School of Computing and Information, University of Pittsburgh" on the paper's first page and in the repository CITATION.cff. The author contributions paragraph (page 27) says YRL designed the research and the overall study methodology.
- Open access: https://arxiv.org/abs/2606.24095 (PDF 31 pages; Supplementary Information 23 pages as an ancillary file)
- Code: https://github.com/RahaMasoumi/Gated-Network-Credence, commit e9c458d2bf1830a29cabc4b01c1ae601f1ce4508 (2026-08-22). LICENSE file read: MIT, copyright 2026 Razieh Masoumi. Archived at Zenodo DOI 10.5281/zenodo.22063434.
- Data: the primary experiment uses synthetic Erdos-Renyi networks generated in code (no external data, no user posts). The two empirical networks ship inside the MIT repository: Bitcoin-OTC ratings (5,881 nodes, 35,592 ratings; originally from the Stanford SNAP collection, which states no formal license) and a U.S. state legislator follow network (3,152 nodes, 107,785 ties, derived from Twitter/X). Neither empirical set is needed for the primary run.

### Feasibility gate
- Authorship: pass (professor is last author and designed the research).
- Access: pass (arXiv PDF and LaTeX source downloaded).
- Artifact: pass (MIT code, pure Python; requirements are numpy, scipy, networkx, matplotlib, all from pip; no compiled toolchain).
- Data: pass (synthetic networks for the primary result).
- Compute fit: pass. The repository README states about 25 s per realization on one core at N = 5000 for the ER trend run (Code/Long-run consensus belief/README.md). The paper uses 100 realizations; 10 realizations at the two regime points E and F is about 2 x 10 x 25 s = 8 minutes on one core, so a run plus a clean rerun fits in about 16 minutes. These are the authors' cluster timings, not measured here; a laptop timing is unrun.
- Scale: the effect in Fig. 3(a) is large relative to its error bars (at rho = -0.4, x = 0.2, read off the plot: b* near +2.3 in E and near -0.97 in F at p_s = 1, with error bars far smaller than the gap), so 10 realizations, or N reduced to 2000 with mean degree held near 50, should still show the sign reversal.
- Result: PASS.

### Substance scores
- Scientific value 30: 23. A clear mechanistic claim (sign reversal of the hub contribution between two gating regimes) with an analytic spectral account.
- Centrality 25: 22. The hub-periphery reversal is the paper's headline result and its main figure.
- Headroom 20: 15. The paper itself names untested alternatives: row-normalized Laplacian, other conflict functions, positive coupling, heterogeneous thresholds.
- Scale invariance 15: 12. Single realizations already separate the regimes in the authors' plots; ER at reduced N keeps the degree structure.
- Application and fit 10: 9. Polarization and network influence, matching her computational social science focus; no identifiable user content.
- Total: 81 of 100.

## Candidate 2: Joint Trust-Distrust Structure Shapes Belief Propagation and Collective Dynamics

- Venue and year: arXiv preprint 2610.14565 v1 (2026), 18 pages, 9 figures
- Authors: Mozhgan Khanjanianpak, Yu-Ru Lin (last author). Affiliations not checked because the candidate stopped at the artifact check.
- Open access: https://arxiv.org/abs/2610.14565
- Code: no repository, Zenodo, OSF or GitHub link found in the arXiv LaTeX source (searched every file in the source bundle).
- Feasibility gate: FAIL on artifact (no released code). Not scored further, per the speed-first rule.

## Chosen paper

Chosen paper: Regimes of Influence under Trust-Distrust Gating (arXiv 2606.24095 v2). It is the first candidate that passed the gate: MIT pip-installable code, synthetic data for the primary result, and an estimated primary run of about 8 minutes on one CPU core. The result to reproduce is Fig. 3(a): the long-run consensus belief b* against prestige bias p_s on ER networks in the Evaluative regime (T_T, U_T) = (0.2, 0.8) and the Friction-averse regime (-0.8, 0.0).
