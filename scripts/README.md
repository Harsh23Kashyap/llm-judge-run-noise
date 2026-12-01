# scripts

Run every script from the package folder with `environment/.venv/bin/python -B scripts/<name>.py`.

- make_split.py: the development and held-out article split (seed 20261201), results/split.json.
- run_baseline.py and check_fidelity.py: the baseline on the 30 development articles and its check against the paper's values, results/baseline/.
- power_check.py and power_check_phi.py: the discriminating-power checks run before the seal, results/power/.
- run_extension.py: the sealed extension runner. It checks the seal, refuses an existing run folder and writes each output once. Run it only through receipt_run.py with the command in PROTOCOL.md, Unrun, or with a new run name. A second call writes its results and then exits 1, because results/extension-run.json already exists.
- receipt_run.py: wraps a command and writes a gzipped receipt with input hashes, exit code and time.
- common.py: paths, plus the seal check imported from the research toolkit (prt.integrity) at ../../toolkit or PRT_TOOLKIT. The toolkit is not in the public copy, so the runner and the guard tests need the full handoff layout.

run_extension.py and the files it reads are sealed; corrections go in an AMENDMENT file and a new run folder.
