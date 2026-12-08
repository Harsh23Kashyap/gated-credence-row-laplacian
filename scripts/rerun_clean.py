"""Clean rerun of the evaluation cohort (ids 100 to 109, both Laplacians) into results/rerun-extension/.

Uses the locked environment as it is (no rebuild). Bytecode writing and reading are off
(-B, PYTHONDONTWRITEBYTECODE=1, and PYTHONPYCACHEPREFIX at an
empty directory so existing __pycache__ files are not read), the user site is off (-s), and no cache directory is
inherited (minimal env, XDG_CACHE_HOME pointed at a fresh empty directory). The worker is
called as a subprocess with the same arguments the sealed runner uses; nothing is imported
from src/ or scripts/.
"""

import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
WORKER = os.path.join(PKG, "src", "gated_runs.py")
OUT = os.path.join(PKG, "results", "rerun-extension")


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        print("refused:", problems, file=sys.stderr)
        return 2
    if os.path.exists(OUT) and os.listdir(OUT):
        print("refused: results/rerun-extension already has results", file=sys.stderr)
        return 2
    os.makedirs(OUT, exist_ok=True)
    cache = os.path.join(PKG, "environment", "rerun-cache")
    os.makedirs(cache)  # fails if it exists, so it starts empty
    env = {"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1", "XDG_CACHE_HOME": cache,
           "PYTHONPYCACHEPREFIX": cache}
    failures = 0
    for rid in range(100, 110):
        cmd = [PY, "-B", "-s", WORKER, "--rid", str(rid), "--points", "E,F",
               "--laplacians", "unnormalized,row", "--rho", "-0.4"]
        rec = integrity.run_with_receipt(cmd, os.path.join(OUT, f"receipt-r{rid}.json.gz"),
                                         cwd=PKG, timeout=900, env=env, inputs=[WORKER])
        ok = rec["returncode"] == 0
        if ok:
            with integrity.open_new(os.path.join(OUT, f"r{rid}.json")) as f:
                f.write(rec["stdout"])
        else:
            failures += 1
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                  {"rid": rid, "ok": ok, "seconds": rec["seconds"]})
    print(json.dumps({"label": "rerun-extension", "n": 10, "failures": failures, "cache_dir": os.path.relpath(cache, PKG)}))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
