"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RESULTS = "results/extension/results.json"
FIELDS = ["cohort", "alias_levels", "mean_gain_by_alias", "mean_gain_nopc_by_alias", "primary_drop_mean", "primary_ci95_half_width", "primary_verdict"]
ROW_KEYS = ["seed", "alias", "accesses", "lru_misses", "hawkeye_misses", "nopc_misses", "gain", "gain_nopc", "scan_friendly_rate"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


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
    res = json.load(open(os.path.join(PKG, RESULTS)))
    data["results_sha256"] = sha256(os.path.join(PKG, RESULTS))
    for key in FIELDS:
        data[key] = res[key]
    data["rows"] = [{k: r[k] for k in ROW_KEYS} for r in res["rows"]]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
