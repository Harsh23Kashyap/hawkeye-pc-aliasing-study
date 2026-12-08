"""Development-slice baseline (seeds 0 to 4). Writes results/baseline/baseline.json once; refuses to overwrite."""
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
from cachesim import belady_misses, hawkeye_misses, lru_misses, optgen_hits, opt_pc_bias  # noqa: E402
from traces import FIGURE6, mixed_trace, random_trace  # noqa: E402

DEV = [0, 1, 2, 3, 4]
SETS, WAYS = 32, 16


def main():
    out_path = os.path.join(PKG, "results", "baseline", "baseline.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fh = open(out_path, "x")
    t0 = time.time()
    rec = {"dev_seeds": DEV, "sets": SETS, "ways": WAYS}
    rec["B1"] = {"optgen_hits": optgen_hits(FIGURE6, 1, 2), "belady_hits": 12 - belady_misses(FIGURE6, 1, 2)}
    b2 = []
    for s in DEV:
        t = random_trace(s)
        b2.append({"trace": f"random-{s}", "optgen_hits": optgen_hits(t, 8, 4), "belady_hits": len(t) - belady_misses(t, 8, 4)})
        t = mixed_trace(s, alias=0.0)
        b2.append({"trace": f"mixed-{s}", "optgen_hits": optgen_hits(t, SETS, WAYS), "belady_hits": len(t) - belady_misses(t, SETS, WAYS)})
    rec["B2"] = b2
    b3 = {}
    for mult in (1, 2, 4, 8, 16):
        errs = []
        for s in DEV:
            t = mixed_trace(s, alias=0.0)
            opt = belady_misses(t, SETS, WAYS)
            errs.append((belady_misses(t, SETS, WAYS, window=mult * WAYS) - opt) / opt)
        b3[f"{mult}x"] = {"per_seed": errs, "mean": statistics.mean(errs)}
    rec["B3"] = b3
    b4 = []
    for s in DEV:
        t = mixed_trace(s, alias=0.0)
        f = mixed_trace(s, hot_frac=0.5, scan_share=0.0)
        b4.append({"seed": s, "mixed_lru": lru_misses(t, SETS, WAYS), "mixed_hawkeye": hawkeye_misses(t, SETS, WAYS),
                   "mixed_opt": belady_misses(t, SETS, WAYS), "mixed_pc_bias": opt_pc_bias(t, SETS, WAYS),
                   "friendly_lru": lru_misses(f, SETS, WAYS), "friendly_hawkeye": hawkeye_misses(f, SETS, WAYS)})
    rec["B4"] = b4
    rec["seconds"] = round(time.time() - t0, 1)
    json.dump(rec, fh, indent=1)
    fh.close()
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
