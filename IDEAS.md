# Ideas

## Candidates

1. PC aliasing dose-response: share a fraction of scan accesses with the hot-set PCs and measure Hawkeye's miss reduction over LRU at 0%, 25%, 50%, 75% and 100% sharing. Chosen.
2. OPTgen history length: Hawkeye with history of 2x, 4x and 8x ways on traces whose hot-set reuse distance sits between those windows, to test the 8x choice.
3. Train on scan lines aging out of the OPTgen window as OPT misses, and test whether that removes the aliasing loss.
4. Set sampling: OPTgen on 64 of N sets versus all sets on traces where set behaviour differs (the zeusmp, soplex, h264 effect named in Figure 15).

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself: Figure 7 reports per-PC bias of OPT decisions and Section 4.3 names training on non-representative past behaviour, but neither varies PC sharing between dead and reused lines. SHiP (Wu et al., MICRO 2011), cited in the paper's related work, uses PC signatures with a different training signal; we did not read it.

## Chosen hypothesis

Mechanism: when hot-set PCs also issue scan lines, OPTgen trains those PCs up on hot-line reuses and never trains them down on scan lines (no reuse, no decision), so scan lines from those PCs are predicted friendly, inserted at RRIP 0 and evict hot lines.

Prediction: on the evaluation cohort, Hawkeye's miss reduction over LRU at 25% aliasing is at least 5 points lower than at 0% aliasing, and the fraction of scan accesses predicted friendly rises by at least 0.10.

Outcomes that can be told apart: supported (drop CI above 5 points), tie (drop CI inside plus or minus 2 points), not supported (drop CI below 5 points and not a tie), inconclusive (CI straddles 5 points). A drop with no rise in scan friendly rate counts against the mechanism even if the drop is large.
