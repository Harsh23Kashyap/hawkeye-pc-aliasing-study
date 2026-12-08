# Exposure ledger

Every trace seed and setting looked at before the seal.

- 2026-12-06, baseline (scripts/baseline.py): seeds 0 to 4. Random traces (3,000 accesses, 200 lines); mixed traces at alias 0 (60,000 accesses); LRU-friendly traces (hot_frac 0.5, scan_share 0). Seen: OPTgen and Belady hits, Belady window errors, LRU and Hawkeye misses, per-PC bias.
- 2026-12-06, power check (scripts/power_check.py): seeds 0 to 4, mixed traces at alias 0 and alias 1. Seen: Hawkeye gain over LRU (about 30% at alias 0, about minus 7.5% at alias 1), no-PC gain at alias 0 (about minus 4.6%), per-PC bias (1.0 at both, see PROTOCOL.md).
- tests/test_cachesim.py uses seed 7 (4,000 accesses, 4 sets), seeds 20 to 24 (random, 800 accesses) and seed 3 at alias 0.25 (500 accesses, determinism check only, no miss counts computed); only pass or fail was looked at.
- Not seen before the seal: any seed from 1000 to 1007, and any miss count at alias levels 0.25, 0.5 or 0.75.
