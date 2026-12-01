"""Run one command and keep a gzip receipt: python3 scripts/receipt_run.py <receipt.json.gz> <input> [...] -- <cmd ...>

The command runs from the package folder with a minimal environment (no credentials), and the
receipt stores package-relative paths only.
"""
import os
import sys

from common import PKG, integrity

CLEAN_ENV = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}


def main(argv):
    sep = argv.index("--")
    receipt, inputs, cmd = argv[0], argv[1:sep], argv[sep + 1:]
    os.chdir(PKG)
    rec = integrity.run_with_receipt(cmd, receipt, cwd=None, timeout=3600, env=CLEAN_ENV, inputs=inputs)
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    print(f"receipt {receipt}: exit {rec['returncode']}, {rec['seconds']} s")
    return rec["returncode"] if rec["returncode"] is not None else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
