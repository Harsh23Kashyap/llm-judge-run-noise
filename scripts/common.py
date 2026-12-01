"""Paths and toolkit import shared by the scripts; run them from the package folder."""
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

SEED_SPLIT = 20261201
N_DEV = 30


def path(rel):
    return os.path.join(PKG, rel)


def write_json_once(rel, obj):
    """Write a result file that must not exist yet."""
    import json
    with integrity.open_new(path(rel)) as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
