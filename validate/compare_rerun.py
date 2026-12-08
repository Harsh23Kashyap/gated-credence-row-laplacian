"""Compare the clean rerun (results/rerun-extension) with the sealed run (results/extension).

Rules from PROTOCOL.md, Rerun tolerance: every b* within 1e-9 absolute; every K and settled
flag exactly. Other per-cell numbers: n_admitted exact, shares and rates within 1e-9, drift
within 1e-9. Excluded: timings. Standard library only.
"""

import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = os.path.join(PKG, "results/extension"), os.path.join(PKG, "results/rerun-extension")
IDS = range(100, 110)
EXACT = ("K", "settled", "n_admitted")
TOL = {"b_star": 1e-9, "hub_weight_share": 1e-9, "hub_source_admit_rate": 1e-9, "other_source_admit_rate": 1e-9, "drift": 1e-9}


def key(c):
    return (c["point"], c["laplacian"], c["rho"], c["ps"])


def main():
    diffs, n_bstar, max_bstar = [], 0, 0.0
    for rid in IDS:
        a, b = (json.load(open(os.path.join(d, f"r{rid}.json"))) for d in (A, B))
        for f in ("realization_id", "N", "p_edge", "hub_fraction"):
            if a[f] != b[f]:
                diffs.append(f"r{rid}.{f}: {a[f]} vs {b[f]}")
        ca, cb = {key(c): c for c in a["cells"]}, {key(c): c for c in b["cells"]}
        if set(ca) != set(cb) or len(ca) != 24:
            diffs.append(f"r{rid}: cell sets differ")
            continue
        for k, c in ca.items():
            d = cb[k]
            for f in EXACT:
                if c[f] != d[f]:
                    diffs.append(f"r{rid}{k}.{f}: {c[f]} vs {d[f]}")
            for x, v in c["b_star"].items():
                n_bstar += 1
                dv = abs(v - d["b_star"][x])
                max_bstar = max(max_bstar, dv)
                if dv > TOL["b_star"]:
                    diffs.append(f"r{rid}{k}.b_star[{x}]: {v} vs {d['b_star'][x]}")
            for f in ("hub_weight_share", "hub_source_admit_rate", "other_source_admit_rate", "drift"):
                if abs(c[f] - d[f]) > TOL[f]:
                    diffs.append(f"r{rid}{k}.{f}: {c[f]} vs {d[f]}")
    prog = [json.loads(l) for l in open(os.path.join(B, "progress.jsonl"))]
    cache = os.path.join(PKG, "environment", "rerun-cache")
    rec = {
        "label": "clean rerun",
        "environment": "locked environment/.venv reused (no rebuild); python -B -s, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, "
                       "PYTHONPYCACHEPREFIX and XDG_CACHE_HOME at a new empty directory (environment/rerun-cache, "
                       f"{len(os.listdir(cache))} files after the run), minimal env, single-threaded BLAS",
        "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                     "./environment/.venv/bin/python -B "
                     "./scripts/rerun_clean.py",
                     "python3 -B validate/compare_rerun.py"],
        "rerun_dir": "results/rerun-extension",
        "realizations": f"{sum(p['ok'] for p in prog)} of 10 ok (ids 100 to 109), methods: row-normalized and unnormalized (control)",
        "compared": ["r*.json:realization_id,N,p_edge,hub_fraction", "cells[*].K", "cells[*].settled", "cells[*].n_admitted",
                     "cells[*].b_star[x]", "cells[*].hub_weight_share", "cells[*].hub_source_admit_rate",
                     "cells[*].other_source_admit_rate", "cells[*].drift"],
        "excluded_fields": ["seconds", "receipt seconds", "progress seconds"],
        "tolerances": {"exact": list(EXACT), **{f"{k} (absolute)": v for k, v in TOL.items()}},
        "n_b_star_values_compared": n_bstar,
        "max_abs_b_star_difference": max_bstar,
        "matched": not diffs and len(prog) == 10 and all(p["ok"] for p in prog),
        "differences": diffs[:50],
    }
    out = os.path.join(PKG, "results/rerun.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_b_star": n_bstar, "max_abs_b_star_difference": max_bstar, "n_diffs": len(diffs)}))
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
