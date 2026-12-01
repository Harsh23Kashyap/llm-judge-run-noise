"""The sealed runner must refuse to start on a broken seal and must never overwrite results."""
import json
import os

import pytest

import run_extension as rx
from prt import integrity


def make_pkg(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("protocol\n")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit):
        rx.check_seal_or_exit(str(tmp_path))


def test_refuses_when_sealed_file_changed(tmp_path):
    pkg = make_pkg(tmp_path)
    (pkg / "PROTOCOL.md").write_text("edited after the seal\n")
    with pytest.raises(SystemExit):
        rx.check_seal_or_exit(str(pkg))


def test_accepts_intact_seal(tmp_path):
    rx.check_seal_or_exit(str(make_pkg(tmp_path)))


def test_refuses_existing_run_folder(tmp_path):
    rx.make_run_dir(str(tmp_path), "run-1")
    with pytest.raises(FileExistsError):
        rx.make_run_dir(str(tmp_path), "run-1")


def test_write_once_refuses_overwrite(tmp_path):
    p = tmp_path / "out.json"
    rx.write_once(str(p), {"a": 1})
    with pytest.raises(FileExistsError):
        rx.write_once(str(p), {"a": 2})
    assert json.loads(p.read_text()) == {"a": 1}


def test_seal_itself_cannot_be_replaced(tmp_path):
    pkg = make_pkg(tmp_path)
    with pytest.raises(FileExistsError):
        integrity.seal(str(pkg), ["PROTOCOL.md"])
    assert os.path.exists(pkg / "results" / "freeze.json")


def test_write_once_handles_numpy_scalars(tmp_path):
    import numpy as np
    p = tmp_path / "np.json"
    rx.write_once(str(p), {"flag": np.True_, "x": np.float64(.5), "n": np.int64(3)})
    assert json.loads(p.read_text()) == {"flag": True, "x": .5, "n": 3}
