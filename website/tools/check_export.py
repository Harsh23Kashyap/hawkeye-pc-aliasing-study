"""Check an exported case comparison against the bundled data.json. Usage: python3 website/tools/check_export.py <export.json>"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    exp = json.load(open(path))
    data_path = next(p for p in DATA_CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if exp.get(key) != data.get(key):
            problems.append(f"{key} differs from the bundled data")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in the bundled claims")
    for name in ("run_a", "run_b"):
        run = exp.get(name)
        match = [r for r in data["rows"] if run and r["seed"] == run.get("seed") and r["alias"] == run.get("alias")]
        if len(match) != 1 or match[0] != run:
            problems.append(f"{name} is not exactly one saved run")
            continue
        if abs((run["lru_misses"] - run["hawkeye_misses"]) / run["lru_misses"] - run["gain"]) > 1e-12:
            problems.append(f"{name} gain does not equal (LRU - Hawkeye) / LRU")
    if exp.get("run_a", {}).get("seed") != exp.get("run_b", {}).get("seed"):
        problems.append("run_a and run_b come from different trace seeds")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
