"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


IDS = range(100, 110)
POINTS = ("E", "F")
LAPLACIANS = ("row", "unnormalized")
PS = (0.05, 0.1, 0.4, 0.6, 0.8, 1.0)


def cell_view(c):
    return {"b_x02": c["b_star"]["0.2"], "hub_weight_share": c["hub_weight_share"], "hub_source_admit_rate": c["hub_source_admit_rate"],
            "K": c["K"], "settled": c["settled"], "n_admitted": c["n_admitted"]}


def realizations():
    out = []
    for rid in IDS:
        raw = json.load(open(os.path.join(PKG, "results", "extension", f"r{rid}.json")))
        assert raw["realization_id"] == rid
        rec = {"id": rid, "N": raw["N"], "p_edge": raw["p_edge"], "points": {}}
        for pt in POINTS:
            rec["points"][pt] = {}
            for lap in LAPLACIANS:
                cells = {c["ps"]: c for c in raw["cells"] if c["point"] == pt and c["laplacian"] == lap}
                assert sorted(cells) == list(PS), (rid, pt, lap)
                rows = [{"ps": ps, **cell_view(cells[ps])} for ps in PS]
                rec["points"][pt][lap] = {"rows": rows, "delta": rows[-1]["b_x02"] - rows[0]["b_x02"]}
        out.append(rec)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["realizations"] = realizations()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
