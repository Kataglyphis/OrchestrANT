"""Kataglyphis Python Inference Package."""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from orchestrant.monitoring import (
        MetricsPlotter,
        SystemMetrics,
        SystemMonitor,
        quick_plot,
    )


__all__ = [
    "MetricsPlotter",
    "SystemMetrics",
    "SystemMonitor",
    "quick_plot",
]


def __getattr__(name: str) -> object:
    """Load the monitoring on first use (PEP 562): it needs psutil, which a phone lacks."""
    if name in __all__:
        return getattr(importlib.import_module("orchestrant.monitoring"), name)
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)
