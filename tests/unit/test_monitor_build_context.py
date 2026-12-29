"""Monitor start-up: what a failed step stops and releases; no camera, model or GPU is touched."""

from __future__ import annotations

import argparse
import json
from collections import deque
from types import SimpleNamespace
from typing import TYPE_CHECKING

import numpy as np
import pytest


# monitor imports OpenCV and ONNX Runtime, which the free-threaded leg may not install.
pytest.importorskip("cv2", reason="OpenCV has no free-threaded wheel")
pytest.importorskip("onnxruntime", reason="the chain ONNX Runtime is GIL-only")

from orchestrant import engines, oxidant
from orchestrant.yolo import monitor, self_test, startup
from orchestrant.yolo.core import detector


if TYPE_CHECKING:
    from pathlib import Path

_started: list[_Monitor] = []


class _Monitor:
    def __init__(self, *, gpu_device_id: int) -> None:
        self.gpu_device_id = gpu_device_id
        self.shut_down = 0
        _started.append(self)

    def get_stats(self) -> SimpleNamespace:
        return SimpleNamespace(
            ram_total_gb=8.0, gpu_name="N/A", gpu_memory_total_gb=0.0
        )

    def shutdown(self) -> None:
        self.shut_down += 1


class _Camera:
    opens = True

    def __init__(self, config: object) -> None:
        self.config = config

    def open(self) -> bool:
        return _Camera.opens

    def get_info(self) -> dict[str, str]:
        return {"backend": "opencv"}


def _args(backend: str = "opencv") -> argparse.Namespace:
    return argparse.Namespace(
        backend=backend,
        engine="python",
        camera=0,
        width=640,
        height=480,
        fps=30,
        ui="opencv",
        gpu=0,
        model="m.onnx",
        cpu_history=1,
        conf=0.25,
        no_display=True,
        map=False,
        map_size=260,
        cpu_plot=False,
        debug_boxes=False,
        debug_output=False,
        debug_detections=False,
    )


def _session(metadata: dict[str, str] | None = None) -> SimpleNamespace:
    model_input = SimpleNamespace(name="x", shape=[1, 3, 320, 320])
    meta = SimpleNamespace(custom_metadata_map=metadata or {})
    return SimpleNamespace(
        get_providers=lambda: ["CPUExecutionProvider"],
        get_inputs=lambda: [model_input],
        get_modelmeta=lambda: meta,
    )


def _names(wired: pytest.MonkeyPatch, layout: str) -> SimpleNamespace:
    """Start-up opens a model whose metadata names this output layout."""
    session = _session({"kataglyphis.output": layout})
    for module in (startup, self_test):
        wired.setattr(module, "session_for", lambda _args, _model: session)
    return session


@pytest.fixture
def wired(monkeypatch: pytest.MonkeyPatch) -> pytest.MonkeyPatch:
    """Replace every part start-up would touch: camera, model, GPU, window."""
    _Camera.opens = True
    _started.clear()
    monkeypatch.setattr(startup, "find_gstreamer_launch", lambda: (None, "absent"))
    monkeypatch.setattr(startup, "SystemMonitor", _Monitor)
    monkeypatch.setattr(startup, "CameraCapture", _Camera)
    for module in (startup, self_test):
        monkeypatch.setattr(module, "session_for", lambda _args, _model: _session())
    monkeypatch.setattr(detector, "wants_stretch", lambda _session: False)
    monkeypatch.setattr(startup, "_log_platform_info", lambda _stats: None)
    monkeypatch.setattr(startup, "_get_cpu_model", lambda: "cpu")
    monkeypatch.setattr(startup, "PowerMonitor", lambda: "power")
    monkeypatch.setattr(startup, "_init_viewer", lambda *_args: (None, None))
    return monkeypatch


def _no_model(_args: object, _model: object) -> None:
    message = "no model"
    raise OSError(message)


@pytest.mark.usefixtures("wired")
def test_missing_gstreamer_stops_before_the_system_monitor() -> None:
    """A backend that cannot run starts nothing."""
    with pytest.raises(monitor.MonitorInitError, match="GStreamer backend requested"):
        monitor.build_context(_args("gstreamer"), deque())
    assert _started == []


def test_failed_model_load_shuts_the_monitor_down(wired: pytest.MonkeyPatch) -> None:
    """The cause stays attached and the system monitor's threads end."""
    wired.setattr(startup, "session_for", _no_model)
    with pytest.raises(monitor.MonitorInitError, match="Failed to load model") as err:
        monitor.build_context(_args(), deque())
    assert isinstance(err.value.__cause__, OSError)
    assert _started[-1].shut_down == 1


@pytest.mark.usefixtures("wired")
def test_failed_camera_shuts_the_monitor_down() -> None:
    """The system monitor's threads end when the camera does not open."""
    _Camera.opens = False
    with pytest.raises(monitor.MonitorInitError, match="Failed to open camera"):
        monitor.build_context(_args(), deque())
    assert _started[-1].shut_down == 1


def test_context_carries_each_part(wired: pytest.MonkeyPatch) -> None:
    """A clean start keeps the monitor running and fills the context."""
    wired.setenv("KATAGLYPHIS_CPU_TDP_WATTS", "45")
    log_buffer: deque[str] = deque()
    ctx = monitor.build_context(_args(), log_buffer)
    assert ctx.detector.input_name == "x"
    assert ctx.cpu_tdp_watts == 45.0
    assert ctx.cpu_history.maxlen == 2
    assert ctx.log_buffer is log_buffer
    assert ctx.hardware_info["cpu_model"] == "cpu"
    assert _started[-1].shut_down == 0
    assert ctx.tracks == {}
    assert ctx.detector.layout is None


def test_context_carries_the_layout_the_model_names(wired: pytest.MonkeyPatch) -> None:
    """The layout is read once, when the session opens, and every frame is decoded by it."""
    _names(wired, "cxcywh_scores_by_anchor")
    ctx = monitor.build_context(_args(), deque())
    assert ctx.detector.layout == "cxcywh_scores_by_anchor"


def test_an_unknown_output_layout_stops_the_start_and_names_the_value(
    wired: pytest.MonkeyPatch,
) -> None:
    """A model that names a layout nobody decodes never reaches the camera."""
    _names(wired, "yolo_v99")
    with pytest.raises(monitor.MonitorInitError, match="Failed to load model") as err:
        monitor.build_context(_args(), deque())
    assert "'yolo_v99'" in str(err.value.__cause__)
    assert _started[-1].shut_down == 1


def test_the_self_test_fails_a_package_without_the_rust_engine(
    wired: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The package check goes red when its wheel lost the module, before it runs Python's engine."""
    wired.setattr(self_test, "package_fault", lambda: "no module")
    assert monitor.run_self_test(_args()) == 1
    report = json.loads(capsys.readouterr().out)
    assert report == {"ok": False, "error": "no module"}


def test_the_self_test_fails_when_the_rust_engine_does_not_load(
    wired: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A module that is there and broken is an error with its cause, never a run on Python's engine."""

    def broken(_name: str) -> None:
        message = "DLL load failed while importing _oxidant"
        raise ImportError(message)

    wired.setattr(oxidant, "available", lambda: True)
    wired.setattr(oxidant.importlib, "import_module", broken)
    args = argparse.Namespace(model=__file__, device="cpu", engine="oxidant", gpu=0)
    assert monitor.run_self_test(args) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] is False
    assert "DLL load failed" in report["error"]


@pytest.mark.parametrize(
    ("packaged", "reason", "window_fault", "genai_fault", "code"),
    [
        (True, "no libonnxruntime", None, None, 1),
        (True, None, None, None, 0),
        (False, "no libonnxruntime", None, None, 0),
        (True, None, "no Flet client", None, 1),
        (True, None, None, "no text engine", 1),
    ],
    ids=[
        "package_on_tract",
        "package_on_ort",
        "checkout_on_tract",
        "half_of_flet",
        "no_text_engine",
    ],
)
def test_the_self_test_fails_a_package_that_lacks_a_part(
    wired: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    packaged: bool,  # noqa: FBT001
    reason: str | None,
    window_fault: str | None,
    genai_fault: str | None,
    code: int,
) -> None:
    """Tract calls itself cpu as ONNX Runtime does, so only the reason of the fallback shows a broken package."""
    rust = SimpleNamespace(
        input_size=(640, 640),
        describe=lambda: {
            "engine": "oxidant",
            "backend": "tract" if reason else "ort",
            "execution_provider": "cpu",
            "fallback_reason": reason,
        },
        detect=lambda _frame, **_options: SimpleNamespace(
            detections=[], outputs=[], inference_ms=1.0
        ),
    )
    wired.setattr(self_test, "detector_for", lambda _args, _model: rust)
    wired.setattr(self_test, "package_fault", lambda: None)
    wired.setattr(self_test, "package_window", lambda: ("flet", window_fault))
    wired.setattr(self_test, "package_genai", lambda: (not genai_fault, genai_fault))
    wired.setattr(self_test.plugin_ep, "probe", lambda _ort: None)
    wired.setattr(engines, "packaged_data_dir", lambda: tmp_path if packaged else None)
    args = argparse.Namespace(
        model=__file__,
        device="auto",
        engine="oxidant",
        gpu=0,
        self_test_image=None,
        height=8,
        width=8,
        conf=0.5,
        describe=None,
    )
    assert monitor.run_self_test(args) == code
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] is (code == 0)
    if code:
        assert str(window_fault or genai_fault or reason) in report["error"]
    else:
        assert report["fallback_reason"] == reason
        assert (report["window"], report["language_models"]) == ("flet", True)


@pytest.mark.parametrize("fallback", [None, "no module"])
def test_the_start_log_says_why_python_runs(
    wired: pytest.MonkeyPatch, fallback: str | None
) -> None:
    """A monitor that fell back to Python's engine names the reason once, and only then."""
    warned: list[tuple[object, ...]] = []
    wired.setattr(startup.logger, "warning", lambda *said: warned.append(said))
    args = _args()
    args.engine_fallback = fallback
    monitor.build_context(args, deque())
    said = [line for line in warned if line[0] == "Engine: {}"]
    assert said == ([("Engine: {}", fallback)] if fallback else [])


def test_the_self_test_fails_on_an_unknown_output_layout_and_names_the_value(
    wired: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The install check says why in its JSON, before it runs the model."""
    _names(wired, "yolo_v99")
    args = argparse.Namespace(model=__file__, device="cpu", engine="python")
    assert monitor.run_self_test(args) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] is False
    assert "'yolo_v99'" in report["error"]


def test_the_self_test_decodes_by_the_layout_the_model_names(
    wired: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A 7 by 3 anchor head holds two boxes here; guessed, it holds none."""
    head = np.zeros((1, 7, 3), dtype=np.float32)
    head[0, :4] = 100.0
    head[0, 4, 0] = head[0, 5, 1] = 0.9
    session = _names(wired, "cxcywh_scores_by_anchor")
    session.run = lambda _outputs, _feeds: [head]
    args = monitor.parse_args(
        ["--self-test", "--engine", "python", "--model", __file__, "--device", "cpu"]
    )
    assert monitor.run_self_test(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] is True
    assert report["detections_on_blank_frame"] == 2
