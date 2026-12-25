"""Fixtures shared by the unit tests under tests/unit."""

from __future__ import annotations

import importlib
import os
from typing import TYPE_CHECKING, Any

import pytest

from .third_party_notices_fixtures import NATIVE_TOML


if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(scope="session")
def bridge() -> Any:  # noqa: ANN401
    """``orchestrant._oxidant``, or a skip without it; ``ORCHESTRANT_REQUIRE_OXIDANT=1``, as in CI, fails instead."""
    oxidant = importlib.import_module("orchestrant.oxidant")
    if not oxidant.available():
        if os.environ.get("ORCHESTRANT_REQUIRE_OXIDANT") == "1":
            pytest.fail(
                "ORCHESTRANT_REQUIRE_OXIDANT=1 but orchestrant._oxidant is not built"
            )
        pytest.skip("no orchestrant._oxidant here; ORCHESTRANT_OXIDANT=1 builds it")
    return oxidant.load()


@pytest.fixture
def native_toml(tmp_path: Path) -> Path:
    """The curated native components for the fixture packages."""
    path = tmp_path / "native.toml"
    path.write_text(NATIVE_TOML, encoding="utf-8")
    return path
