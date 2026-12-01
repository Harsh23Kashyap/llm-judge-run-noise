# Feasibility

Checked 2026-12-01 on this laptop (Apple silicon, macOS, CPU only).

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| Python | 3.13.14 (uv-managed CPython) | uv python |
| numpy | 2.5.5 | PyPI wheel, environment/uv.lock |
| scipy | 1.18.1 | PyPI wheel, environment/uv.lock |
| pytest | 9.2.0 (with iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0) | PyPI wheels, environment/uv.lock |
| R | not installed | needed only for the ordinal CFA, which is unrun |

pandas was left out on purpose: the scripts read the CSV with the standard csv module, which keeps the environment smaller.

## Install commands actually used

```
cd environment
uv lock --python 3.13          # resolved 9 packages; an --offline attempt failed first because the index metadata was not cached
uv sync --frozen --python 3.13
```

Lockfile: environment/uv.lock, sha256 be388753dd68d1cf5e9ab4d8c8846e12dc446fd1af7804cb20b82fbbed23504d; environment/pyproject.toml, sha256 837afd6ab4c35fd51513df5cebea7246ad9af0b51ae3d92cbca10e1a038689c8.

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| MetricEval_SummEval.csv | isle-dev/MetricEval commit 7d3cb2e7554954b126dd9934940f96beda5d6412 | 097638eb0bf5cc4184f95b35d26d22c0c7bffc46cdaab110d3a07733fb1a64ed |
| col_names.csv | same commit | 012cd6f4d91e0b243e5c29dd78bbf5bf4bd3fe633a76ff9c1103676c8ff6d519 |
| MetricEval_CaseStudy.Rmd (read only, for the column lists) | same commit | 8dddfadc8be89e2873408f7e7d0359c376978fe79049a50bad53390725d778eb |
| Paper PDF | EMNLP 2023 main, ACL Anthology | 2bff0abf281819a16976aa38108a46df439aba451d90d932bfc84f73286e6bf6 |

All four sit in private/ and are not redistributed.

## Preflight results

- Tests: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests`, 21 passed in 2.9 s (synthetic data only).
- Data: 1,700 rows, 100 articles, 17 systems, 0 empty cells in the 86 score columns used (scripts/make_split.py).
- Baseline on 30 development articles: exit 0 in 1.8 s; within tolerance (BASELINE_FIDELITY.md).
- Power checks: 20.9 s and 3.0 s.
- Runner functions on the development slice (analysis of 45 columns, controls, 50-draw bootstrap): 0.14 s, controls passed, outputs serializable.
- Ordinal CFA: unrun. It needs R and lavaan (a CRAN binary R install plus about ten packages); it was not installed because disk space is low, and the chosen extension does not depend on it.

## Disk

- Package without the environment: under 12 MB, of which 11 MB is the private MetricEval copy.
- environment/.venv: about 100 MB; deleted at the end of this stage to save disk and recreated in seconds from uv's shared wheel cache with `uv sync --frozen --python 3.13`.
- Nothing was added to the shared cache/ folder.
