"""The timing scripts run yolo-monitor's Detector: the diagnostic's older wiring preprocesses once for two runs."""

from __future__ import annotations

import importlib
from pathlib import Path
from types import SimpleNamespace

import pytest


SCRIPTS = Path(__file__).resolve().parents[3] / "scripts/linux"


@pytest.mark.usefixtures("runtime")
@pytest.mark.parametrize("name", ["ai_regression_run", "perf_host_run"])
def test_every_timed_capture_gets_the_products_detector(
    name: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Without it half of a frame's preprocessing is missing from the milliseconds."""
    if name == "perf_host_run":
        pytest.importorskip("resource", reason="the script reads its peak memory")
    monkeypatch.syspath_prepend(SCRIPTS)
    script = importlib.import_module(name)
    given: list[tuple[object, ...]] = []
    diagnostic = SimpleNamespace(
        FIXTURE_SHA256="",
        check_hash=lambda *_: None,
        capture=lambda *args: given.append(args[5:]) or [],
    )
    monkeypatch.setattr(script, "load_diagnostic", lambda: diagnostic)
    monkeypatch.setattr(script.providers, "create_session", lambda *_, **__: None)
    monkeypatch.setattr(script.cv2, "imread", lambda *_: "frame")
    script.detector(
        SimpleNamespace(model="", fixture="", out=str(tmp_path / "found"), threads=None)
    )
    product = importlib.import_module("orchestrant.yolo.core.detector")
    assert given
    assert all(detector == (product,) for detector in given)
