"""What the monitor remembers: a photo through its detector, and the answers the agent's tools give."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import numpy as np
import pytest


pytest.importorskip("cv2", reason="OpenCV has no free-threaded wheel")
pytest.importorskip("onnxruntime", reason="the chain ONNX Runtime is GIL-only")

import cv2

from orchestrant import oxidant
from orchestrant.pipeline.board import BoardState
from orchestrant.yolo import memory as memory_module
from orchestrant.yolo.memory import Memory


if TYPE_CHECKING:
    from collections.abc import Callable

CAT, DOG = 15, 16


def found(class_id: int, score: float, *box: int) -> dict[str, Any]:
    """One detection."""
    return {"bbox": list(box or (1, 1, 9, 9)), "score": score, "class_id": class_id}


class _History:
    """The bridge's DetectionHistory, which keeps what it was handed."""

    def __init__(self, backend: str, provider: str) -> None:
        self.ran_on = backend, provider
        self.rows: list[tuple[int, list[tuple[Any, ...]]]] = []

    def record(self, sequence: int, rows: list[tuple[Any, ...]]) -> None:
        self.rows.append((sequence, rows))

    def answer(self, arguments: str) -> str:
        return json.dumps({"asked": json.loads(arguments), "frames": len(self.rows)})

    def clear(self) -> None:
        self.rows.clear()


class _Board:
    """A board link that keeps what it was told."""

    available = True
    open = True
    state = BoardState(connected=True)

    def __init__(self) -> None:
        self.told: list[tuple[int, float]] = []
        self.closed = False

    def saw(self, count: int, score: float) -> None:
        self.told.append((count, score))

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def build(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., tuple[Memory, _Board, list[Any]]]:
    """A memory over a Python detector that finds what the test says; and the frames that detector was handed."""

    def built(
        *detections: dict[str, Any], bridge: bool = True
    ) -> tuple[Memory, _Board, list[Any]]:
        frames: list[Any] = []

        def detect(frame: np.ndarray, *, conf_threshold: float) -> SimpleNamespace:
            frames.append((frame, conf_threshold))
            return SimpleNamespace(detections=list(detections))

        detector = SimpleNamespace(
            session=SimpleNamespace(get_providers=lambda: ["CUDAExecutionProvider"]),
            detect=detect,
        )
        native = SimpleNamespace(
            DetectionHistory=_History, agent_tools=lambda: [("t", "d", "{}", False)]
        )
        monkeypatch.setattr(oxidant, "available", lambda: bridge)
        monkeypatch.setattr(oxidant, "load", lambda: native)
        board = _Board()
        return Memory(cast("Any", detector), 0.4, cast("Any", board)), board, frames

    return built


def picture(width: int, height: int) -> bytes:
    """A grey PNG."""
    _, encoded = cv2.imencode(".png", np.full((height, width, 3), 90, np.uint8))
    return encoded.tobytes()


def test_a_photo_is_looked_at_in_full_and_shown_scaled(build: Callable) -> None:
    """The detector gets every pixel; the picture and its boxes shrink together, or a label would be unreadable."""
    memory, _board, frames = build(found(CAT, 0.9, 200, 200, 2400, 1000))
    photo = memory.look(picture(2560, 1280))
    frame, threshold = frames[0]
    assert (frame.shape, threshold) == ((1280, 2560, 3), 0.4)
    assert photo.found == (("cat", 0.9),)
    shown = cv2.imdecode(np.frombuffer(photo.jpeg, np.uint8), cv2.IMREAD_COLOR)
    assert shown is not None
    assert shown.shape == (640, 1280, 3)
    # The box's right edge stands at 1200 of the 1280 shown pixels, and nothing beyond it is coloured.
    differs = np.abs(shown[300].astype(int) - 90).max(axis=1) > 40
    assert differs[1195:1205].any()
    assert not differs[1210:].any()


@pytest.mark.parametrize("data", [b"", b"no picture"], ids=["empty", "text"])
def test_a_file_that_is_no_picture_is_refused_before_the_detector(
    build: Callable, data: bytes
) -> None:
    """The page tells the reader; the last picture's status stays."""
    memory, _board, frames = build()
    with pytest.raises(ValueError, match=r".+"):
        memory.look(data)
    assert frames == []
    status = json.loads(memory.answer("image_detection_status", "{}"))
    assert status == {"available": True, "last": None}


def test_the_agent_reads_the_last_picture_by_class(build: Callable) -> None:
    """Counts by class id, in the shape OmniAccelerANT's tool answers."""
    cats = found(CAT, 0.9), found(CAT, 0.5)
    memory, _board, _frames = build(found(DOG, 0.8), *cats, found(999, 0.4))
    memory.look(picture(40, 20))
    last = json.loads(memory.answer("image_detection_status", "{}"))["last"]
    assert (last["width"], last["height"]) == (40, 20)
    assert (last["backend"], last["execution_provider"]) == ("ort", "cuda")
    assert last["counts"] == [
        {"class_id": CAT, "label": "cat", "detections": 2},
        {"class_id": DOG, "label": "dog", "detections": 1},
        {"class_id": 999, "label": None, "detections": 1},
    ]


def test_the_camera_starts_runs_and_stops(
    build: Callable, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without a new frame for a while the last one is no sign of a running camera."""
    now = [1000.0]
    monkeypatch.setattr(memory_module.time, "time", lambda: now[0])
    memory, board, _frames = build()

    def status() -> dict[str, Any]:
        return json.loads(memory.answer("webcam_status", "{}"))

    assert (status()["state"], status()["last_frame_unix_ms"]) == ("starting", None)
    memory.saw([], 29.97)
    memory.saw([found(CAT, 0.5), found(DOG, 0.7)], 30.04)
    assert status() == {
        "available": True,
        "state": "running",
        "backend": "ort",
        "execution_provider": "cuda",
        "fps": 30.0,
        "frame_sequence": 2,
        "last_frame_unix_ms": 1_000_000,
    }
    # Only a frame with something in it flashes the LED, with its best score.
    assert board.told == [(2, 0.7)]
    now[0] += 10
    assert (status()["state"], status()["fps"]) == ("stopped", None)
    memory.close()
    assert board.closed


def test_the_history_answers_and_forgets(build: Callable) -> None:
    """Every frame is recorded, an empty one too: it says that nothing was there."""
    memory, _board, _frames = build()
    memory.saw([found(CAT, 0.5, 1, 2, 3, 4)], 30.0)
    memory.saw([], 30.0)
    history = memory._history  # noqa: SLF001 -- the fake keeps what crossed
    assert history.ran_on == ("ort", "cuda")
    assert history.rows == [(1, [(1, 2, 3, 4, 0.5, CAT)]), (2, [])]
    asked = memory.answer("detection_history", '{"window_ms": 5}')
    assert json.loads(asked) == {"asked": {"window_ms": 5}, "frames": 2}
    assert json.loads(memory.answer("clear_detection_history", "{}")) == {
        "cleared": True
    }
    assert history.rows == []
    assert memory.offered() == [("t", "d", "{}", False)]


def test_the_board_answers_and_an_unknown_tool_is_the_models_error(
    build: Callable,
) -> None:
    """The model reads what is raised, so it names the tool."""
    memory, board, _frames = build()
    assert json.loads(memory.answer("esp32_status", "{}")) == {
        "available": True,
        "link_open": True,
        "connected": True,
    }
    board.available = False
    assert json.loads(memory.answer("esp32_status", "{}"))["available"] is False
    with pytest.raises(ValueError, match="open_the_door"):
        memory.answer("open_the_door", "{}")


def test_without_the_bridge_the_photo_page_still_works(build: Callable) -> None:
    """Python's detector needs no bridge; the agent has no tools then."""
    memory, _board, _frames = build(found(CAT, 0.9), bridge=False)
    memory.saw([found(CAT, 0.9)], 30.0)
    assert memory.look(picture(20, 20)).found == (("cat", 0.9),)
    assert memory.offered() == []
    with pytest.raises(ValueError, match="detection_history"):
        memory.answer("detection_history", "{}")
