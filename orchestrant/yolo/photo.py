"""The photo page's look at a picture where OpenCV reads it."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

import cv2
import numpy as np

from orchestrant.yolo.memory import Seen


if TYPE_CHECKING:
    from orchestrant.oxidant import RustDetector
    from orchestrant.yolo.core.detector import Detector
    from orchestrant.yolo.memory import Look

# A photo is shown at most this large; its boxes keep the pixels of the full picture.
_PHOTO_EDGE = 1280
_PHOTO_QUALITY = 88


def looks_with(detector: Detector | RustDetector) -> Look:
    """The look through the monitor's own `detector`."""

    def look(picture: bytes, conf: float) -> Seen:
        try:
            frame = cv2.imdecode(np.frombuffer(picture, np.uint8), cv2.IMREAD_COLOR)
        except cv2.error as exc:
            raise ValueError(str(exc)) from exc
        if frame is None:
            message = "this file holds no picture that can be read here"
            raise ValueError(message)
        started = time.perf_counter()
        detections = detector.detect(frame, conf_threshold=conf).detections
        milliseconds = (time.perf_counter() - started) * 1000
        height, width = frame.shape[:2]
        scale = min(1.0, _PHOTO_EDGE / max(height, width))
        if scale < 1.0:
            size = max(1, round(width * scale)), max(1, round(height * scale))
            frame = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
        quality = [cv2.IMWRITE_JPEG_QUALITY, _PHOTO_QUALITY]
        _, jpeg = cv2.imencode(".jpg", frame, quality)
        return Seen(jpeg.tobytes(), (width, height), detections, milliseconds)

    return look
