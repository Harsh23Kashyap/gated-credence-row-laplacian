# Data and licenses

| Item | Source | License | In this package |
| --- | --- | --- | --- |
| Paper, arXiv 2606.24095v2 | https://arxiv.org/abs/2606.24095 | arXiv distribution license | Not copied; the PDF and source bundle stay outside the public files |
| Model code gnc_core.py | https://github.com/RahaMasoumi/Gated-Network-Credence at e9c458d2bf1830a29cabc4b01c1ae601f1ce4508 | MIT | src/third_party/gnc_core.py, verbatim, with its license |
| Realization loop and sample_tau_delta_shared from run_trends.py | same repository and commit | MIT | adapted in src/gated_runs.py |
| Networks and beliefs | generated from seeds by the code (Erdos-Renyi, N = 5000, p = 0.01) | MIT (our code) | results/ holds the outputs; no external dataset is used |
| Results, validator and rerun records | this study | MIT (our code), outputs free to reuse | results/ |
| Python dependencies | PyPI: numpy 2.3.5, scipy 1.16.3, networkx 3.5, pytest 8.4.2 | BSD-3-Clause (numpy, scipy, networkx); MIT (pytest) | pinned in environment/uv.lock, not vendored |
| Site dependencies | npm: vite 7, typescript 5.9 | MIT (vite); Apache-2.0 (typescript) | pinned in website/package-lock.json, not vendored |

The empirical networks in the paper (Bitcoin-OTC and legislators on X) were not downloaded or used.
