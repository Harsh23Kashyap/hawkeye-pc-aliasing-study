# Environment

Fresh machine setup, from the package root:

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

`uv sync --frozen` installs exactly what `uv.lock` pins (numpy 2.1.3, pytest 8.3.4) into `environment/.venv` on CPython 3.12, which uv downloads if missing. No network access is needed after that. The runner `scripts/run_extension.py` also needs the `prt` toolkit two levels up (`../../toolkit`) for the seal check.
