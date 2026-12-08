"""Sealed extension run: PC aliasing of scan accesses versus Hawkeye's miss reduction over LRU.

Usage: run_extension.py [out_dir]. Refuses to start if the seal is broken or out_dir already holds results.
"""
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
from cachesim import hawkeye_misses, lru_misses  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402
from traces import mixed_trace  # noqa: E402

COHORT = list(range(1000, 1008))
ALIAS = [0.0, 0.25, 0.5, 0.75, 1.0]
SETS, WAYS = 32, 16
SCAN_BASE = 1 << 30


def one(seed, alias):
    t = mixed_trace(seed, alias=alias)
    lru = lru_misses(t, SETS, WAYS)
    st = {}
    hk = hawkeye_misses(t, SETS, WAYS, stats=st)
    nopc = hawkeye_misses(t, SETS, WAYS, use_pc=False)
    scan = [f for (pc, a), f in zip(t, st["friendly"]) if a > SCAN_BASE]
    return {"seed": seed, "alias": alias, "accesses": len(t), "lru_misses": lru, "hawkeye_misses": hk,
            "nopc_misses": nopc, "gain": (lru - hk) / lru, "gain_nopc": (lru - nopc) / lru,
            "scan_friendly_rate": sum(scan) / len(scan)}


def main(out_dir):
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        sys.exit("no seal: results/freeze.json missing")
    broken = check_seal(PKG)
    if broken:
        sys.exit("seal broken: " + "; ".join(broken))
    final = os.path.join(out_dir, "results.json")
    if os.path.exists(final) or os.path.exists(os.path.join(out_dir, "progress.jsonl")):
        sys.exit(f"refusing to overwrite results in {out_dir}")
    os.makedirs(out_dir, exist_ok=True)
    fh = open_new(final)
    t0 = time.time()
    rows = []
    for seed in COHORT:
        for alias in ALIAS:
            r = one(seed, alias)
            rows.append(r)
            append_progress(os.path.join(out_dir, "progress.jsonl"), r)
    by = {(r["seed"], r["alias"]): r for r in rows}
    drop = [by[(s, 0.0)]["gain"] - by[(s, 0.25)]["gain"] for s in COHORT]
    scan_up = [by[(s, 0.25)]["scan_friendly_rate"] - by[(s, 0.0)]["scan_friendly_rate"] for s in COHORT]
    n = len(drop)
    sd = statistics.stdev(drop)
    half = 2.365 * sd / n ** 0.5
    mean = statistics.mean(drop)
    lo, hi = mean - half, mean + half
    if lo >= 0.05:
        verdict = "supported"
    elif lo >= -0.02 and hi <= 0.02:
        verdict = "tie"
    elif hi < 0.05:
        verdict = "not supported"
    else:
        verdict = "inconclusive"
    summary = {"cohort": COHORT, "alias_levels": ALIAS, "primary_drop_mean": mean, "primary_drop_sd": sd,
               "primary_ci95_half_width": half, "primary_verdict": verdict,
               "mechanism_scan_friendly_increase_mean": statistics.mean(scan_up),
               "mechanism_check_pass": statistics.mean(scan_up) >= 0.10,
               "mean_gain_by_alias": {str(a): statistics.mean(by[(s, a)]["gain"] for s in COHORT) for a in ALIAS},
               "mean_gain_nopc_by_alias": {str(a): statistics.mean(by[(s, a)]["gain_nopc"] for s in COHORT) for a in ALIAS},
               "seconds": round(time.time() - t0, 1), "rows": rows}
    json.dump(summary, fh, indent=1)
    fh.close()
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension"))
