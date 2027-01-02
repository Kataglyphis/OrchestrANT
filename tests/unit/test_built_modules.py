"""build_support/built_modules.py: which builds take a stored module, and what makes one the same."""

from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest


if TYPE_CHECKING:
    from collections.abc import Callable


ROOT = Path(__file__).resolve().parents[2]
NAME = "_oxidant.cpython-315-x86_64-linux-gnu.so"
TOOLS = ((sys.executable, "-c", "print('rustc 1')"),)

pytestmark = pytest.mark.source_tree


@pytest.fixture
def store_rules() -> dict[str, Any]:
    """The module as setup.py runs it."""
    return runpy.run_path(str(ROOT / "build_support/built_modules.py"))


@pytest.fixture
def source(tmp_path: Path) -> Path:
    """A crate with one file."""
    crate = tmp_path / "native"
    (crate / "src").mkdir(parents=True)
    (crate / "src/lib.rs").write_text("fn one() {}", encoding="utf-8")
    return crate


@pytest.fixture
def build(
    store_rules: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Callable[[str, str], tuple[bool, bytes]]:
    """One run with a mode and a key: whether the store had the module, and the module."""
    store = tmp_path / "store"
    store.mkdir()
    monkeypatch.setenv(store_rules["STORE_VARIABLE"], str(store))
    runs: list[str] = []

    def run(mode: str, key: str) -> tuple[bool, bytes]:
        monkeypatch.setenv(store_rules["MODE_VARIABLE"], mode)
        runs.append(mode)
        module = tmp_path / f"checkout {len(runs)}" / NAME

        def compiled() -> None:
            module.parent.mkdir()
            module.write_bytes(f"run {len(runs)}".encode())

        taken = store_rules["built_once"](module, lambda: key, compiled)
        return taken, module.read_bytes()

    return run


def test_a_pull_request_takes_what_the_same_inputs_gave(
    build: Callable[[str, str], tuple[bool, bytes]],
) -> None:
    """The kept module comes back for its own key, and another key compiles."""
    assert build("keep", "a") == (False, b"run 1")
    assert build("take", "a") == (True, b"run 1")
    assert build("take", "b") == (False, b"run 3")


def test_only_a_keeping_run_fills_the_store_and_it_always_compiles(
    build: Callable[[str, str], tuple[bool, bytes]],
) -> None:
    """What a pull request compiles stays its own, and the nightly never trusts the store."""
    assert build("take", "a") == (False, b"run 1")
    assert build("take", "a") == (False, b"run 2")
    assert build("keep", "a") == (False, b"run 3")
    assert build("keep", "a") == (False, b"run 4")
    assert build("take", "a") == (True, b"run 4")


@pytest.mark.parametrize("mode", ["", "other"])
def test_without_a_mode_every_build_compiles(
    build: Callable[[str, str], tuple[bool, bytes]], mode: str
) -> None:
    """A local build, which no lane gave a mode."""
    build("keep", "a")
    assert build(mode, "a") == (False, b"run 2")


def test_the_store_keeps_the_newest_entries(
    store_rules: dict[str, Any], tmp_path: Path
) -> None:
    """Old states of develop leave the lane's cache."""
    for age, name in enumerate(("new", "older", "oldest")):
        (tmp_path / name).mkdir()
        os.utime(tmp_path / name, (1000 - age, 1000 - age))
    store_rules["drop_old"](tmp_path, kept=2)
    assert sorted(path.name for path in tmp_path.iterdir()) == ["new", "older"]


def test_every_input_changes_the_key(store_rules: dict[str, Any], source: Path) -> None:
    """Sources, file names, tools, the module's name and the compilers' environment."""
    key = store_rules["module_key"]
    plain = key([source], TOOLS, NAME, {})
    assert key([source], TOOLS, NAME, {}) == plain
    newer = ((sys.executable, "-c", "print('rustc 2')"),)
    keys = {
        plain,
        key([source], newer, NAME, {}),
        key([source], TOOLS, f"{NAME}t", {}),
        key([source], TOOLS, NAME, {"RUSTFLAGS": "-Ctarget-cpu=native"}),
        key([source], TOOLS, NAME, {"CARGO_PROFILE_RELEASE_LTO": "off"}),
    }
    (source / "src/lib.rs").write_text("fn two() {}", encoding="utf-8")
    keys.add(key([source], TOOLS, NAME, {}))
    (source / "src/lib.rs").rename(source / "src/main.rs")
    keys.add(key([source], TOOLS, NAME, {}))
    assert len(keys) == 7


def test_what_a_build_writes_leaves_the_key(
    store_rules: dict[str, Any], source: Path
) -> None:
    """Cargo's output and the run's own variables say nothing about the module."""
    key = store_rules["module_key"]
    plain = key([source], TOOLS, NAME, {})
    (source / "target").mkdir()
    (source / "target/lib.rlib").write_bytes(b"out")
    assert key([source], TOOLS, NAME, {"HOME": "/other"}) == plain


def test_the_key_reads_sources_that_exist() -> None:
    """A renamed directory would leave the key without its files."""
    rules = runpy.run_path(str(ROOT / "build_support/oxidant_wheel.py"))
    for path in rules["MODULE_INPUTS"]:
        assert (ROOT / path).exists(), path
