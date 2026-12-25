"""The packaged DirectML flavor must choose its own physical vendor by default."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from orchestrant.smoke import directml
from orchestrant.yolo.cli import default_gpu, parse_args


ROOT = Path(__file__).resolve().parents[2]


def test_candidate_builder_binds_vendor_marker_to_all_formats() -> None:
    """The same vendor marker is selected and checked in finished packages."""
    builder = (ROOT / "scripts/windows/Build-DirectML.ps1").read_text(encoding="utf-8")
    verifier = (ROOT / "scripts/windows/Test-DirectMLRuntime.ps1").read_text(
        encoding="utf-8"
    )
    assert "packaging/directml-vendor-$Vendor.txt" in builder
    assert "share/orchestrant/directml-vendor.txt" in builder
    assert "share/orchestrant/directml-vendor.txt" in verifier
    for vendor in ("amd", "nvidia"):
        assert (ROOT / f"packaging/directml-vendor-{vendor}.txt").read_text(
            encoding="utf-8"
        ).strip() == vendor


@pytest.mark.parametrize(("vendor", "index"), [("amd", 3), ("nvidia", 2)])
def test_packaged_vendor_sets_default_index(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, vendor: str, index: int
) -> None:
    """A GPU flavor defaults to strict DirectML on its matching adapter."""
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path))
    (tmp_path / "directml-vendor.txt").write_text(vendor + "\n", encoding="utf-8")
    seen = []
    monkeypatch.setattr(
        directml,
        "physical_adapter",
        lambda value: (seen.append(value) or index, vendor),
    )
    args = parse_args([])
    assert (args.device, args.gpu, seen) == ("directml", index, [vendor])
    explicit_auto = parse_args(["--device", "auto"])
    assert (explicit_auto.device, explicit_auto.gpu, seen) == (
        "auto",
        0,
        [vendor],
    )


@pytest.mark.parametrize(("vendor", "index"), [("amd", 3), ("nvidia", 2)])
def test_diagnostic_default_is_the_monitors_adapter(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, vendor: str, index: int
) -> None:
    """The parity diagnostic asks the same owner, and only for DirectML."""
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path))
    (tmp_path / "directml-vendor.txt").write_text(vendor + "\n", encoding="utf-8")
    seen = []
    monkeypatch.setattr(
        directml,
        "physical_adapter",
        lambda value: (seen.append(value) or index, vendor),
    )
    assert default_gpu("directml") == index
    assert default_gpu("cuda") == 0
    assert seen == [vendor]


def test_explicit_index_and_cpu_do_not_enumerate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """User-provided index and CPU choices remain authoritative."""
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path))
    (tmp_path / "directml-vendor.txt").write_text("nvidia\n", encoding="utf-8")

    def unexpected(_vendor: str) -> tuple[int, str]:
        message = "explicit user choice must not enumerate adapters"
        raise AssertionError(message)

    monkeypatch.setattr(directml, "physical_adapter", unexpected)
    explicit_index = parse_args(["--gpu", "7"])
    assert (explicit_index.device, explicit_index.gpu) == ("directml", 7)
    explicit_auto = parse_args(["--device", "auto", "--gpu", "5"])
    assert (explicit_auto.device, explicit_auto.gpu) == ("auto", 5)
    explicit_auto_default = parse_args(["--device", "auto"])
    assert (explicit_auto_default.device, explicit_auto_default.gpu) == ("auto", 0)
    assert (
        parse_args(["--device", "cpu"]).device,
        parse_args(["--device", "cpu"]).gpu,
    ) == ("cpu", 0)


def test_unavailable_or_invalid_vendor_fails_clearly(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Absent hardware and invalid package metadata fail with a CPU escape hatch."""
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path))
    marker = tmp_path / "directml-vendor.txt"
    marker.write_text("nvidia\n", encoding="utf-8")

    def unavailable(_vendor: str) -> tuple[int, str]:
        message = "No physical DXGI adapter of nvidia was found"
        raise RuntimeError(message)

    monkeypatch.setattr(directml, "physical_adapter", unavailable)
    with pytest.raises(SystemExit):
        parse_args([])
    assert "use --device cpu" in capsys.readouterr().err
    marker.write_text("intel\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        parse_args([])
    assert "Invalid DirectML package vendor marker" in capsys.readouterr().err


def test_generic_and_linux_defaults_remain_zero(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Non-vendor and Linux installs retain the existing automatic default."""
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path))
    assert parse_args([]).gpu == 0
    (tmp_path / "directml-vendor.txt").write_text("nvidia\n", encoding="utf-8")
    monkeypatch.setattr(sys, "platform", "linux")
    assert parse_args([]).gpu == 0


def test_only_a_vendor_with_a_package_is_chosen(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without a vendor AMD and NVIDIA compete; an Intel card is refused, however big it is."""
    cards = [
        SimpleNamespace(description=name, vendor=vendor, flags=0, vram=vram)
        for name, vendor, vram in (
            ("Intel", 0x8086, 32768),
            ("AMD", 0x1002, 16384),
            ("NVIDIA", 0x10DE, 8192),
        )
    ]
    monkeypatch.setattr(directml.dxgi_adapters, "adapters", lambda: cards)
    assert directml.physical_adapter() == (1, "AMD")
    assert directml.physical_adapter("nvidia") == (2, "NVIDIA")
    del cards[1:]
    with pytest.raises(RuntimeError, match="amd or nvidia"):
        directml.physical_adapter()
