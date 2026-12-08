"""Seeded synthetic traces: a reused hot set interleaved with a never-reused scan.

alias is the probability that a scan access is issued by one of the hot-set PCs instead of a scan PC,
which lowers how well a PC predicts OPT's decision for the lines it touches.
"""
import random

FIGURE6 = [(1, ord(a)) for a in "A B B C D E A F D E F C".split()]


def mixed_trace(seed, n=60000, num_sets=32, ways=16, hot_frac=0.75, scan_share=0.5, alias=0.0,
                hot_pcs=8, scan_pcs=8):
    rng = random.Random(seed)
    hot_lines = int(hot_frac * num_sets * ways)
    hot = [rng.randrange(1 << 20) * num_sets + (i % num_sets) for i in range(hot_lines)]
    next_scan = 1 << 30
    out = []
    for _ in range(n):
        if rng.random() < scan_share:
            next_scan += 1
            pc = rng.randrange(hot_pcs) if rng.random() < alias else hot_pcs + rng.randrange(scan_pcs)
            out.append((pc, next_scan))
        else:
            out.append((rng.randrange(hot_pcs), hot[rng.randrange(hot_lines)]))
    return out


def random_trace(seed, n=3000, lines=200, pcs=4):
    rng = random.Random(seed)
    return [(rng.randrange(pcs), rng.randrange(lines)) for _ in range(n)]
