# scripts

- run_cohort.py baseline | extension: runs realizations 0 to 9 (baseline) or 100 to 109 (extension), one subprocess each, with a gzip receipt per realization. The extension refuses to run unless the seal in results/freeze.json holds.
- summarize.py baseline | extension: means, 95% intervals and sign counts from the per-realization files.
- rerun_clean.py: the clean rerun of ids 100 to 109 into results/rerun-extension/.
