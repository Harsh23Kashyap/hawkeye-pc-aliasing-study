import json
import os
import shutil
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(PKG, "scripts", "run_extension.py")


def _copy_pkg(tmp):
    root = tmp / "projects" / "pkg"
    shutil.copytree(os.path.join(PKG, "src"), root / "src")
    shutil.copytree(os.path.join(PKG, "scripts"), root / "scripts")
    toolkit = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit", "prt")
    shutil.copytree(toolkit, tmp / "toolkit" / "prt", ignore=shutil.ignore_patterns("__pycache__"))
    (root / "results").mkdir()
    return root


def _run(root, out):
    return subprocess.run([sys.executable, str(root / "scripts" / "run_extension.py"), str(out)],
                          capture_output=True, text=True, timeout=60)


def test_refuses_without_seal(tmp_path):
    root = _copy_pkg(tmp_path)
    r = _run(root, root / "results" / "extension")
    assert r.returncode != 0 and "no seal" in r.stderr


def test_refuses_broken_seal(tmp_path):
    root = _copy_pkg(tmp_path)
    (root / "results" / "freeze.json").write_text(json.dumps({"files": {"src/cachesim.py": "0" * 64}}))
    r = _run(root, root / "results" / "extension")
    assert r.returncode != 0 and "seal broken" in r.stderr


def test_refuses_to_overwrite(tmp_path):
    root = _copy_pkg(tmp_path)
    (root / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    out = root / "results" / "extension"
    out.mkdir()
    (out / "results.json").write_text("{}")
    r = _run(root, out)
    assert r.returncode != 0 and "refusing to overwrite" in r.stderr
    assert (out / "results.json").read_text() == "{}"
