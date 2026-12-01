# Environment setup on a fresh machine

1. Install uv (https://docs.astral.sh/uv/) and let it provide Python 3.13.
2. From the package folder:
   ```
   cd environment
   uv sync --frozen --python 3.13
   cd ..
   ```
   This installs exactly the versions in uv.lock (numpy 2.5.5, scipy 1.18.1, pytest 9.2.0 and their four dependencies) into environment/.venv.
3. Data (kept in private/, never redistributed; the repository has no license):
   ```
   git clone https://github.com/isle-dev/MetricEval private/src/MetricEval
   git -C private/src/MetricEval checkout 7d3cb2e7554954b126dd9934940f96beda5d6412
   shasum -a 256 private/src/MetricEval/supplementary_materials/data/MetricEval_SummEval.csv
   ```
   The hash must be 097638eb0bf5cc4184f95b35d26d22c0c7bffc46cdaab110d3a07733fb1a64ed.
4. Check the install: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests`.
5. Scripts run from the package folder and import the toolkit from ../../toolkit (override with PRT_TOOLKIT). Order used here: scripts/make_split.py, scripts/run_baseline.py, scripts/check_fidelity.py, scripts/power_check.py, scripts/power_check_phi.py; the sealed scripts/run_extension.py runs only through the command in PROTOCOL.md, Unrun.
