"""Compare the clean rerun with the sealed run under PROTOCOL.md's rule: every miss count exact (tolerance 0).

Usage: python3 validate/compare_rerun.py <original_dir> <rerun_dir> <out_json> <command>
"""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDED = ["seconds"]


def load(d):
    with open(os.path.join(d, "results.json")) as f:
        return json.load(f)


def walk(a, b, path, diffs, compared):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in EXCLUDED:
                continue
            if k not in a or k not in b:
                diffs.append({"path": f"{path}/{k}", "original": a.get(k), "rerun": b.get(k)})
            else:
                walk(a[k], b[k], f"{path}/{k}", diffs, compared)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}/{i}", diffs, compared)
    else:
        compared.append(path)
        if a != b:
            diffs.append({"path": path, "original": a, "rerun": b})


def main(orig, rerun, out, command):
    a, b = load(orig), load(rerun)
    diffs, compared = [], []
    walk(a, b, "", diffs, compared)
    with open(os.path.join(orig, "progress.jsonl"), "rb") as f:
        pa = f.read()
    with open(os.path.join(rerun, "progress.jsonl"), "rb") as f:
        pb = f.read()
    if pa != pb:
        diffs.append({"path": "progress.jsonl", "original": hashlib.sha256(pa).hexdigest(), "rerun": hashlib.sha256(pb).hexdigest()})
    rel = lambda p: os.path.relpath(p, PKG)
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv, CPython 3.12.13, numpy 2.1.3 per uv.lock), no new build; "
                          "python -B -I (no bytecode written, user site and PYTHON* variables ignored); "
                          "caveat: -I also ignored PYTHONPYCACHEPREFIX, so the existing src/__pycache__ files (checked against source mtime) may have been read",
           "commands": [command],
           "original": rel(orig), "rerun_dir": rel(rerun),
           "methods_rerun": ["LRU", "Hawkeye", "Hawkeye no-PC control"],
           "compared": ["results.json every field (" + str(len(compared)) + " leaf values, 40 rows)", "progress.jsonl bytes"],
           "excluded_fields": EXCLUDED, "tolerances": {"all fields": 0},
           "matched": not diffs, "differences": diffs}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "leaves": len(compared), "differences": len(diffs)}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
