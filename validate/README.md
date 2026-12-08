# validate

Written separately from src/ and scripts/; standard library only.

- validate_extension.py [run_dir] [out_json]: 16 checks over the raw per-realization files, receipts, seal and summary, plus 5 corruption tests. Pass an output path outside results/ to avoid overwriting the saved record.
- compare_rerun.py: compares results/rerun-extension/ with results/extension/ and writes results/rerun.json once (it refuses to overwrite).
