"""Run a cohort of realizations, one receipt per realization, never overwriting.

  baseline   : development slice, realizations 0..9, unnormalized Laplacian (before the seal)
  extension  : evaluation cohort from PROTOCOL.md, both Laplacians; refuses to start unless the seal holds
"""

import argparse
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)

from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
WORKER = os.path.join(PKG, "src", "gated_runs.py")

COHORTS = {
    "baseline": {"rids": list(range(0, 10)), "laplacians": "unnormalized", "sealed": False},
    "extension": {"rids": list(range(100, 110)), "laplacians": "unnormalized,row", "sealed": True},
}


def plan(label):
    c = COHORTS[label]
    out_dir = os.path.join(PKG, "results", label)
    return c, out_dir


def preflight(label):
    c, out_dir = plan(label)
    problems = []
    if c["sealed"]:
        seal_path = os.path.join(PKG, "results", "freeze.json")
        if not os.path.exists(seal_path):
            problems.append("no seal at results/freeze.json")
        else:
            problems += integrity.check_seal(PKG)
    if os.path.exists(out_dir) and os.listdir(out_dir):
        problems.append(f"{os.path.relpath(out_dir, PKG)} already has results; start a new run directory with an amendment")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("label", choices=sorted(COHORTS))
    a = ap.parse_args(argv)
    problems = preflight(a.label)
    if problems:
        for p in problems:
            print("refused:", p, file=sys.stderr)
        return 2
    c, out_dir = plan(a.label)
    os.makedirs(out_dir, exist_ok=True)
    progress = os.path.join(out_dir, "progress.jsonl")
    env = {"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    failures = 0
    for rid in c["rids"]:
        cmd = [PY, WORKER, "--rid", str(rid), "--points", "E,F", "--laplacians", c["laplacians"], "--rho", "-0.4"]
        rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, f"receipt-r{rid}.json.gz"),
                                         cwd=PKG, timeout=900, env=env, inputs=[WORKER])
        ok = rec["returncode"] == 0
        if ok:
            with integrity.open_new(os.path.join(out_dir, f"r{rid}.json")) as f:
                f.write(rec["stdout"])
        else:
            failures += 1
        integrity.append_progress(progress, {"rid": rid, "ok": ok, "seconds": rec["seconds"]})
    print(json.dumps({"label": a.label, "n": len(c["rids"]), "failures": failures}))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
