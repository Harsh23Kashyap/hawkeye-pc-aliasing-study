# Claims

Every sentence and number that will appear on the site or in the email. Evidence paths are relative to the package folder; `#/` is a JSON pointer into the file.

## C1
- Text: When 25% of never-reused scan accesses come from the hot set's PCs, Hawkeye's gain over LRU falls from 0.304 to 0.135 (mean of 8 trace seeds).
- Label: actual local execution
- Evidence: results/extension/results.json#/mean_gain_by_alias/0.0, results/extension/results.json#/mean_gain_by_alias/0.25
- Display values: 25%, 0.304, 0.135, 8

## C2
- Text: The paired drop is 0.169 (95% CI 0.167 to 0.171, n = 8 seeds), above the pre-registered 0.05 target.
- Label: actual local execution, independently validated
- Evidence: results/extension/results.json#/primary_drop_mean, results/extension/results.json#/primary_ci95_half_width, results/extension/results.json#/primary_verdict, results/extension-validation.json, PROTOCOL.md
- Display values: 0.169, 95%, 0.167, 0.171, 8, 0.05

## C3
- Text: The drop appears on 8 of 8 seeds, ranging from 0.165 to 0.173.
- Label: actual local execution, independently validated
- Evidence: results/extension/results.json#/rows, results/extension-validation.json
- Display values: 8, 0.165, 0.173

## C4
- Text: The fraction of scan accesses predicted cache-friendly rises from 0.010 to 0.248, a mean rise of 0.238 against a 0.10 target.
- Label: actual local execution
- Evidence: results/extension/results.json#/mechanism_scan_friendly_increase_mean, results/extension/results.json#/rows
- Display values: 0.010, 0.248, 0.238, 0.10

## C5
- Text: Hawkeye with all PCs folded into one predictor entry has a gain over LRU of -0.046 at every alias level.
- Label: actual local execution, independently validated
- Evidence: results/extension/results.json#/mean_gain_nopc_by_alias, results/extension-validation.json
- Display values: -0.046

## C6
- Text: LRU has 43,640 to 43,936 misses across the 40 runs of 60,000 accesses each.
- Label: actual local execution
- Evidence: results/extension/results.json#/rows
- Display values: 43,640, 43,936, 40, 60,000

## C7
- Text: Mean gain over LRU at alias 0, 0.25, 0.5, 0.75 and 1.0 is 0.304, 0.135, 0.031, -0.032 and -0.074, so Hawkeye first has more misses than LRU at alias 0.75.
- Label: actual local execution, independently validated
- Evidence: results/extension/results.json#/mean_gain_by_alias, results/extension-validation.json
- Display values: 0, 0.25, 0.5, 0.75, 1.0, 0.304, 0.135, 0.031, -0.032, -0.074

## C8
- Text: At alias 1.0 Hawkeye has more misses than LRU on 8 of 8 seeds.
- Label: actual local execution
- Evidence: results/extension/results.json#/rows
- Display values: 1.0, 8

## C9
- Text: A clean rerun reproduced 389 of 389 result values exactly.
- Label: fresh reproduced
- Evidence: results/rerun.json
- Display values: 389

## C10
- Text: The independent validator rejected 8 of 8 planted corruptions.
- Label: actual local execution
- Evidence: results/extension-validation.json
- Display values: 8

## C11
- Text: On 5 development seeds, OPTgen and Belady both get 4 of 12 hits on the paper's Figure 6 sequence, and OPTgen equals Belady's MIN on 10 of 10 traces.
- Label: actual local execution (baseline)
- Evidence: results/baseline/baseline.json, BASELINE_FIDELITY.md
- Display values: 5, 4, 12, 6, 10

## C12
- Text: On the development seeds Hawkeye has about 30% fewer misses than LRU on 5 of 5 mixed traces.
- Label: actual local execution (baseline)
- Evidence: results/baseline/baseline.json, BASELINE_FIDELITY.md
- Display values: 30%, 5

## C13
- Text: Traces are synthetic: 60,000 accesses, a cache of 32 sets by 16 ways, a hot set of 384 lines and a 50% never-reused scan.
- Label: setup
- Evidence: PROTOCOL.md
- Display values: 60,000, 32, 16, 384, 50%
