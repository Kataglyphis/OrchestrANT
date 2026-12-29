"""The detector's class names, and what a window needs to draw a detection itself."""

from __future__ import annotations

from importlib.resources import files
from typing import TYPE_CHECKING, Any


if TYPE_CHECKING:
    from collections.abc import Sequence

    from orchestrant.yolo.core.postprocess import Detection

CLASS_NAMES = (
    files("orchestrant.yolo.core")
    .joinpath("coco-classes.txt")
    .read_text(encoding="utf-8")
    .splitlines()
)


def class_name(class_id: int) -> str | None:
    """The detector's name for a class; None for one it does not know."""
    return CLASS_NAMES[class_id] if 0 <= class_id < len(CLASS_NAMES) else None


def told_boxes(detections: Sequence[Detection]) -> list[list[Any]]:
    """Each detection as [left, top, right, bottom, class, score], for a window that draws the boxes itself."""
    return [
        [
            *(round(float(edge), 1) for edge in d["bbox"][:4]),
            class_name(int(d["class_id"])) or f"class {d['class_id']}",
            round(float(d["score"]), 3),
        ]
        for d in detections
    ]
