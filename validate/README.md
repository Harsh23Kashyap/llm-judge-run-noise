# validate

- validate_extension.py: a separate implementation, written from PROTOCOL.md and the paper's notebook without reading src/ or scripts/. It imports only numpy, scipy.special and the standard library. It recomputes an extension-results.json from the MetricEval CSV and results/split.json, checks hashes and the seal, and plants 8 corruptions that it must reject. The recorded run is results/extension-validation.json: passed, 24 of 24 checks, 8 of 8 corruptions rejected.
- compare_rerun.py: compares results/extension/rerun-1 with run-1 and wrote results/rerun.json once (byte identical).

Check the saved run without overwriting the record (the script refuses an existing output file):

```
environment/.venv/bin/python -B validate/validate_extension.py --out results/extension-validation.recheck.json
```

It needs environment/.venv and the CSV in private/src/MetricEval (environment/README.md).
