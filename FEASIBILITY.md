# Feasibility

Checked 2026-12-05 on an Apple M4 Pro laptop (14 cores; runs are single-threaded), 26 GB free disk at the time.

## Tools and install commands used

- uv 0.11.31 (Homebrew). In environment/: `uv lock`, then `uv sync`. uv chose CPython 3.13.14.
- Pinned in environment/pyproject.toml and resolved in environment/uv.lock (10 packages): numpy 2.3.5, scipy 1.16.3, networkx 3.5 (upstream self-tests only), pytest 8.4.2.
- No npm packages and no release binaries are needed.

## Pinned inputs

| Input | Source | Revision | sha256 |
| --- | --- | --- | --- |
| src/third_party/gnc_core.py | https://github.com/RahaMasoumi/Gated-Network-Credence, Code/Long-run consensus belief/gnc_core.py | e9c458d2bf1830a29cabc4b01c1ae601f1ce4508 | 415bf58f971f74aa68736b56ab6c17f9053db5d53bd7b43ef2004bd61df9c1c6 |
| run_trends.py (read, loop mirrored in src/gated_runs.py) | same repository and path | same commit | 79a1780cbe175ddde9c012206d6f27d5a1aeea6f3cb4d5955dbb41d827276110 |
| LICENSE (MIT) | same repository | same commit | 2b036e70d92e9ae69d73663689020f6ec9aec75fed70bf64a74acfa397ac2e67 |
| environment/uv.lock | generated here | 2026-12-05 | 85f25d9a3d445bb0c72ef0b79f18ef3fc14df5d77f0c1567725192ed6ae44ce7 |

No dataset is downloaded: networks come from seeds.

## Preflight results

- Upstream self-tests (`python gnc_core.py`): "all self-tests passed", log in results/preflight/gnc_core-selftest.log (34.7 s wall).
- Package unit tests (`environment/.venv/bin/python -m pytest -q tests`): 5 passed.
- Smoke run at N = 1000, p = 0.05, one realization, both Laplacians: 0.9 s, all 48 cells settled with K = 1 (exposure recorded in results/exposure-ledger.md).
- Baseline at the paper's size (N = 5000, p = 0.01): 3.9 to 4.3 s per realization for 12 cells, 10 of 10 completed; see BASELINE_FIDELITY.md.
- Two repeated runs of the same small realization differed by about 1e-16 in b*, so the rerun tolerance is set to 1e-9, not bit equality.

## Fit

The sealed extension is 10 realizations with 24 (cell, Laplacian) pairs each; from the baseline timing that is a few minutes of compute on one core, plus any wait for the shared heavy lock. Disk use is under 10 MB.
