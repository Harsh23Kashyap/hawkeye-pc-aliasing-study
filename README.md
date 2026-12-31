# Hawkeye cache replacement and shared PCs

[Study website](https://harsh23kashyap.github.io/hawkeye-pc-aliasing-study/)

<!-- slopscan-ignore: ai-vocab -->  <!-- verbatim paper title -->
An independent study of "Back to the Future: Leveraging Belady's Algorithm for Improved Cache Replacement" (Jain and Lin, ISCA 2016, https://doi.org/10.1109/isca.2016.17). We reimplemented OPTgen and Hawkeye in Python, checked the reimplementation against the paper, and then tested one question the paper leaves open.

## Question

Hawkeye learns, per load PC, whether that PC's lines would have been kept by Belady's optimal policy. What happens when the never-reused lines of a scan are issued by the same PCs that read a reused hot set?

## Finding

On synthetic traces (8 seeds, 60,000 accesses each, 32 sets by 16 ways), Hawkeye's gain over LRU falls from 0.304 with no shared PCs to 0.135 when 25% of scan accesses share the hot set's PCs. The paired drop is 0.169 (95% CI 0.167 to 0.171), above the pre-registered 0.05 target, and it appears on 8 of 8 seeds. Gain is (LRU misses minus Hawkeye misses) divided by LRU misses.

Control: Hawkeye with every PC folded into one predictor entry has a gain of -0.046 at every alias level, so on these traces the PC signal accounts for all of Hawkeye's advantage. At 75% aliasing and above Hawkeye has more misses than LRU (gain -0.032 at 0.75, -0.074 at 1.0). The paper reports no workload where Hawkeye loses to LRU; our trace is built to share PCs between reused and dead lines, so this is a difference in setup.

Main limit: synthetic traces only, and OPTgen trains every set with time quantum 1 instead of the paper's 64 sampled sets and quantum 4.

## What was reproduced, extended and built

- Reproduced (actual local execution, development seeds 0 to 4): OPTgen and Belady both get 4 of 12 hits on the paper's Figure 6 sequence; OPTgen equals Belady's MIN on 10 of 10 traces; Belady's error falls as its future window grows from 1x to 16x; Hawkeye has about 30% fewer misses than LRU on 5 of 5 mixed traces. Figure 2's magnitudes are not tested.
- Extended and measured (locally frozen protocol, then actual local execution): the alias sweep above, 8 seeds by 5 alias levels, 40 of 40 runs. A separately implemented local validation recomputed every reported number, and a clean rerun matched 389 of 389 values.
- Website (locally QA checked, awaiting deployment): a static page with the result, one chart, and a case bench that compares two alias levels on one seed and exports the comparison as JSON.

## Run it

From this folder, with the toolkit at ../../toolkit:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 -B validate/validate_extension.py results/extension
PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/run_extension.py "$(mktemp -d)/rerun"
cd website && npm ci && npm run build && npm run check && npm run preview
```

The runner checks the seal in results/freeze.json and refuses to write into an existing folder. The preview binds 127.0.0.1.

## Evidence labels

Baseline and extension: actual local execution. Protocol: locally frozen. Validator: separately implemented local validation. Rerun: clean rerun. Site: locally QA checked, awaiting deployment. Novelty search, set sampling, quantum 4 and real traces: unrun.

## Limits

- Synthetic traces: a uniformly read hot set of 384 lines and a 50% never-reused scan. They say nothing about how often real programs share PCs this way.
- One small cache level (512 lines), no timing, prefetching or IPC.
- The scan-friendly rate in the mechanism check was taken from the producer's rows, not recomputed by the validator.
- No novelty search was done; later work may already describe this effect.

## Licenses and credits

Our code is MIT licensed (LICENSE). Data are synthetic (DATA_AND_LICENSES.md). Dependencies are listed in THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
