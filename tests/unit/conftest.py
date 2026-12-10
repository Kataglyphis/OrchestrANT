"""Fixtures shared by the unit tests under tests/unit."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from .third_party_notices_fixtures import NATIVE_TOML


if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def native_toml(tmp_path: Path) -> Path:
    """The curated native components for the fixture packages."""
    path = tmp_path / "native.toml"
    path.write_text(NATIVE_TOML, encoding="utf-8")
    return path
