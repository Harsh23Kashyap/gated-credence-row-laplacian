"""Check an exported realization file against the site's data.json. Usage: python3 tools/check_export.py <export.json> [data.json]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(HERE, "..", "public", "data.json")
    data = json.load(open(data_path))
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match data.json")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in data.json")
    rec = next((r for r in data["realizations"] if r["id"] == exp.get("realization_id")), None)
    if rec is None:
        problems.append(f"realization {exp.get('realization_id')} not in data.json")
    elif exp.get("point") not in ("E", "F"):
        problems.append("point must be E or F")
    else:
        for lap in ("row", "unnormalized"):
            if exp.get(lap) != rec["points"][exp["point"]][lap]:
                problems.append(f"{lap} values differ from data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
