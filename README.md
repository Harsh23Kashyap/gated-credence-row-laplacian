# Gated credence check: row-normalized Laplacian

An independent study of "Regimes of Influence under Trust-Distrust Gating" (Masoumi, Biswas, Lin; arXiv 2606.24095v2), built on the authors' MIT-licensed Gated-Network-Credence code at commit e9c458d.

## Question

In Fig. 3(a) of the paper, the long-run consensus belief b* rises with prestige bias p_s at the Evaluative point E and falls with it at the Friction-averse point F. Does that sign reversal still hold when the paper's unnormalized Laplacian is replaced by the row-normalized one? The paper mentions that form but does not run it.

## Finding

Delta = b*(p_s = 1) minus b*(p_s = 0.05), at seed fraction x = 0.2, on 10 evaluation realizations (ids 100 to 109; Erdos-Renyi, N = 5000, p = 0.01, rho = -0.4):

| Point | Row-normalized (extension) | Unnormalized (control) | Paired difference |
| --- | --- | --- | --- |
| E | 2.225 [2.197, 2.253], positive in 10 of 10 | 2.300 [2.271, 2.329], positive in 10 of 10 | -0.075 [-0.083, -0.067], inside the 0.2 margin |
| F | -1.144 [-1.159, -1.128], negative in 10 of 10 | -0.940 [-0.957, -0.924], negative in 10 of 10 | -0.204 [-0.205, -0.202], outside the 0.2 margin |

Brackets are 95% intervals. The reversal held. In F the two Laplacians are not equivalent: the row-normalized effect is about 0.2 larger in magnitude. FINDINGS.md has the full account; CLAIMS.md and claims.json give each claim with its evidence pointer.

## What was done

- Reproduced: a fresh baseline on the paper's code (realizations 0 to 9) matched Fig. 3(a) at rho = -0.4 within the stated tolerance; all 8 levels at p_s = 1 were within 0.08 of the plot reading (tolerance 0.25). Label: actual local execution.
- Extended and measured: the row-normalized arm and the unnormalized control on ids 100 to 109, after the protocol was sealed (results/freeze.json). Labels: locally frozen, actual local execution.
- Checked: a separately written validator passes 16 of 16 checks and rejects 5 of 5 deliberate corruptions (separately implemented local validation). A clean rerun matched 960 of 960 b* values within 1e-9 (clean rerun), and the same validator passes 16 of 16 checks on the rerun directory (results/rerun-validation.json).
- Application: website/ is a static page where a reader picks a realization and a point and sees the six p_s rows under both Laplacians, the paired difference, the hub weight share and the settled and K checks, with an export. Label: locally QA checked (39 of 39 QA checks); awaiting deployment.

## Install and run

Needs uv and Python 3.13 (pinned in environment/uv.lock).

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 -B validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"
python3 -B validate/validate_extension.py results/rerun-extension "$(mktemp -d)/rerun-validation.json"
```

validate/compare_rerun.py writes results/rerun.json once and refuses to overwrite it.

The full runs took 4.03 to 4.19 seconds per realization on a laptop in the extension run:

```
environment/.venv/bin/python scripts/run_cohort.py baseline
environment/.venv/bin/python scripts/run_cohort.py extension
environment/.venv/bin/python scripts/summarize.py extension
environment/.venv/bin/python -B scripts/rerun_clean.py
```

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

## Limits

- One trust-distrust correlation (rho = -0.4), one topology (Erdos-Renyi) and two phase points (E and F).
- 10 evaluation realizations against the paper's 100.
- The row-normalized arm uses horizon T = 40 against T = 10 for the control; every cell passed the settled check (drift below 1e-6 between T and 2T).
- Baseline levels were compared with values read off the plotted figure, since no per-realization outputs are released.
- The row-normalized arm was run once on a 1000-node smoke graph before the seal (results/exposure-ledger.md).

## Evidence labels

actual local execution, locally frozen, separately implemented local validation, clean rerun, locally QA checked, awaiting deployment. Not run: other rho values and topologies, a 100-realization baseline.

## Licenses and credits

Our code is MIT (LICENSE). src/third_party/gnc_core.py is a verbatim copy of the authors' file under their MIT license; see THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Built by Harsh Kashyap. An independent study, not affiliated with or endorsed by the paper's authors or the University of Pittsburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
