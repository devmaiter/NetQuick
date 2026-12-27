# -*- coding: utf-8 -*-
"""The source installer must match the code it ships with."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import netquick  # noqa: E402

SCRIPT = (ROOT / "install-src.ps1").read_text(encoding="utf-8")


def _local_imports(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    return {f"{n}.py" for n in names if (ROOT / f"{n}.py").exists()}


def test_installs_the_release_of_this_version():
    assert f'else {{ "v{netquick.__version__}" }}' in SCRIPT


def test_downloads_every_module_the_app_imports():
    files = set(re.findall(r'"([\w.]+)"', re.search(r"\$files\s*=\s*@\((.*?)\)", SCRIPT).group(1)))
    needed, pending = set(), {"netquick.py"}
    while pending:
        f = pending.pop()
        needed.add(f)
        pending |= _local_imports(ROOT / f) - needed
    assert needed <= files
