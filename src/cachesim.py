"""Set-associative cache policies from Jain and Lin, ISCA 2016, reimplemented from the paper text.

A trace is a list of (pc, line_address) pairs. Set index is line_address % num_sets.
"""
from collections import OrderedDict, deque

INF = float("inf")


def _sets(trace, num_sets):
    per_set = {}
    for i, (pc, addr) in enumerate(trace):
        per_set.setdefault(addr % num_sets, []).append((i, pc, addr))
    return per_set


def lru_misses(trace, num_sets, ways):
    sets = [OrderedDict() for _ in range(num_sets)]
    misses = 0
    for _, addr in trace:
        s = sets[addr % num_sets]
        if addr in s:
            s.move_to_end(addr)
        else:
            misses += 1
            if len(s) >= ways:
                s.popitem(last=False)
            s[addr] = True
    return misses


def _next_use(seq):
    nxt = [INF] * len(seq)
    seen = {}
    for j in range(len(seq) - 1, -1, -1):
        nxt[j] = seen.get(seq[j], INF)
        seen[seq[j]] = j
    return nxt


def belady_misses(trace, num_sets, ways, window=None):
    """Belady's MIN with bypass. With window=W (in accesses to the same set), a next use more than W
    accesses ahead is invisible and counts as never; ties among invisible lines evict the least recently used."""
    misses = 0
    for entries in _sets(trace, num_sets).values():
        addrs = [a for _, _, a in entries]
        nxt = _next_use(addrs)
        cache = {}
        last = {}
        for j, a in enumerate(addrs):
            seen_next = nxt[j] if (window is None or nxt[j] - j <= window) else INF
            if a in cache:
                cache[a] = seen_next
                last[a] = j
                continue
            misses += 1
            if len(cache) < ways:
                cache[a] = seen_next
                last[a] = j
                continue
            victim = max(cache, key=lambda x: (cache[x], -last[x]))
            if seen_next >= cache[victim]:
                continue
            del cache[victim]
            del last[victim]
            cache[a] = seen_next
            last[a] = j
    return misses


class OPTgen:
    """Occupancy-vector reconstruction of OPT for one set (Section 3.1), time quantum 1.

    access() returns None for a first access or a reuse older than the window, else True (OPT hit) or False."""

    def __init__(self, ways, window):
        self.ways = ways
        self.window = window
        self.occ = deque()
        self.t = 0
        self.last = {}

    def access(self, addr):
        result = None
        prev = self.last.get(addr)
        if prev is not None and self.t - prev < len(self.occ) + 1 and self.t - prev <= self.window:
            start = len(self.occ) - (self.t - prev)
            span = range(start, len(self.occ))
            if all(self.occ[k] < self.ways for k in span):
                for k in span:
                    self.occ[k] += 1
                result = True
            else:
                result = False
        self.occ.append(0)
        if self.window is not None and len(self.occ) > self.window:
            self.occ.popleft()
        self.last[addr] = self.t
        self.t += 1
        return result


def optgen_hits(trace, num_sets, ways, window=None):
    gens = {}
    hits = 0
    for _, addr in trace:
        g = gens.setdefault(addr % num_sets, OPTgen(ways, window if window is not None else 10 ** 12))
        if g.access(addr):
            hits += 1
    return hits


def hawkeye_misses(trace, num_sets, ways, history=8, use_pc=True, pred_bits=13, stats=None):
    """Hawkeye with OPTgen on every set (no set sampling), history = multiple of ways per set.

    use_pc=False folds every PC into one predictor entry (the no-PC control)."""
    mask = (1 << pred_bits) - 1
    pred = {}
    gens = [OPTgen(ways, history * ways) for _ in range(num_sets)]
    last_pc = [dict() for _ in range(num_sets)]
    rrpv = [dict() for _ in range(num_sets)]
    line_pc = [dict() for _ in range(num_sets)]
    misses = 0
    flags = []

    def key(pc):
        return (hash(pc) * 2654435761 & mask) if use_pc else 0

    for pc, addr in trace:
        si = addr % num_sets
        outcome = gens[si].access(addr)
        if outcome is not None:
            k = key(last_pc[si][addr])
            c = pred.get(k, 4)
            pred[k] = min(7, c + 1) if outcome else max(0, c - 1)
        last_pc[si][addr] = pc
        k = key(pc)
        friendly = pred.get(k, 4) >= 4
        flags.append(friendly)
        r = rrpv[si]
        if addr in r:
            r[addr] = 0 if friendly else 7
            line_pc[si][addr] = pc
            continue
        misses += 1
        if len(r) >= ways:
            victim = next((x for x, v in r.items() if v == 7), None)
            if victim is None:
                victim = max(r, key=r.get)
                vk = key(line_pc[si][victim])
                pred[vk] = max(0, pred.get(vk, 4) - 1)
            del r[victim]
            del line_pc[si][victim]
        if friendly:
            for x in r:
                if r[x] < 6:
                    r[x] += 1
            r[addr] = 0
        else:
            r[addr] = 7
        line_pc[si][addr] = pc
    if stats is not None:
        stats["friendly"] = flags
    return misses


def opt_pc_bias(trace, num_sets, ways):
    """Mean over PCs (weighted by decisions) of the majority share of OPT hit or miss outcomes, as in Figure 7."""
    gens = {}
    last_pc = {}
    counts = {}
    for pc, addr in trace:
        g = gens.setdefault(addr % num_sets, OPTgen(ways, 10 ** 12))
        out = g.access(addr)
        if out is not None:
            c = counts.setdefault(last_pc[addr], [0, 0])
            c[0 if out else 1] += 1
        last_pc[addr] = pc
    total = sum(a + b for a, b in counts.values())
    return sum(max(a, b) for a, b in counts.values()) / total if total else 0.0
