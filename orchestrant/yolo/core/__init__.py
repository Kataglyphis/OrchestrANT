"""Core YOLO utilities (constants, layout, preprocess, postprocess)."""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from orchestrant.yolo.core.constants import CLASS_NAMES, COLORS
    from orchestrant.yolo.core.postprocess import postprocess
    from orchestrant.yolo.core.preprocess import infer_input_size, preprocess


# Lazy (PEP 562): the class names lie in this folder, and a phone that reads them has no numpy.
_EXPORTS = {
    "CLASS_NAMES": "orchestrant.yolo.core.constants",
    "COLORS": "orchestrant.yolo.core.constants",
    "infer_input_size": "orchestrant.yolo.core.preprocess",
    "postprocess": "orchestrant.yolo.core.postprocess",
    "preprocess": "orchestrant.yolo.core.preprocess",
}

__all__ = [
    "CLASS_NAMES",
    "COLORS",
    "infer_input_size",
    "postprocess",
    "preprocess",
]


def __getattr__(name: str) -> object:
    """Resolve a public name from its home module on first access."""
    if name in _EXPORTS:
        return getattr(importlib.import_module(_EXPORTS[name]), name)
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)
