# Protocol: PC aliasing of dead lines and Hawkeye's miss reduction

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `prt seal` (results/freeze.json). The baseline and the power check ran on the dev slice before the seal (results/exposure-ledger.md). The extension has not run.

## Question

When the PCs that read a reused hot set also issue never-reused scan lines, how much of Hawkeye's miss reduction over LRU survives?

## Hypothesis

OPTgen produces no decision for a line that is never reused, so a hot-set PC that also issues scan lines is trained up by its hot reuses and only trained down by eviction detraining. Its scan lines are then predicted friendly, inserted at RRIP 0, and evict hot lines. Prediction: Hawkeye's miss reduction over LRU at 25% aliasing is at least 5 points (0.05) below its value at 0% aliasing, and the fraction of scan accesses predicted friendly rises by at least 0.10.

## Data

Synthetic traces from src/traces.py `mixed_trace`: 60,000 accesses, cache 32 sets by 16 ways, hot set 0.75x capacity (384 lines) read uniformly by 8 PCs, 50% of accesses a never-reused scan. alias is the probability that a scan access takes a hot-set PC instead of one of 8 scan PCs. No external data.

## Evaluation cohort

Seeds 1000 to 1007 (8 traces per alias level), fixed now. Dev slice used before the seal: seeds 0 to 4 at alias 0 and 1 only. No other seed or alias level is run before the extension.

## Methods

Reimplementation in src/cachesim.py of LRU, Belady's MIN, OPTgen (quantum 1, history 8x ways, every set trained, no sampling) and Hawkeye (13-bit hashed PC, 3-bit counters starting at 4, 3-bit RRIP per Table 1, detraining on eviction of a friendly line). Runner: scripts/run_extension.py, which checks the seal, refuses to overwrite, writes results/extension/progress.jsonl and results/extension/results.json. Run with `cd toolkit && python3 -m prt heavy -- <venv python> scripts/run_extension.py`.

## Control

- LRU on the same trace (the paper's baseline; the endpoint is relative to it).
- Hawkeye with every PC folded into one predictor entry (same OPTgen information, no PC). This separates the PC signal from the RRIP insertion and aging rules.

## Primary endpoint

Per seed, drop = gain(alias 0) minus gain(alias 0.25), with gain = (LRU misses minus Hawkeye misses) / LRU misses. Numerical target: mean drop at least 0.05 with the 95% CI lower bound at or above 0.05.

## Analysis plan

- Independent unit: one trace seed; the two alias levels for a seed are paired (same hot set, same random stream for the hot accesses). No clustering beyond the pairing.
- Method: mean paired drop with a t interval, t(0.975, 7) = 2.365.
- Discriminating power from the dev slice (results/power/power.json): paired drop between alias 0 and 1 had mean 0.378, SD 0.0024 over 5 seeds. For a minimum detectable effect of 0.05 at two-sided alpha 0.05 and power 0.8, n = ((1.96 + 0.84) x SD / 0.05)^2 is under 1, so power is not the constraint. Precision floor: CI half-width at most 0.01. With 8 seeds and an SD up to 5x the dev SD (0.012), the half-width is 2.365 x 0.012 / 2.83 = 0.010, so 8 is the smallest cohort that clears the floor under that allowance.
- Discordant-pair floor: at least 6 of 8 seeds must show a drop in the same direction as the mean for a supported or not supported call; otherwise inconclusive.
- Equivalence margin for a tie: plus or minus 0.02.
- Verdicts: supported (CI lower bound at or above 0.05), tie (CI inside plus or minus 0.02), not supported (CI upper bound below 0.05 and not a tie), inconclusive (anything else). The runner applies the CI rules; the discordant-pair floor is applied by hand from the rows.
- Seeds: trace seeds only; the simulator is deterministic.
- Mechanism check: mean rise in the fraction of scan accesses predicted friendly from alias 0 to 0.25 is at least 0.10. A supported primary with a failed mechanism check is reported as "drop observed, mechanism not confirmed".

## Secondary measures

- Mean gain at alias 0.5, 0.75 and 1.0 (dose-response shape, and the alias level at which Hawkeye first has more misses than LRU).
- No-PC control gain at every alias level.
- Note from the dev slice: the per-PC bias of Figure 7, as we compute it, is 1.0 at alias 0 and at alias 1, because scan lines produce no OPT decision. It is therefore not used as a measure here.

## Costs

Estimated 15 to 30 s of one CPU core, no network, no disk beyond a few MB of JSON. Estimate, not measured.

## Rerun tolerance

The simulator and traces are deterministic, so a clean rerun must reproduce every miss count exactly (tolerance 0).

## Failure handling

A crash or a broken seal leaves the output directory as it is; the failure is kept with its receipt, the cause goes in AMENDMENT-1.md, and the rerun writes to a new directory (results/extension-2). No protocol value changes after the seal without an amendment.

## Validation scope

Validation is limited to the synthetic traces named here. It says nothing about SPEC workloads, set sampling, the 2400-entry sampled cache, time quantum 4, multi-core sharing or IPC.

## Unrun

- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Independent validation and clean rerun (later stages).
- Novelty search (not searched at quick depth).
