"""The Android app installs only where the libraries packed into it load."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "android" / "stage_app.py"
SPEC = importlib.util.spec_from_file_location("stage_app", SCRIPT)
assert SPEC is not None
assert SPEC.loader is not None
stage_app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stage_app)


def library(folder: Path, level: int) -> Path:
    """A file with the note that the NDK writes: two lengths, the type 1, the name and the API level."""
    file = folder / f"lib{level}.so"
    head = b"\x7fELF" + bytes(60) + b"\x08\x00\x00\x00\x84\x00\x00\x00"
    note = b"\x01\x00\x00\x00Android\x00" + level.to_bytes(4, "little")
    file.write_bytes(head + note + b"r30")
    return file


def test_the_level_comes_from_the_note(tmp_path: Path) -> None:
    """A library without the note says nothing about Android."""
    assert stage_app.android_level(library(tmp_path, 34).read_bytes()) == 34
    assert stage_app.android_level(b"\x7fELF Android") == 0


def test_a_library_for_a_newer_android_is_refused(tmp_path: Path) -> None:
    """The app would install on a phone and then find no ONNX Runtime there."""
    old, new = library(tmp_path, 24), library(tmp_path, 35)
    stage_app.check_levels([old, library(tmp_path, 34)], 34)
    with pytest.raises(
        SystemExit, match=r"lib35.so is built for Android API 35.*API 34"
    ):
        stage_app.check_levels([old, new], 34)
