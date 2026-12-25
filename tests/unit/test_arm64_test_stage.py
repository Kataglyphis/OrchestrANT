"""Stage-Arm64Tests.ps1 copies every hub contract the staged suite reads."""

from __future__ import annotations

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = ROOT / "third_party" / "ANTfrastructure" / "shared" / "contracts"
STAGE = ROOT / "scripts" / "windows" / "Stage-Arm64Tests.ps1"
SUITES = ("tests", "benchmarks")


def _read_contracts() -> set[str]:
    """The hub contract file names that a staged test source names."""
    names = {p.name for p in CONTRACTS.glob("*.json")}
    sources = (
        p.read_text(encoding="utf-8")
        for suite in SUITES
        for p in (ROOT / suite).rglob("*.py")
    )
    return {name for text in sources for name in names if name in text}


def test_every_read_contract_is_staged() -> None:
    """Every hub contract a test names is in the arm64 stage list."""
    # The staged tree carries no third_party/, so this proves itself on a checkout only.
    if not CONTRACTS.is_dir():
        pytest.skip("no hub checkout beside the tests")
    read = _read_contracts()
    assert "openai-tool-calls.json" in read
    stage = STAGE.read_text(encoding="utf-8")
    missing = sorted(
        n
        for n in read
        if f"third_party/ANTfrastructure/shared/contracts/{n}" not in stage
    )
    assert not missing, f"Stage-Arm64Tests.ps1 does not stage {missing}"


def test_the_hub_version_pins_are_staged() -> None:
    """test_third_party_notices.py reads versions.env while pytest collects it."""
    pins = "third_party/ANTfrastructure/linux/scripts/01-core/versions.env"
    assert f'"{pins}"' in STAGE.read_text(encoding="utf-8")


def test_the_hubs_notice_core_is_staged() -> None:
    """scripts/third_party_notices.py imports it, and tests/unit/conftest.py loads that script for every unit test."""
    core = "third_party/ANTfrastructure/linux/scripts/06-packaging/third_party_notices_core.py"
    assert (ROOT / core).is_file() or not CONTRACTS.is_dir()
    assert f'"{core}"' in STAGE.read_text(encoding="utf-8")


def test_the_line_ending_rules_are_staged() -> None:
    """test_third_party_notices.py reads .gitattributes for the licence texts it keeps byte for byte."""
    assert '".gitattributes"' in STAGE.read_text(encoding="utf-8")
