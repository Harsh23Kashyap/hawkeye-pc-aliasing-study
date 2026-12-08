# Baseline fidelity

Written 2026-12-06 before any baseline run. The authors release no code, outputs, logs or checkpoints, so the baseline is the smallest run of our own reimplementation (src/cachesim.py) that should show the paper's reported ordering, on the development slice only (trace seeds 0 to 4).

## Reported

- B1. Figure 6 (page 5): capacity 2, sequence A B B C D E A F D E F C. OPT gets 4 hits (B at time 2, A at 6, D at 8, F at 10).
- B2. Figure 13 (page 10) and Section 3.1: OPTgen with all sets and time quantum 1 matches Belady's MIN.
- B3. Figure 2 (page 2, values read off a plot): Belady error against infinite OPT for future windows of 1x, 2x, 4x, 8x and 16x cache capacity is about 58%, 23%, 10%, 6% and 5%; error falls as the window grows.
- B4. Section 4: Hawkeye reduces misses over LRU (17.0% on 20 SPEC CPU2006 programs) and does not increase misses over LRU on any evaluated workload.

## Ours

- Simulator: our Python reimplementation, one level (LLC only), no timing, no prefetching. Cache 32 sets by 16 ways (512 lines) instead of 2 MB 16-way.
- Traces: synthetic, from src/traces.py, not SPEC. Mixed trace: 60,000 accesses, a hot set of 0.75x capacity read uniformly by 8 PCs, interleaved 50/50 with a never-reused scan from 8 other PCs. Random trace: 3,000 accesses over 200 lines, used for B2.
- OPTgen trains on every set (no 64-set sampling), with no sampled cache, quantum 1. Hawkeye history is 8x ways per set. Predictor counters start at 4.
- B3 window is counted in accesses to the same set, as a multiple of ways (1x, 2x, 4x, 8x, 16x of 16); the paper counts in multiples of cache capacity and its exact error metric is not given in the text we read. Our error is (window misses minus OPT misses) / OPT misses.
- B4 LRU-friendly trace: hot_frac 0.5, scan_share 0, so the whole working set fits.

## Tolerance

- B1: exact, 4 OPTgen hits and 4 Belady hits out of 12 accesses.
- B2: exact, OPTgen hits equal accesses minus Belady misses on every one of 10 dev traces (5 random, 5 mixed with alias 0).
- B3: ordering only. Mean error over the 5 dev seeds must not rise from one window to the next, and the 16x error must be under half the 1x error. Absolute values are not compared to the plot.
- B4: direction only. Hawkeye misses below LRU misses on all 5 mixed dev seeds; on the LRU-friendly trace Hawkeye misses at most 1% above LRU on each of the 5 seeds. The 17.0% figure is not compared.

## Verdict

Run 2026-12-06, 13.4 s, receipt results/baseline/receipt-baseline.json.gz, output results/baseline/baseline.json. A first attempt failed on a type error (letter addresses in the Figure 6 trace) and is kept in results/baseline-attempt-1-failed/.

- B1: within tolerance. OPTgen 4 hits, Belady 4 hits, of 12 accesses.
- B2: within tolerance. OPTgen hits equal Belady hits on 10 of 10 dev traces (for example 1279 and 1279 on random seed 0, 29702 and 29702 on mixed seed 0).
- B3: within tolerance on ordering. Mean error over 5 seeds: 0.66% at 1x, 0.27% at 2x, 0.07% at 4x, 0.01% at 8x, 0.00% at 16x. The values are far below the plot's 58% to 5%, because our hot set is read uniformly and the scan is never reused, which makes the future easy to see. This trace does not test Figure 2's magnitudes.
- B4: within tolerance. On the mixed trace Hawkeye has 30,360 to 30,570 misses against LRU's 43,676 to 43,873 (5 of 5 seeds lower, about 30% fewer), within 0.3% of OPT. On the LRU-friendly trace both have 256 misses on 5 of 5 seeds (compulsory only).

Decision: the reimplementation reproduces the paper's ordering on the dev slice and is used for the extension. One later edit to src/cachesim.py, made before the seal, only records each access's friendly or averse prediction in the optional stats argument; replacement decisions are unchanged (tests in tests/test_cachesim.py pass after it).
