"""build_support/oxidant_wheel.py: what setup.py lets into a wheel beside the Python code."""

from __future__ import annotations

import runpy
from pathlib import Path
from typing import Any

import pytest


ROOT = Path(__file__).resolve().parents[2]
GIL = ".cpython-315-x86_64-linux-gnu.so"
FREE_THREADED = ".cpython-315t-x86_64-linux-gnu.so"

pytestmark = pytest.mark.source_tree


@pytest.fixture
def rules() -> dict[str, Any]:
    """The module as setup.py runs it."""
    return runpy.run_path(str(ROOT / "build_support/oxidant_wheel.py"))


@pytest.mark.parametrize(
    ("pure", "ext_suffix", "kept"),
    [
        (True, GIL, []),
        (False, GIL, [f"_oxidant{GIL}"]),
        (False, FREE_THREADED, [f"_oxidant{FREE_THREADED}"]),
        (False, ".cp315-win_amd64.pyd", [f"_oxidant{GIL}"]),
        (False, ".cp316t-win_amd64.pyd", []),
    ],
    ids=["pure", "gil", "free_threaded", "windows_name", "no_match"],
)
def test_a_wheel_holds_only_libraries_its_tag_names(
    rules: dict[str, Any],
    tmp_path: Path,
    pure: bool,  # noqa: FBT001
    ext_suffix: str,
    kept: list[str],
) -> None:
    """A py3-none-any wheel holds no library, and a cp315t wheel none that only cp315 loads."""
    for name in (f"_oxidant{GIL}", f"_oxidant{FREE_THREADED}", "engines.py"):
        (tmp_path / name).write_bytes(b"")
    rules["prune_native"](tmp_path, pure=pure, ext_suffix=ext_suffix)
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(
        [*kept, "engines.py"]
    )


def test_every_wheel_build_drops_what_its_tag_does_not_name() -> None:
    """setup.py applies the rule after it copied the package, which brings the tree's libraries in."""
    setup = (ROOT / "setup.py").read_text(encoding="utf-8")
    copied = setup.index("        super().run()\n")
    pruned = setup.index(
        '        oxidant_wheel["prune_native"](build_lib, pure=not (CYTHONIZE or OXIDANT))\n'
    )
    assert copied < pruned
