# src

reliability.py holds the estimators used by the scripts: the notebook's rank normalization, coefficient alpha, stability, Spearman-Brown, the crossed random-effects G-study (gstudy), the run-noise share phi with its exact interval (phi_test), the system-by-run share pi(n) with its F test (sr_test), the reading rule (classify_phi) and the D-study article counts (articles_for_target).

It needs numpy and scipy from environment/. It is sealed (results/freeze.json); do not edit it. Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`.
