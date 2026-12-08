# Gap

## Demonstrated

Jain and Lin (ISCA 2016) show that OPTgen rebuilds Belady's MIN decisions for past accesses exactly when it watches every set at time quantum 1 (Figure 13), and that a PC-indexed predictor trained on those decisions (Hawkeye) cuts LLC misses by 17.0% over LRU on 20 replacement-sensitive SPEC CPU2006 programs, with an 8.4% single-core speedup. The data are one 250M-instruction SimPoint per program in the CMP$im simulator. The predictor rests on the assumption that a load PC's past OPT decisions predict its future ones; Figure 7 reports a 90.4% average per-PC bias on SPEC2006.

## Reproducible here

OPTgen, Belady's MIN, LRU and Hawkeye as a numpy-free Python reimplementation, on seeded synthetic traces. Checked on the dev slice (BASELINE_FIDELITY.md): Figure 6's 4 OPT hits, OPTgen equal to Belady on 10 of 10 traces, the Figure 2 direction, and Hawkeye below LRU on a scan plus reuse trace. Not reproducible: SPEC numbers, IPC and multi-core results, since SPEC traces are not public and there is no timing model.

## Weakness

The paper's own limits (Section 4.3) name predictor error from PC behaviour that does not carry over. What the paper does not isolate is what happens when one PC issues both reused and never-reused lines. In OPTgen a line that is never reused produces no OPT decision at all, so a PC's bias score in Figure 7 is computed only on reused lines and stays high even when that PC also streams dead lines. Hawkeye then only learns aversion for those dead lines through detraining on eviction. On our dev slice, sharing every scan access with the hot-set PCs turned a 30% miss reduction into a 7.5% miss increase over LRU (5 of 5 seeds), against the paper's statement that Hawkeye never raised misses over LRU on its workloads.

## Prior work

The paper's related work covers PC-based predictors (SDBP, SHiP) that face the same aliasing question with different training signals. Its follow-up by the same authors, Harmony (Jain and Lin, ISCA 2018), adds prefetch awareness; we did not read it here. No paper we read measures Hawkeye's gain as a function of how often a PC issues dead lines.

## Outcomes

- Useful: a clear dose-response, with the gain falling by at least 5 points at 25% aliasing and a matching rise in friendly predictions on scan lines; this names a concrete workload property behind the predictor's errors.
- Tie: the drop at 25% aliasing is within 2 points of zero, meaning eviction detraining absorbs moderate aliasing.
- Failure: the mechanism check fails (scan friendly rate does not rise), which would mean the gain changes for some other reason and our reading of the mechanism is wrong.
