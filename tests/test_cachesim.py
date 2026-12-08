import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from cachesim import OPTgen, belady_misses, hawkeye_misses, lru_misses, optgen_hits  # noqa: E402
from traces import FIGURE6, mixed_trace, random_trace  # noqa: E402


def test_figure6_optgen_four_hits():
    g = OPTgen(2, 100)
    out = [g.access(a) for _, a in FIGURE6]
    hit_times = [i for i, o in enumerate(out) if o]
    assert hit_times == [2, 6, 8, 10]


def test_optgen_equals_belady_on_random_traces():
    for s in range(20, 25):
        t = random_trace(s, n=800, lines=60)
        assert optgen_hits(t, 4, 4) == len(t) - belady_misses(t, 4, 4)


def test_lru_small_case():
    t = [(0, a) for a in [0, 1, 2, 0, 3, 0]]
    assert lru_misses(t, 1, 2) == 5


def test_belady_never_worse_than_lru_or_hawkeye():
    t = mixed_trace(7, n=4000, num_sets=4, ways=4)
    opt = belady_misses(t, 4, 4)
    assert opt <= lru_misses(t, 4, 4)
    assert opt <= hawkeye_misses(t, 4, 4)


def test_mixed_trace_is_seeded():
    assert mixed_trace(3, n=500, alias=0.25) == mixed_trace(3, n=500, alias=0.25)
