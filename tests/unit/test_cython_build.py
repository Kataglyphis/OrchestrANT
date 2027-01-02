"""setup.py's Cython step: what an earlier build in the same tree may leave for the next one."""

from __future__ import annotations

import os
import shutil
import subprocess  # nosec B404
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
HUB_MODULES = "third_party/ANTfrastructure/shared/python"


@pytest.mark.source_tree
def test_a_build_writes_every_c_file_again(tmp_path: Path) -> None:
    """Cython trusts the date of a .c, so one made with older compiler directives would reach the next wheel."""
    for name in ("setup.py", "VERSION.txt"):
        shutil.copy(ROOT / name, tmp_path)
    shutil.copytree(ROOT / "build_support", tmp_path / "build_support")
    (tmp_path / HUB_MODULES).mkdir(parents=True)
    for module in (ROOT / HUB_MODULES).glob("*.py"):
        (tmp_path / HUB_MODULES / module.name).touch()
    package = tmp_path / "orchestrant"
    package.mkdir()
    (package / "__init__.py").touch()

    def build() -> str:
        """The package's C code after setup.py ran; --version compiles nothing."""
        subprocess.run(  # nosec B603
            [sys.executable, "setup.py", "--version"],
            cwd=tmp_path,
            env={**os.environ, "CYTHONIZE": "1", "ORCHESTRANT_OXIDANT": "0"},
            check=True,
        )
        return (package / "__init__.c").read_text(encoding="utf-8")

    first = build()
    with (package / "__init__.c").open("a", encoding="utf-8") as code:
        code.write("/* an earlier build's directives */\n")
    assert build() == first
