"""Compare the clean rerun with run-1 under PROTOCOL.md, Rerun tolerance, and write results/rerun.json once.

Usage, from the package folder:
    environment/.venv/bin/python -B validate/compare_rerun.py
"""
import gzip
import hashlib
import json
import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = "results/extension/run-1/extension-results.json"
RERUN = "results/extension/rerun-1/extension-results.json"
RECEIPT = "results/extension/receipt-rerun-1.json.gz"
TOL = 1e-9
COMMANDS = [
    "cd environment && UV_NO_CACHE=1 PYTHONDONTWRITEBYTECODE=1 uv sync --frozen --no-cache --python 3.13",
    "cd ~/workspace/Personal/professor-research/toolkit && python3 -m prt heavy -- ../projects/study-011/environment/.venv/bin/python -B "
    "../projects/study-011/scripts/receipt_run.py results/extension/receipt-rerun-1.json.gz "
    "private/src/MetricEval/supplementary_materials/data/MetricEval_SummEval.csv results/split.json src/reliability.py "
    "scripts/run_extension.py -- environment/.venv/bin/python scripts/run_extension.py rerun-1",
    "environment/.venv/bin/python -B validate/validate_extension.py --results " + RERUN + " --receipt " + RECEIPT + " --no-corruption",
    "environment/.venv/bin/python -B validate/compare_rerun.py",
]


def sha256(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel), encoding="utf-8") as f:
        return json.load(f)


def walk(a, b, path, diffs, stats):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            sub = f"{path}.{k}" if path else k
            if k not in a or k not in b:
                diffs.append(f"{sub}: present in only one run")
            else:
                walk(a[k], b[k], sub, diffs, stats)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for n, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{n}]", diffs, stats)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        stats["numbers"] += 1
        d = abs(a - b)
        stats["max_abs_diff"] = max(stats["max_abs_diff"], d)
        if not d <= TOL:
            diffs.append(f"{path}: {a!r} against {b!r}")
    else:
        stats["exact"] += 1
        if a != b:
            diffs.append(f"{path}: {a!r} against {b!r}")


def main():
    first, rerun = load(FIRST), load(RERUN)
    diffs, stats = [], {"numbers": 0, "exact": 0, "max_abs_diff": 0.0}
    walk(first, rerun, "", diffs, stats)
    readings = {"primary": (first["primary"]["reading"], rerun["primary"]["reading"])}
    readings.update({k: (v, rerun["secondary_phi_readings"].get(k)) for k, v in first["secondary_phi_readings"].items()})
    readings_match = all(a == b for a, b in readings.values())
    with gzip.open(os.path.join(PKG, RECEIPT), "rt", encoding="utf-8") as f:
        receipt = json.load(f)
    freeze = load("results/freeze.json")["files"]
    inputs_sealed = all(freeze.get(k) == v for k, v in receipt["input_sha256"].items())
    with open(os.path.join(PKG, "results/extension/rerun-1/FAILED.json"), encoding="utf-8") as f:
        failed_tail = json.load(f)["traceback"].strip().splitlines()[-1]
    val = subprocess.run([sys.executable, "-B", "validate/validate_extension.py", "--results", RERUN, "--receipt", RECEIPT,
                          "--no-corruption"], cwd=PKG, capture_output=True, text=True,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    record = {
        "label": "clean rerun",
        "environment": "fresh environment/.venv created from environment/uv.lock with uv sync --frozen --no-cache "
                       "(numpy, scipy and pytest wheels downloaded from PyPI and checked against the lockfile hashes, "
                       "no uv cache), CPython 3.13.14, bytecode writing off (python -B, PYTHONDONTWRITEBYTECODE=1); "
                       "the runner keeps no result cache and wrote into a new folder, results/extension/rerun-1",
        "commands": COMMANDS,
        "compared": ["primary", "secondary_phi_readings", "per_metric (45 columns)", "raw_score_phi", "bootstrap",
                     "controls", "cohort", "versions"],
        "values_compared": {"numeric": stats["numbers"], "exact (labels, flags, nulls)": stats["exact"]},
        "excluded_fields": ["timings: progress.jsonl timestamps and the receipt's seconds",
                            "run bookkeeping: results/extension-run.json, which the rerun could not write (below)"],
        "tolerances": {"numbers": f"{TOL:g} absolute (PROTOCOL.md, Rerun tolerance)", "readings": "exact",
                       "labels, flags, integers and nulls": "exact"},
        "matched": not diffs and readings_match and inputs_sealed,
        "differences": diffs,
        "largest_numeric_difference": stats["max_abs_diff"],
        "byte_identical": sha256(FIRST) == sha256(RERUN),
        "sha256": {FIRST: sha256(FIRST), RERUN: sha256(RERUN)},
        "readings": {k: {"run-1": a, "rerun-1": b} for k, (a, b) in readings.items()},
        "receipt": {"path": RECEIPT, "returncode": receipt["returncode"], "seconds": receipt["seconds"],
                    "input_hashes_match_seal": inputs_sealed},
        "runner_exit": "exit 1, expected: the runner writes extension-results.json and progress.jsonl, then its last step "
                       "creates results/extension-run.json with exclusive mode, which run-1 already wrote, so it keeps "
                       f"FAILED.json in rerun-1 ({failed_tail}). The progress log shows 'done' before 'failed'.",
        "validator_on_rerun": {"command": COMMANDS[2], "exit_code": val.returncode,
                               "last_line": val.stdout.strip().splitlines()[-1] if val.stdout.strip() else val.stderr[-300:]},
    }
    with open(os.path.join(PKG, "results/rerun.json"), "x", encoding="utf-8") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"matched {record['matched']}; {stats['numbers']} numbers and {stats['exact']} exact values compared; "
          f"largest difference {stats['max_abs_diff']:.3g}; byte identical {record['byte_identical']}; "
          f"validator on rerun exit {val.returncode}")
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
