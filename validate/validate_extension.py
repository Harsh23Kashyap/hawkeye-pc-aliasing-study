"""Independent validator for the sealed extension run.

Reads only raw outputs (results/extension/results.json, progress.jsonl), PROTOCOL.md and the seal.
Recomputes every gain, the primary endpoint, its CI and verdict, the mechanism check and the
secondary means from the per-row miss counts. Imports no producer module.

Usage: python3 validate/validate_extension.py [results_dir] [out_json]
"""
import copy
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# fixed by PROTOCOL.md
COHORT = list(range(1000, 1008))
ALIAS = [0.0, 0.25, 0.5, 0.75, 1.0]
ACCESSES = 60000
T975_7 = 2.365
TARGET = 0.05
TIE = 0.02
MECH = 0.10
FLOOR = 6
EPS = 1e-12


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def close(a, b):
    return isinstance(a, (int, float)) and abs(a - b) <= EPS


def verdict(lo, hi):
    if lo >= TARGET:
        return "supported"
    if lo >= -TIE and hi <= TIE:
        return "tie"
    if hi < TARGET:
        return "not supported"
    return "inconclusive"


def validate(res, progress):
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows = res.get("rows", [])
    ck("cohort matches protocol", res.get("cohort") == COHORT, str(res.get("cohort")))
    ck("alias levels match protocol", res.get("alias_levels") == ALIAS, str(res.get("alias_levels")))
    expected = [(s, a) for s in COHORT for a in ALIAS]
    got = [(r.get("seed"), r.get("alias")) for r in rows]
    ck("40 rows, seed-major alias-minor order, no duplicates", got == expected, f"{len(got)} rows")
    ck("progress.jsonl equals results rows, same order", progress == rows, f"{len(progress)} progress lines")

    by = {}
    ok_counts = ok_gain = True
    for r in rows:
        lru, hk, npc, n = r.get("lru_misses"), r.get("hawkeye_misses"), r.get("nopc_misses"), r.get("accesses")
        if not all(isinstance(x, int) for x in (lru, hk, npc, n)) or n != ACCESSES or not (0 < lru <= n and 0 <= hk <= n and 0 <= npc <= n):
            ok_counts = False
            continue
        g, gn = (lru - hk) / lru, (lru - npc) / lru
        if not (close(r.get("gain"), g) and close(r.get("gain_nopc"), gn)):
            ok_gain = False
        fr = r.get("scan_friendly_rate")
        if not (isinstance(fr, (int, float)) and 0 <= fr <= 1):
            ok_counts = False
        by[(r.get("seed"), r.get("alias"))] = {"g": g, "gn": gn, "lru": lru, "npc": npc, "fr": fr}
    ck("counts are integers, accesses 60000, misses within 0..accesses", ok_counts)
    ck("row gains recomputed from miss counts", ok_gain)
    if set(by) != set(expected):
        ck("all seed by alias cells present", False)
        return checks, {}

    # identities: LRU and the no-PC control ignore the PC, alias changes only the PC
    ck("LRU misses identical across alias per seed", all(len({by[(s, a)]["lru"] for a in ALIAS}) == 1 for s in COHORT))
    ck("no-PC misses identical across alias per seed", all(len({by[(s, a)]["npc"] for a in ALIAS}) == 1 for s in COHORT))

    drop = [by[(s, 0.0)]["g"] - by[(s, 0.25)]["g"] for s in COHORT]
    up = [by[(s, 0.25)]["fr"] - by[(s, 0.0)]["fr"] for s in COHORT]
    m, s_ = mean(drop), sd(drop)
    half = T975_7 * s_ / math.sqrt(len(drop))
    v = verdict(m - half, m + half)
    same_dir = sum(1 for d in drop if (d > 0) == (m > 0) and d != 0)
    mech = mean(up)
    gains = {str(a): mean([by[(s, a)]["g"] for s in COHORT]) for a in ALIAS}
    gains_np = {str(a): mean([by[(s, a)]["gn"] for s in COHORT]) for a in ALIAS}
    first_worse = next((a for a in ALIAS if gains[str(a)] < 0), None)

    ck("primary_drop_mean", close(res.get("primary_drop_mean"), m), f"{m:.6f}")
    ck("primary_drop_sd", close(res.get("primary_drop_sd"), s_), f"{s_:.6f}")
    ck("primary_ci95_half_width", close(res.get("primary_ci95_half_width"), half), f"{half:.6f}")
    ck("primary_verdict", res.get("primary_verdict") == v, v)
    ck("discordant-pair floor (at least 6 of 8 same direction)", same_dir >= FLOOR, f"{same_dir} of {len(drop)}")
    ck("mechanism mean", close(res.get("mechanism_scan_friendly_increase_mean"), mech), f"{mech:.6f}")
    ck("mechanism_check_pass", res.get("mechanism_check_pass") is (mech >= MECH))
    ck("mean_gain_by_alias", set(res.get("mean_gain_by_alias", {})) == set(gains) and all(close(res["mean_gain_by_alias"][k], gains[k]) for k in gains))
    ck("mean_gain_nopc_by_alias", set(res.get("mean_gain_nopc_by_alias", {})) == set(gains_np) and all(close(res["mean_gain_nopc_by_alias"][k], gains_np[k]) for k in gains_np))

    rec = {"primary_endpoint": m, "primary_sd": s_, "primary_ci95": [m - half, m + half], "primary_verdict": v,
           "seeds_same_direction": f"{same_dir} of {len(drop)}", "per_seed_drop": dict(zip(map(str, COHORT), drop)),
           "mechanism_scan_friendly_increase_mean": mech, "mechanism_check_pass": mech >= MECH,
           "mean_gain_by_alias": gains, "mean_gain_nopc_by_alias": gains_np,
           "first_alias_hawkeye_worse_than_lru": first_worse}
    return checks, rec


def corruptions(res, progress):
    def reorder(r, p):
        r["rows"][0], r["rows"][1] = r["rows"][1], r["rows"][0]

    def score_change(r, p):
        r["rows"][3]["hawkeye_misses"] += 1
        p[3]["hawkeye_misses"] += 1

    def score_change_consistent(r, p):
        # change a count and its gain together; only the summary recomputation can catch it
        row = r["rows"][1]
        row["hawkeye_misses"] -= 50
        row["gain"] = (row["lru_misses"] - row["hawkeye_misses"]) / row["lru_misses"]
        p[1] = copy.deepcopy(row)

    def membership_drop(r, p):
        del r["rows"][7]
        del p[7]

    def membership_swap_seed(r, p):
        for x in (r["rows"][0], p[0]):
            x["seed"] = 999

    def label_flip_verdict(r, p):
        r["primary_verdict"] = "not supported"

    def label_flip_alias(r, p):
        for rows in (r["rows"], p):
            rows[0]["alias"], rows[1]["alias"] = rows[1]["alias"], rows[0]["alias"]

    def label_flip_mechanism(r, p):
        r["mechanism_check_pass"] = not r["mechanism_check_pass"]

    out = []
    for name, fn in [("reorder two rows", reorder), ("change one Hawkeye miss count", score_change),
                     ("change a miss count and its row gain together", score_change_consistent),
                     ("drop one row", membership_drop), ("replace a cohort seed with 999", membership_swap_seed),
                     ("flip primary verdict label", label_flip_verdict), ("swap alias labels of two rows", label_flip_alias),
                     ("flip mechanism pass flag", label_flip_mechanism)]:
        r, p = copy.deepcopy(res), copy.deepcopy(progress)
        fn(r, p)
        c, _ = validate(r, p)
        failed = [x["name"] for x in c if not x["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    return out


def main(rdir, out):
    rpath, ppath = os.path.join(rdir, "results.json"), os.path.join(rdir, "progress.jsonl")
    with open(rpath) as f:
        res = json.load(f)
    with open(ppath) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    checks, rec = validate(res, progress)

    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    bad = [p for p, h in seal["files"].items() if sha(os.path.join(PKG, p)) != h]
    checks.append({"name": "seal hashes recomputed (8 files)", "ok": not bad, "detail": ", ".join(bad) or f"{len(seal['files'])} of {len(seal['files'])} match"})

    ct = corruptions(res, progress)
    rel = lambda p: os.path.relpath(p, PKG)
    record = {"validator": "validate/validate_extension.py",
              "inputs": {rel(rpath): sha(rpath), rel(ppath): sha(ppath), "PROTOCOL.md": sha(os.path.join(PKG, "PROTOCOL.md"))},
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ct),
              "checks": checks, "corruption_tests": ct, "recomputed": rec,
              "scope": "synthetic traces of PROTOCOL.md only; scan_friendly_rate is taken as reported per row and not recomputed"}
    if out:
        with open(out, "x") as f:
            json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in ct)} of {len(ct)}",
                      "primary": rec.get("primary_endpoint"), "verdict": rec.get("primary_verdict")}, indent=1))
    return record["passed"]


if __name__ == "__main__":
    rdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension")
    out = sys.argv[2] if len(sys.argv) > 2 else None
    sys.exit(0 if main(rdir, out) else 1)
