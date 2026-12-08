# Feasibility

- Machine: Apple laptop, CPU only, macOS (Darwin 25.6.0).
- Tools: uv 0.11.31 (Homebrew), CPython 3.12.13 fetched by uv, numpy 2.1.3, pytest 8.3.4. The simulator itself uses only the Python standard library; numpy is pinned for later analysis.
- Install commands used: `cd environment && uv lock && uv sync`.
- Lockfile: environment/uv.lock, sha256 f2e70c6c4d41c21291fa502c10138e20c2f7cb2751a9dec021275efd3393cfb5 (pyproject.toml sha256 fd562540965ab27354bd2d6e98a61fb1b602b22c28fae82afb2f48da13f62c5d).
- Inputs: no downloaded data. Traces come from src/traces.py with fixed seeds. The paper PDF is in the shared cache with its sha256 in SOURCES.md.
- Third-party code: none. All policies are reimplemented from the paper text.
- Preflight, 2026-12-06: `environment/.venv/bin/python -m pytest -q tests` gave 8 passed in 0.42 s. Dev-slice baseline took 13.4 s; the power check took 3.5 s.
- Estimated extension cost: 8 seeds by 5 alias levels, each with LRU, Hawkeye and the no-PC control on 60,000 accesses. From the power check timing (about 0.35 s per trace and policy set), about 15 to 30 s. This is an estimate, not a measurement.
