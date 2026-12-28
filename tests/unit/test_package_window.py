"""The packages' window: which platforms carry Flet, and that no package carries only half of it."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from types import SimpleNamespace

import pytest
from packaging.requirements import Requirement

from orchestrant import engines


ROOT = Path(__file__).parents[2]
PLATFORMS = {
    "linux": [("linux", "x86_64"), ("linux", "aarch64")],
    "windows-x64": [("win32", "AMD64")],
    None: [("win32", "ARM64"), ("linux", "riscv64"), ("darwin", "arm64")],
}


def _flet_pin(extra: str) -> Requirement:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pins = map(Requirement, project["project"]["optional-dependencies"][extra])
    return next(pin for pin in pins if pin.name == "flet")


@pytest.mark.parametrize("name", PLATFORMS, ids=str)
def test_the_packages_carry_flet_where_they_carry_its_client(name: str | None) -> None:
    """The extra's marker and app.json's list name the same platforms, or one half would ship alone."""
    app = json.loads((ROOT / "packaging/app.json").read_text(encoding="utf-8"))
    marker = _flet_pin("app").marker
    assert marker is not None
    for system, machine in PLATFORMS[name]:
        chosen = marker.evaluate(
            {"sys_platform": system, "platform_machine": machine, "extra": "app"}
        )
        assert chosen is (name in app["flet_client"]), (system, machine)


def test_the_packages_pin_the_viewers_flet() -> None:
    """One Flet release for the packaged window and the frontend extra."""
    assert _flet_pin("app").specifier == _flet_pin("frontend").specifier


@pytest.mark.parametrize(
    ("packaged", "flet", "client", "expected"),
    [
        (True, "runtime", "flet", ("flet", None)),
        (True, "runtime", "flet.exe", ("flet", None)),
        (True, "runtime", None, ("flet", engines.FLET_WITHOUT_CLIENT)),
        (True, "runtime", "readme", ("flet", engines.FLET_WITHOUT_CLIENT)),
        (True, None, "flet", ("opencv", engines.CLIENT_WITHOUT_FLET)),
        (True, None, None, ("opencv", None)),
        (True, "tests", None, ("flet", None)),
        (False, "runtime", None, ("flet", None)),
        (False, None, "flet", ("opencv", None)),
    ],
    ids=[
        "linux",
        "windows",
        "no_client",
        "empty_client",
        "no_flet",
        "neither",
        "only_the_tests_flet",
        "checkout_with_flet",
        "checkout_in_the_image",
    ],
)
def test_a_package_carries_both_halves_of_flet_or_none(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    *,
    packaged: bool,
    flet: str | None,
    client: str | None,
    expected: tuple[str, str | None],
) -> None:
    """A lone half opens a download or OpenCV's window without a word; a checkout may have either."""
    monkeypatch.delenv("FLET_VIEW_PATH", raising=False)
    if client:
        (tmp_path / client).write_text("client")
        monkeypatch.setenv("FLET_VIEW_PATH", str(tmp_path))
    spec = (
        SimpleNamespace(origin=str(tmp_path / flet / "flet/__init__.py"))
        if flet
        else None
    )
    monkeypatch.setattr(engines.sys, "prefix", str(tmp_path / "runtime"))
    monkeypatch.setattr(engines.importlib.util, "find_spec", lambda _name: spec)
    monkeypatch.setattr(
        engines, "packaged_data_dir", lambda: tmp_path if packaged else None
    )
    assert engines.package_window() == expected
