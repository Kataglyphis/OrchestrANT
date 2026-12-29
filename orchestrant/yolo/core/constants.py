"""Model constants for class names and colors."""

from __future__ import annotations

import numpy as np

from orchestrant.yolo.names import CLASS_NAMES


__all__ = ["CLASS_NAMES", "COLORS"]

_rng = np.random.default_rng(42)
COLORS = _rng.integers(0, 255, size=(len(CLASS_NAMES), 3), dtype=np.uint8)
