# tests

21 tests, run from the package folder:

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

- test_reliability.py: the estimators in src/reliability.py against hand computations and simulated data with known variance components, plus the reading rule and the stability minus alpha identity.
- test_runner_guards.py: the runner's guards (missing or changed seal, reuse of a run folder, write once). It imports prt.integrity from the research toolkit at ../../toolkit, so it runs only in the full handoff layout.
- conftest.py: puts src/ and scripts/ on the import path.
