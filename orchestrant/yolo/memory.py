"""What the running monitor saw, for the pages beside the camera's and for the tools the agent calls."""

from __future__ import annotations

import json
import threading
import time
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import cv2
import numpy as np

from orchestrant import oxidant
from orchestrant.yolo.core.constants import CLASS_NAMES
from orchestrant.yolo.ui.draw import draw_detection_boxes


if TYPE_CHECKING:
    from collections.abc import Sequence

    from orchestrant.oxidant import RustDetector
    from orchestrant.pipeline.board import BoardLink
    from orchestrant.yolo.core.detector import Detector
    from orchestrant.yolo.core.postprocess import Detection

# A photo is shown at most this large; its boxes are drawn at that size, so their labels stay readable.
_PHOTO_EDGE = 1280
_PHOTO_QUALITY = 88
# After this long without a frame the camera counts as stopped, in seconds.
_STALE_AFTER = 5.0


@dataclass(frozen=True)
class Photo:
    """A picture with its boxes, as JPEG, and what was found in it."""

    jpeg: bytes
    found: tuple[tuple[str, float], ...]
    milliseconds: float


def class_name(class_id: int) -> str | None:
    """The detector's name for a class; None for one it does not know."""
    return CLASS_NAMES[class_id] if 0 <= class_id < len(CLASS_NAMES) else None


def runs_on(detector: Detector | RustDetector) -> tuple[str, str]:
    """The detector's backend and execution provider, as OxidANT names them."""
    if isinstance(detector, oxidant.RustDetector):
        return detector.engine.backend, detector.engine.execution_provider
    provider = detector.session.get_providers()[0]
    return "ort", provider.removesuffix("ExecutionProvider").lower()


def _scaled(detections: Sequence[Detection], scale: float) -> list[Detection]:
    return [
        {**d, "bbox": [round(edge * scale) for edge in d["bbox"][:4]]}
        for d in detections
    ]


def _unavailable(what: str) -> str:
    reason = f"not available on this target: {what}"
    return json.dumps({"available": False, "reason": reason})


class Memory:
    """The detector's latest work: the loop tells each frame, the photo page asks for pictures, the agent reads both."""

    def __init__(
        self, detector: Detector | RustDetector, conf: float, board: BoardLink
    ) -> None:
        """Remember nothing yet; `conf` is the score a detection needs."""
        self.conf = conf
        self._detector = detector
        self._board = board
        self._ran_on = runs_on(detector)
        self._lock = threading.Lock()
        self._frames = 0
        self._fps = 0.0
        self._seen_at: float | None = None
        self._photo: dict[str, Any] | None = None
        self._bridge = oxidant.load() if oxidant.available() else None
        self._history = (
            self._bridge.DetectionHistory(*self._ran_on) if self._bridge else None
        )

    def saw(self, detections: Sequence[Detection], fps: float) -> None:
        """Remember one camera frame, and tell the board of what is in it."""
        with self._lock:
            self._frames += 1
            self._fps = fps
            self._seen_at = time.time()
            sequence = self._frames
        if self._history is not None:
            rows = [(*d["bbox"][:4], d["score"], d["class_id"]) for d in detections]
            self._history.record(sequence, rows)
        if detections:
            self._board.saw(len(detections), max(d["score"] for d in detections))

    def close(self) -> None:
        """Give the board's port back as the monitor ends."""
        self._board.close()

    def look(self, picture: bytes) -> Photo:
        """Detect in an encoded picture; a ValueError says why it is none."""
        try:
            frame = cv2.imdecode(np.frombuffer(picture, np.uint8), cv2.IMREAD_COLOR)
        except cv2.error as exc:
            raise ValueError(str(exc)) from exc
        if frame is None:
            message = "this file holds no picture that can be read here"
            raise ValueError(message)
        started = time.perf_counter()
        detections = self._detector.detect(frame, conf_threshold=self.conf).detections
        milliseconds = (time.perf_counter() - started) * 1000
        height, width = frame.shape[:2]
        with self._lock:
            self._photo = {
                "unix_ms": int(time.time() * 1000),
                "width": width,
                "height": height,
                "counts": _counts(detections),
                "backend": self._ran_on[0],
                "execution_provider": self._ran_on[1],
            }
        scale = min(1.0, _PHOTO_EDGE / max(height, width))
        if scale < 1.0:
            size = max(1, round(width * scale)), max(1, round(height * scale))
            frame = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
        draw_detection_boxes(frame, _scaled(detections, scale), debug_boxes=False)
        quality = [cv2.IMWRITE_JPEG_QUALITY, _PHOTO_QUALITY]
        _, jpeg = cv2.imencode(".jpg", frame, quality)
        found = tuple(
            (class_name(d["class_id"]) or f"class {d['class_id']}", d["score"])
            for d in detections
        )
        return Photo(jpeg.tobytes(), found, milliseconds)

    def offered(self) -> list[tuple[str, str, str, bool]]:
        """The agent's tools, as OxidANT defines them for every app of the family."""
        return [] if self._bridge is None else list(self._bridge.agent_tools())

    def answer(self, name: str, arguments: str) -> str:
        """A tool's JSON answer in the shape OmniAccelerANT's has; what this raises, the model reads."""
        match name:
            case "detection_history" if self._history is not None:
                return self._history.answer(arguments)
            case "clear_detection_history" if self._history is not None:
                self._history.clear()
                return json.dumps({"cleared": True})
            case "webcam_status":
                return json.dumps(self._camera())
            case "image_detection_status":
                with self._lock:
                    return json.dumps({"available": True, "last": self._photo})
            case "esp32_status" if self._board.available:
                link = self._board
                return json.dumps(
                    {
                        "available": True,
                        "link_open": link.open,
                        "connected": link.state.connected,
                    }
                )
            case "esp32_status":
                return _unavailable("the ESP32 bridge needs orchestrant._oxidant")
        message = f"no tool is named {name}"
        raise ValueError(message)

    def _camera(self) -> dict[str, Any]:
        with self._lock:
            seen_at, fps, frames = self._seen_at, self._fps, self._frames
        running = seen_at is not None and time.time() - seen_at < _STALE_AFTER
        starting = seen_at is None
        backend, provider = self._ran_on
        return {
            "available": True,
            "state": "starting" if starting else "running" if running else "stopped",
            "backend": backend if running else None,
            "execution_provider": provider if running else None,
            "fps": round(fps, 1) if running else None,
            "frame_sequence": frames or None,
            "last_frame_unix_ms": None if seen_at is None else int(seen_at * 1000),
        }


def _counts(detections: Sequence[Detection]) -> list[dict[str, Any]]:
    """Each class once with its count, by class id."""
    counts = Counter(d["class_id"] for d in detections)
    return [
        {"class_id": class_id, "label": class_name(class_id), "detections": n}
        for class_id, n in sorted(counts.items())
    ]
