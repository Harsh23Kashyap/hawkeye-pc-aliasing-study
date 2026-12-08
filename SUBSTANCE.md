# Substance

## What an expert learns

On synthetic traces, Hawkeye's gain over LRU depends entirely on PCs that separate reused lines from dead ones: when 25% of never-reused scan accesses share the hot set's PCs, the gain falls from 0.304 to 0.135 (paired drop 0.169, 95% CI 0.167 to 0.171, 8 of 8 seeds), because OPTgen never issues a decision for a dead line and so never trains a shared PC down except through eviction detraining.

## Strongest objection

The trace is built to produce this effect: a uniformly read hot set, a 50% scan that is never reused, and an alias knob that mixes the two under the same PCs. Our OPTgen also trains every set with quantum 1, unlike the paper's 64 sampled sets, 2400-entry sampled cache and quantum 4. The result shows the mechanism exists in a faithful reimplementation; it does not show how often real programs share PCs this way, or how much the paper's SPEC gains would move. No novelty search was done, so this effect may already be described in later work.

## Auditor verdict

Accept. All 13 claims in claims.json trace to results/ or PROTOCOL.md values that match the site text; the primary drop (0.169, 8 of 8 seeds) is recomputed by an independent validator and reproduced exactly by a clean rerun (389 of 389 values). The limits in the strongest objection (synthetic trace built for the effect, no set sampling, no novelty search) are stated on the site and in FINDINGS.md.
