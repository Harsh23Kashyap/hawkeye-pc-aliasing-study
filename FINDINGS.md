# Findings: PC aliasing of dead lines and Hawkeye's miss reduction

<!-- slopscan-ignore: ai-vocab -->  <!-- verbatim paper title -->
Paper: Jain and Lin, "Back to the Future: Leveraging Belady's Algorithm for Improved Cache Replacement", ISCA 2016 (https://doi.org/10.1109/isca.2016.17). All numbers below come from our own Python reimplementation on synthetic traces, run on 2026-12-06. Nothing here was run on SPEC or in ChampSim.

## Primary result

When 25% of never-reused scan accesses are issued by the same PCs that read the reused hot set, Hawkeye loses most of its advantage over LRU. Its gain over LRU falls from 0.304 at 0% aliasing to 0.135 at 25% aliasing (mean of 8 trace seeds). The paired drop is 0.169 (95% CI 0.167 to 0.171, SD 0.0026, n = 8 seeds), above the pre-registered 0.05 target, so the protocol verdict is supported. The drop appears on 8 of 8 seeds (range 0.165 to 0.173), which clears the discordant-pair floor of 6 of 8.

Gain is (LRU misses minus Hawkeye misses) divided by LRU misses, on traces of 60,000 accesses each, cache 32 sets by 16 ways.

## Mechanism check

The fraction of scan accesses that Hawkeye predicts cache-friendly rises from 0.010 at 0% aliasing to 0.248 at 25% aliasing, a mean rise of 0.238 against a target of 0.10, so the check passes. This fits the hypothesis: OPTgen gives no decision for a line that is never reused, so a shared PC is trained up by its hot reuses, and its scan lines are inserted as friendly.

## Controls

- LRU on the same traces: 43,640 to 43,936 misses across the 40 runs.
- Hawkeye with every PC folded into one predictor entry: gain over LRU is -0.046 at every alias level, so it has more misses than LRU on these traces. It is identical across alias levels because aliasing only changes the PC and this control ignores the PC. The PC signal accounts for the whole of Hawkeye's gain here, and aliasing removes that signal.

## Dose response (secondary)

Mean gain over LRU across 8 seeds at alias 0, 0.25, 0.5, 0.75 and 1.0: 0.304, 0.135, 0.031, -0.032 and -0.074. Hawkeye first has more misses than LRU at alias 0.75. At alias 1.0 it has more misses than LRU on 8 of 8 seeds. The paper reports that Hawkeye does not increase misses over LRU on any workload it evaluated (SPEC CPU2006 and others); our trace is a synthetic case built to share PCs between reused and dead lines, so this is a difference in setup, not a failed reproduction of the paper's numbers.

## Baseline checks before the extension

On 5 development seeds our reimplementation matched the paper's ordering: OPTgen and Belady both get 4 of 12 hits on the Figure 6 sequence; OPTgen equals Belady's MIN on 10 of 10 traces; Belady error falls as the future window grows from 1x to 16x (0.66% to 0.00%, far below the plot's magnitudes, so Figure 2's values are not tested); Hawkeye has about 30% fewer misses than LRU on 5 of 5 mixed traces.

## Validation and rerun

An independent stdlib-only validator recomputed all 40 row gains, the primary drop and CI, the discordant-pair count, the mechanism mean and both secondary tables from the per-row miss counts, and rejected 8 of 8 planted corruptions. A clean rerun reproduced 389 of 389 result values and the progress log byte for byte (tolerance 0).

## What failed

- The first baseline attempt crashed on a type error (letter addresses in the Figure 6 trace). It is kept in results/baseline-attempt-1-failed/ and was fixed before the seal.
- Per-PC bias (the paper's Figure 7 measure) stayed at 1.0 in the development runs, because dead lines produce no OPT decision. It was dropped as a measure before the seal.

## Limits

- Synthetic traces only: a uniformly read hot set of 384 lines and a 50% never-reused scan. These say nothing about SPEC workloads or how often real programs share PCs this way.
- A small cache (512 lines), one level, no timing, no prefetching, no IPC.
- OPTgen trains on every set with time quantum 1; the paper samples 64 sets with a 2400-entry sampled cache and quantum 4. Sampling could change how fast a shared PC is trained.
- The scan-friendly rate is taken from the producer's rows; the validator did not recompute it from the trace.
- The rerun may have read existing bytecode in src/__pycache__ (python -I ignored the cache prefix setting).
- Novelty was not searched; prior work may already describe this effect.

## Unrun

- Novelty search for PC aliasing of dead lines in Hawkeye or its successors (not started at quick depth).
- Any run with set sampling, the sampled cache or quantum 4.
- Any run on real traces (SPEC CPU2006 traces are not public).
- Revalidation of the baseline outputs by the independent validator.
