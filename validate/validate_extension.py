"""Independent validator for the evaluation cohort (PROTOCOL.md, ids 100 to 109).

Reads only raw outputs (results/<dir>/r*.json, receipts, progress.jsonl), the seal and the
reported summary. Standard library only; imports nothing from src/ or scripts/. It does not
recompute matrix exponentials (PROTOCOL.md, Validation scope).

Definition used (paper and PROTOCOL.md): b* is the reported per-cell long-run consensus;
Delta = b*(p_s = 1) - b*(p_s = 0.05) at x = 0.2, per realization; 95% one-sample t interval
over the 10 realizations; paired interval on Delta_row - Delta_unnormalized.

Usage: python3 validate/validate_extension.py [run_dir] [out_json]
"""

import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T975_DF9 = 2.2621571627982053  # Student t, 0.975 quantile, 9 degrees of freedom
IDS = list(range(100, 110))
POINTS = ("E", "F")
LAPS = ("unnormalized", "row")
PS = (0.05, 0.1, 0.4, 0.6, 0.8, 1.0)
XS = ("0.05", "0.1", "0.15", "0.2")
TOL = 1e-12


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def tint(v):
    n = len(v)
    m = statistics.fmean(v)
    sd = statistics.stdev(v)
    h = T975_DF9 * sd / math.sqrt(n) if n == 10 else float("nan")
    return {"n": n, "mean": m, "sd": sd, "ci95": [m - h, m + h], "half_width": h,
            "n_positive": sum(x > 0 for x in v), "n_negative": sum(x < 0 for x in v)}


def load(run_dir):
    raw = {}
    for name in sorted(os.listdir(run_dir)):
        if name.startswith("r") and name.endswith(".json") and name[1:-5].isdigit():
            p = os.path.join(run_dir, name)
            raw[int(name[1:-5])] = {"bytes": open(p, "rb").read()}
            rp = os.path.join(run_dir, f"receipt-{name}.gz")
            raw[int(name[1:-5])]["receipt"] = json.loads(gzip.open(rp).read()) if os.path.exists(rp) else None
    return raw


def recompute(data):
    """data: {rid: parsed r*.json}. Returns the recomputed quantities keyed like the summary."""
    out = {"arms": {}}
    delta = {}
    for pt in POINTS:
        for lap in LAPS:
            cells = [c for rid in IDS for c in data[rid]["cells"] if c["point"] == pt and c["laplacian"] == lap]
            arm = {"cells": len(cells), "K_equal_1": sum(c["K"] == 1 for c in cells),
                   "settled": sum(bool(c["settled"]) for c in cells), "b_star_mean": {}}
            for ps in PS:
                for x in XS:
                    vals = [c["b_star"][x] for c in cells if c["ps"] == ps]
                    arm["b_star_mean"][f"ps={ps:g},x={x}"] = statistics.fmean(vals)
            by = {(rid, c["ps"]): c for rid in IDS for c in data[rid]["cells"] if c["point"] == pt and c["laplacian"] == lap}
            d = [by[(rid, 1.0)]["b_star"]["0.2"] - by[(rid, 0.05)]["b_star"]["0.2"] for rid in IDS]
            delta[(pt, lap)] = d
            arm["delta_x0.2"] = tint(d)
            arm["hub_weight_share"] = {f"ps={ps:g}": statistics.fmean(by[(r, ps)]["hub_weight_share"] for r in IDS) for ps in (0.05, 1.0)}
            arm["hub_weight_share"]["change"] = tint([by[(r, 1.0)]["hub_weight_share"] - by[(r, 0.05)]["hub_weight_share"] for r in IDS])
            arm["hub_source_admit_rate"] = {f"ps={ps:g}": statistics.fmean(by[(r, ps)]["hub_source_admit_rate"] for r in IDS) for ps in (0.05, 1.0)}
            out["arms"][f"{pt}/{lap}"] = arm
        out["arms"][f"{pt}/row_minus_unnormalized"] = tint([a - b for a, b in zip(delta[(pt, "row")], delta[(pt, "unnormalized")])])
    return out


def outcome(rec):
    e, f = rec["arms"]["E/row"], rec["arms"]["F/row"]
    rows = e["cells"] + f["cells"]
    unsettled = rows - e["settled"] - f["settled"]
    if max(e["delta_x0.2"]["half_width"], f["delta_x0.2"]["half_width"]) > 0.1 or unsettled > 0.05 * rows:
        return "inconclusive"
    if e["delta_x0.2"]["ci95"][0] <= 0:
        return "reversed in E"
    if f["delta_x0.2"]["ci95"][1] >= 0:
        return "lost"
    if e["delta_x0.2"]["n_positive"] >= 9 and f["delta_x0.2"]["n_negative"] >= 9:
        return "held"
    return "inconclusive"


def close(a, b, path, diffs):
    if isinstance(a, dict):
        for k in a:
            if k not in b:
                diffs.append(f"{path}.{k} missing in summary")
            else:
                close(a[k], b[k], f"{path}.{k}", diffs)
    elif isinstance(a, list):
        for i, (x, y) in enumerate(zip(a, b)):
            close(x, y, f"{path}[{i}]", diffs)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if not math.isclose(a, b, rel_tol=0, abs_tol=TOL):
            diffs.append(f"{path}: recomputed {a} vs reported {b}")
    elif a != b:
        diffs.append(f"{path}: {a} vs {b}")


def run_checks(raw, summary, seal, progress_lines, receipts=True):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("membership: ids are exactly 100..109", sorted(raw) == IDS, f"found {sorted(raw)}")
    if sorted(raw) != IDS:
        return checks, None
    data, parse_ok = {}, True
    for rid in IDS:
        try:
            data[rid] = json.loads(raw[rid]["bytes"])
        except ValueError as exc:
            parse_ok = False
            add(f"r{rid}.json parses", False, str(exc))
    if not parse_ok:
        return checks, None
    add("identity: realization_id matches file name", all(data[r]["realization_id"] == r for r in IDS),
        str([(r, data[r]["realization_id"]) for r in IDS if data[r]["realization_id"] != r]))
    add("design: N = 5000, p = 0.01, hub fraction 0.2", all((data[r]["N"], data[r]["p_edge"], data[r]["hub_fraction"]) == (5000, 0.01, 0.2) for r in IDS))
    grid = sorted((p, l, ps) for p in POINTS for l in LAPS for ps in PS)
    grid_bad = [r for r in IDS if sorted((c["point"], c["laplacian"], c["ps"]) for c in data[r]["cells"]) != grid]
    add("split: each realization has the 24 (point, Laplacian, p_s) cells once", not grid_bad, f"bad ids {grid_bad}")
    add("design: rho = -0.4 in every cell", all(c["rho"] == -0.4 for r in IDS for c in data[r]["cells"]))
    add("design: b* reported at x in {0.05, 0.1, 0.15, 0.2}", all(sorted(c["b_star"]) == sorted(XS) for r in IDS for c in data[r]["cells"]))
    if grid_bad:
        return checks, None
    bad_settle = [(r, c["point"], c["laplacian"], c["ps"]) for r in IDS for c in data[r]["cells"] if bool(c["settled"]) != (abs(c["drift"]) < 1e-6)]
    add("identity: settled flag equals |b(T) - b(2T)| < 1e-6", not bad_settle, str(bad_settle[:5]))
    rng = all(0 <= c["hub_weight_share"] <= 1 and 0 <= c["hub_source_admit_rate"] <= 1 for r in IDS for c in data[r]["cells"])
    add("range: hub weight share and admission rates in [0, 1]", rng)
    same_gate = []
    for r in IDS:
        by = {(c["point"], c["laplacian"], c["ps"]): c for c in data[r]["cells"]}
        for p in POINTS:
            for ps in PS:
                a, b = by[(p, "unnormalized", ps)], by[(p, "row", ps)]
                if (a["n_admitted"], a["hub_source_admit_rate"], a["other_source_admit_rate"]) != (b["n_admitted"], b["hub_source_admit_rate"], b["other_source_admit_rate"]):
                    same_gate.append((r, p, ps))
    add("pairing: both Laplacians see the same admitted ties (same A_IN)", not same_gate, str(same_gate[:5]))

    rcpt_bad = []
    for r in (IDS if receipts else []):
        rc = raw[r]["receipt"]
        if rc is None or rc["returncode"] != 0 or rc["timed_out"] or rc["stdout"].encode() != raw[r]["bytes"]:
            rcpt_bad.append(r)
            continue
        cmd = rc["cmd"]
        if cmd[cmd.index("--rid") + 1] != str(r) or cmd[cmd.index("--laplacians") + 1] != "unnormalized,row":
            rcpt_bad.append(r)
    add("hash: each r*.json equals its receipt stdout, exit 0, matching --rid", not rcpt_bad, f"bad ids {rcpt_bad}")
    if not receipts:
        worker_hashes = {seal["files"]["src/gated_runs.py"]}
    else:
        worker_hashes = {h for r in IDS if raw[r]["receipt"] for p, h in raw[r]["receipt"]["input_sha256"].items() if p.endswith("src/gated_runs.py")}
    add("hash: worker hash in receipts equals the sealed src/gated_runs.py", worker_hashes == {seal["files"]["src/gated_runs.py"]}, str(worker_hashes))
    if progress_lines is not None:
        add("progress: 10 lines, ids 100..109, all ok", [p["rid"] for p in progress_lines] == IDS and all(p["ok"] for p in progress_lines))

    rec = recompute(data)
    diffs = []
    close(rec["arms"], summary["arms"], "arms", diffs)
    add("recompute: every summary count, mean, interval and sign count within 1e-12", not diffs, "; ".join(diffs[:6]))
    add("summary realizations list is 100..109", summary.get("realizations") == IDS)
    rec["outcome"] = outcome(rec)
    add("primary endpoint: protocol outcome is 'held'", rec["outcome"] == "held", rec["outcome"])
    return checks, rec


def corruptions(raw):
    def swap(r):
        r = copy.deepcopy(r)
        r[100]["bytes"], r[101]["bytes"] = r[101]["bytes"], r[100]["bytes"]
        r[100]["receipt"], r[101]["receipt"] = r[101]["receipt"], r[100]["receipt"]
        return r

    def edit(r, fn):
        r = copy.deepcopy(r)
        d = json.loads(r[104]["bytes"])
        fn(d)
        r[104]["bytes"] = json.dumps(d).encode()
        return r

    def score(d):
        c = next(c for c in d["cells"] if c["point"] == "F" and c["laplacian"] == "row" and c["ps"] == 1.0)
        c["b_star"]["0.2"] += 0.01

    def label(d):
        for c in d["cells"]:
            if c["point"] == "E" and c["ps"] == 1.0:
                c["laplacian"] = {"row": "unnormalized", "unnormalized": "row"}[c["laplacian"]]

    def drop(r):
        r = copy.deepcopy(r)
        r[110] = r.pop(109)
        return r

    def cell_reorder(d):
        d["cells"].reverse()
        c = d["cells"]
        c[0]["b_star"], c[1]["b_star"] = c[1]["b_star"], c[0]["b_star"]

    return [
        ("reorder: swap the payloads of r100 and r101", swap(raw)),
        ("reorder: swap the b* vectors of two cells in r104", edit(raw, cell_reorder)),
        ("score change: F/row p_s=1 b*(0.2) in r104 + 0.01", edit(raw, score)),
        ("membership change: r109 replaced by an id outside the cohort", drop(raw)),
        ("label flip: Laplacian labels swapped for E, p_s=1 in r104", edit(raw, label)),
    ]


def main():
    run_dir = os.path.join(PKG, sys.argv[1] if len(sys.argv) > 1 else "results/extension")
    out = os.path.join(PKG, sys.argv[2] if len(sys.argv) > 2 else "results/extension-validation.json")
    summary_path = os.path.join(PKG, "results/extension-summary.json")
    summary = json.load(open(summary_path))
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))
    seal_bad = [f for f, h in seal["files"].items() if sha(os.path.join(PKG, f)) != h]
    prog = [json.loads(l) for l in open(os.path.join(run_dir, "progress.jsonl"))]
    raw = load(run_dir)
    checks, rec = run_checks(raw, summary, seal, prog)
    checks.insert(0, {"name": "hash: 8 sealed files match results/freeze.json", "ok": not seal_bad, "detail": str(seal_bad)})
    passed = all(c["ok"] for c in checks)
    ctests = []
    for name, bad in corruptions(raw):
        cks, _ = run_checks(bad, summary, seal, None)
        failed = [c["name"] for c in cks if not c["ok"]]
        # receipts=False: content checks alone must also catch the corruption
        cks2, _ = run_checks(bad, summary, seal, None, receipts=False)
        content = [c["name"] for c in cks2 if not c["ok"] and not c["name"].startswith("hash:")]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed, "caught_without_receipts": bool(content)})
    inputs = {os.path.relpath(os.path.join(run_dir, f), PKG): sha(os.path.join(run_dir, f))
              for f in sorted(os.listdir(run_dir)) if f.endswith(".json") or f.endswith(".gz") or f.endswith(".jsonl")}
    inputs["results/extension-summary.json"] = sha(summary_path)
    inputs["PROTOCOL.md"] = sha(os.path.join(PKG, "PROTOCOL.md"))
    primary = None
    if rec:
        primary = {"delta_x0.2_E_row": rec["arms"]["E/row"]["delta_x0.2"], "delta_x0.2_F_row": rec["arms"]["F/row"]["delta_x0.2"],
                   "E_row_minus_unnormalized": rec["arms"]["E/row_minus_unnormalized"],
                   "F_row_minus_unnormalized": rec["arms"]["F/row_minus_unnormalized"],
                   "outcome": rec["outcome"]}
    result = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed and all(t["rejected"] for t in ctests),
              "checks": checks, "corruption_tests": ctests, "recomputed": {"primary_endpoint": primary}}
    if out.endswith("-"):
        print(json.dumps(result, indent=1)[:4000])
    else:
        with open(out, "x") as f:
            json.dump(result, f, indent=1)
    print(json.dumps({"passed": result["passed"], "n_checks": len(checks), "n_failed": sum(not c["ok"] for c in checks),
                      "corruptions_rejected": sum(t["rejected"] for t in ctests), "corruptions": len(ctests),
                      "outcome": primary and primary["outcome"]}))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
