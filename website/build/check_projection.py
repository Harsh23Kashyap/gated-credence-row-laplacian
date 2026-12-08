"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    sys.path.insert(0, os.path.dirname(__file__))
    import project_data
    expected = project_data.realizations()
    if json.dumps(expected, sort_keys=True) != json.dumps(data.get("realizations"), sort_keys=True):
        problems.append("realizations differ from results/extension/r*.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))["arms"]
    for pt in ("E", "F"):
        for lap in ("row", "unnormalized"):
            mean = sum(r["points"][pt][lap]["delta"] for r in data["realizations"]) / len(data["realizations"])
            if abs(mean - summary[f"{pt}/{lap}"]["delta_x0.2"]["mean"]) > 1e-12:
                problems.append(f"{pt}/{lap} mean Delta does not match the validated summary")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    import hashlib
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
