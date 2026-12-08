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
    import hashlib
    sys.path.insert(0, os.path.dirname(__file__))
    from project_data import FIELDS, RESULTS, ROW_KEYS
    res = json.load(open(os.path.join(PKG, RESULTS)))
    if data.get("results_sha256") != hashlib.sha256(open(os.path.join(PKG, RESULTS), "rb").read()).hexdigest():
        problems.append("results_sha256 differs from results file")
    for key in FIELDS:
        if data.get(key) != res[key]:
            problems.append(f"{key} differs from {RESULTS}")
    if data.get("rows") != [{k: r[k] for k in ROW_KEYS} for r in res["rows"]]:
        problems.append(f"rows differ from {RESULTS}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the data body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
