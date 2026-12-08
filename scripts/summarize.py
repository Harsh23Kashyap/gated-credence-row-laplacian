"""Summarize a cohort directory into results/<label>-summary.json (never overwrites)."""

import argparse
import glob
import json
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

from prt import integrity  # noqa: E402

X_END = "0.2"
PS_LO, PS_HI = 0.05, 1.0


def interval(values):
    v = np.asarray(values, dtype=float)
    n = v.size
    mean = float(v.mean())
    sd = float(v.std(ddof=1)) if n > 1 else float("nan")
    half = float(stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)) if n > 1 else float("nan")
    return {"n": n, "mean": mean, "sd": sd, "ci95": [mean - half, mean + half], "half_width": half,
            "n_positive": int((v > 0).sum()), "n_negative": int((v < 0).sum())}


def load(label):
    recs = []
    for path in sorted(glob.glob(os.path.join(PKG, "results", label, "r*.json"))):
        with open(path) as f:
            recs.append(json.load(f))
    return recs


def summarize(recs):
    keys = sorted({(c["point"], c["laplacian"]) for r in recs for c in r["cells"]})
    out = {"realizations": [r["realization_id"] for r in recs],
           "seconds_per_realization": [r["seconds"] for r in recs], "arms": {}}
    deltas = {}
    for point, kind in keys:
        cells = [c for r in recs for c in r["cells"] if c["point"] == point and c["laplacian"] == kind]
        arm = {"K_equal_1": sum(c["K"] == 1 for c in cells), "settled": sum(c["settled"] for c in cells),
               "cells": len(cells), "b_star_mean": {}, "b_star_sd": {}}
        for ps in sorted({c["ps"] for c in cells}):
            for x in cells[0]["b_star"]:
                vals = [c["b_star"][x] for c in cells if c["ps"] == ps]
                arm["b_star_mean"][f"ps={ps:g},x={x}"] = float(np.mean(vals))
                arm["b_star_sd"][f"ps={ps:g},x={x}"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else None
        d, hub_lo, hub_hi, adm_lo, adm_hi = [], [], [], [], []
        for r in recs:
            by_ps = {c["ps"]: c for c in r["cells"] if c["point"] == point and c["laplacian"] == kind}
            d.append(by_ps[PS_HI]["b_star"][X_END] - by_ps[PS_LO]["b_star"][X_END])
            hub_lo.append(by_ps[PS_LO]["hub_weight_share"])
            hub_hi.append(by_ps[PS_HI]["hub_weight_share"])
            adm_lo.append(by_ps[PS_LO]["hub_source_admit_rate"])
            adm_hi.append(by_ps[PS_HI]["hub_source_admit_rate"])
        deltas[(point, kind)] = d
        arm["delta_x0.2"] = interval(d)
        arm["hub_weight_share"] = {"ps=0.05": float(np.mean(hub_lo)), "ps=1": float(np.mean(hub_hi)),
                                   "change": interval(np.subtract(hub_hi, hub_lo))}
        arm["hub_source_admit_rate"] = {"ps=0.05": float(np.mean(adm_lo)), "ps=1": float(np.mean(adm_hi))}
        out["arms"][f"{point}/{kind}"] = arm
    for point in ("E", "F"):
        if (point, "row") in deltas and (point, "unnormalized") in deltas:
            out["arms"][f"{point}/row_minus_unnormalized"] = interval(
                np.subtract(deltas[(point, "row")], deltas[(point, "unnormalized")]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    a = ap.parse_args(argv)
    recs = load(a.label)
    if not recs:
        print("no records", file=sys.stderr)
        return 2
    summary = summarize(recs)
    with integrity.open_new(os.path.join(PKG, "results", f"{a.label}-summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary["arms"], indent=1)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
