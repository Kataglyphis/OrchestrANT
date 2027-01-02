"""build_support/oxidant_wheel.py: what setup.py lets into a wheel beside the Python code."""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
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
    ("keep_module", "ext_suffix", "kept"),
    [
        (False, GIL, []),
        (True, GIL, [f"_oxidant{GIL}"]),
        (True, FREE_THREADED, [f"_oxidant{FREE_THREADED}"]),
        (True, ".cp315-win_amd64.pyd", [f"_oxidant{GIL}"]),
        (True, ".cp316t-win_amd64.pyd", []),
    ],
    ids=["pure_or_own_module", "gil", "free_threaded", "windows_name", "no_match"],
)
def test_a_wheel_holds_only_libraries_its_tag_names(
    rules: dict[str, Any],
    tmp_path: Path,
    keep_module: bool,  # noqa: FBT001
    ext_suffix: str,
    kept: list[str],
) -> None:
    """A cp315t wheel takes no module that only cp315 loads, and no wheel a compiled file of an earlier build."""
    stale = (f"gone{GIL}", f"gone{FREE_THREADED}", "plain.pyd")
    for name in (*stale, f"_oxidant{GIL}", f"_oxidant{FREE_THREADED}", "engines.py"):
        (tmp_path / name).write_bytes(b"")
    rules["prune_native"](tmp_path, keep_module=keep_module, ext_suffix=ext_suffix)
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(
        [*kept, "engines.py"]
    )


@pytest.mark.parametrize("keep_module", [True, False])
def test_the_crate_notices_stay_only_with_the_module(
    rules: dict[str, Any],
    tmp_path: Path,
    keep_module: bool,  # noqa: FBT001
) -> None:
    """A wheel that lost its library does not claim its crates."""
    (tmp_path / f"_oxidant{GIL}").write_bytes(b"")
    (tmp_path / rules["NOTICES_DIR"]).mkdir()
    rules["prune_native"](tmp_path, keep_module=keep_module, ext_suffix=GIL)
    assert (tmp_path / rules["NOTICES_DIR"]).exists() is keep_module


def test_the_policy_names_files_from_this_repositorys_root(
    rules: dict[str, Any],
) -> None:
    """The hub's stager resolves each text of OxidANT's policy, and this repository's own, from one root."""
    if not (ROOT / rules["OXIDANT"] / "packaging").is_dir():
        pytest.skip("no OxidANT checkout")
    packages = rules["crate_policy"](ROOT)["packages"]
    paths = {
        item["path"]
        for entry in packages.values()
        for item in entry.get("files", [])
        if item["root"] == "workspace"
    }
    assert "LICENSE" in paths
    assert [path for path in sorted(paths) if not (ROOT / path).is_file()] == []


def test_the_module_never_builds_without_its_crate_notices(
    rules: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stager gets the locked graph of native/, OxidANT's policy and the wheel's target; its failure is the build's."""
    calls: list[list[str]] = []

    def run(command: list[str], **options: object) -> SimpleNamespace:
        calls.append(command)
        if command[0] == "cargo":
            return SimpleNamespace(stdout=b'{"workspace_root": "native"}')
        metadata = Path(command[command.index("--metadata") + 1])
        assert json.loads(metadata.read_text(encoding="utf-8")) == {
            "workspace_root": str(ROOT)
        }
        if options.get("check"):
            raise subprocess.CalledProcessError(1, command)
        return SimpleNamespace(returncode=1)

    stage = rules["stage_notices"]
    monkeypatch.setitem(stage.__globals__, "crate_policy", lambda _root: {})
    monkeypatch.setattr(subprocess, "run", run)
    stale = tmp_path / rules["NOTICES_DIR"]
    stale.mkdir()
    with pytest.raises(subprocess.CalledProcessError):
        stage(tmp_path, "aarch64-unknown-linux-gnu", ROOT)
    cargo, stager = calls
    assert "--locked" in cargo
    assert cargo[-1] == stager[stager.index("--target") + 1]
    assert cargo[-1] == "aarch64-unknown-linux-gnu"
    assert stager[1] == str(ROOT / rules["STAGER"])
    assert not stale.exists()


def test_a_source_build_on_another_system_goes_on_without_the_notices(
    rules: dict[str, Any],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The hub's stager refuses macOS, where pip builds this package for its own machine alone."""

    def run(*_command: object, **_options: object) -> None:
        pytest.fail("nothing is staged on macOS")

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(sys, "platform", "darwin")
    rules["stage_notices"](tmp_path, "aarch64-apple-darwin", ROOT)
    assert "do not publish it" in caplog.text


def test_no_lane_runs_where_a_wheel_gets_no_notices() -> None:
    """A macOS lane needs a stager that runs there before it may publish a wheel."""
    lanes = sorted((ROOT / ".github").rglob("*.yml"))
    assert lanes
    assert [
        lane.name for lane in lanes if "macos" in lane.read_text("utf-8").lower()
    ] == []


def test_setup_stages_the_notices_beside_each_module_it_builds() -> None:
    """The build command calls the stager after cargo or the copy, for the target it built."""
    setup = (ROOT / "setup.py").read_text(encoding="utf-8")
    built = setup.index('            built_modules["built_once"](module, key, build)\n')
    staged = setup.index(
        '            oxidant_wheel["stage_notices"](module.parent, target)\n'
    )
    assert built < staged
    assert '    setup_kwargs["cmdclass"]["build_rust"] = BuildRust\n' in setup


def test_every_wheel_build_drops_what_its_tag_does_not_name() -> None:
    """setup.py applies the rule after it copied the package, which brings the tree's libraries in."""
    setup = (ROOT / "setup.py").read_text(encoding="utf-8")
    copied = setup.index("        super().run()\n")
    pruned = setup.index(
        '        oxidant_wheel["prune_native"](build_lib, keep_module=CYTHONIZE and not OXIDANT)\n'
    )
    assert copied < pruned
