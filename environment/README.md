# Environment setup on a fresh machine

Needs uv (tested with 0.11.31) and network access to PyPI. No compiler, no Docker, no credentials.

```
cd environment
uv sync --frozen          # Python 3.13, numpy 2.3.5, scipy 1.16.3, networkx 3.5, pytest 8.4.2 from uv.lock
cd ..
environment/.venv/bin/python -m pytest -q tests
(cd src/third_party && ../../environment/.venv/bin/python gnc_core.py)   # upstream self-tests
```

The model file src/third_party/gnc_core.py is a verbatim copy from Gated-Network-Credence at commit e9c458d (sha256 in FEASIBILITY.md). No data download is needed: the networks are generated from seeds.

Runs (each realization is one subprocess with its own gzip receipt):

```
environment/.venv/bin/python scripts/run_cohort.py baseline     # realizations 0 to 9
environment/.venv/bin/python scripts/summarize.py baseline
environment/.venv/bin/python scripts/run_cohort.py extension    # refuses unless results/freeze.json holds
environment/.venv/bin/python scripts/summarize.py extension
```

On the original laptop these go through the toolkit's `prt heavy` lock.
