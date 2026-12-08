"""Discriminating-power check on the development slice (seeds 0 to 4). Writes results/power/power.json once."""
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
from cachesim import hawkeye_misses, lru_misses, opt_pc_bias  # noqa: E402
from traces import mixed_trace  # noqa: E402

DEV = [0, 1, 2, 3, 4]
SETS, WAYS = 32, 16


def gain(t, use_pc=True):
    lru = lru_misses(t, SETS, WAYS)
    return (lru - hawkeye_misses(t, SETS, WAYS, use_pc=use_pc)) / lru


def main():
    out_path = os.path.join(PKG, "results", "power", "power.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fh = open(out_path, "x")
    rows = []
    for s in DEV:
        t0, t1 = mixed_trace(s, alias=0.0), mixed_trace(s, alias=1.0)
        rows.append({"seed": s, "gain_a0": gain(t0), "gain_a1": gain(t1), "gain_a0_nopc": gain(t0, use_pc=False),
                     "bias_a0": opt_pc_bias(t0, SETS, WAYS), "bias_a1": opt_pc_bias(t1, SETS, WAYS)})
    d = [r["gain_a0"] - r["gain_a1"] for r in rows]
    sd = statistics.stdev(d)
    mean = statistics.mean(d)
    # paired t-test: n needed to detect a 5 point drop at two-sided alpha 0.05, power 0.8, using the dev SD
    n_needed = math.ceil(((1.96 + 0.84) * sd / 0.05) ** 2) if sd > 0 else 2
    rec = {"rows": rows, "diff_mean": mean, "diff_sd": sd, "mde_points": 0.05, "n_needed_for_mde": n_needed}
    json.dump(rec, fh, indent=1)
    fh.close()
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
