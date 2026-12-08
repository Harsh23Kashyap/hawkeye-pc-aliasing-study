# src

- cachesim.py: LRU, Belady's MIN (with an optional future window), OPTgen, Hawkeye and a Hawkeye variant that ignores the PC.
- traces.py: seeded synthetic traces (hot reuse set plus never-reused scan, with an alias level) and the Figure 6 sequence from the paper.

Both depend on numpy only. Tests are in ../tests.
