# scripts

- baseline.py: baseline checks B1 to B4 on development seeds 0 to 4 (writes results/baseline/).
- power_check.py: development-seed power check used to size the cohort (writes results/power/).
- run_extension.py: the sealed extension run, 8 seeds by 5 alias levels. It checks the seal in results/freeze.json and refuses to overwrite an existing output folder, so pass a new folder for a rerun.

Run them with environment/.venv/bin/python from the package folder; the runner needs the toolkit at ../../toolkit.
