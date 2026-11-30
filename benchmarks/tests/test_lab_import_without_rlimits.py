"""The lab lanes import where Python has no resource module (Windows); only the sandbox run itself is POSIX."""

import importlib
import sys
from pathlib import Path

import pytest


LAB = Path(__file__).resolve().parents[1]


def _lab_modules() -> list[str]:
    return [
        name
        for name, module in sys.modules.items()
        if Path(getattr(module, "__file__", None) or "").parent == LAB
    ]


def test_the_lanes_import_without_the_resource_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The lanes and the sandbox load with `resource` gone, and the sandbox then holds None for it."""
    # psutil's Linux build takes resource first, which its Windows build never does; hidden after it, as on Windows.
    importlib.import_module("psutil")
    monkeypatch.syspath_prepend(str(LAB))
    saved = {name: sys.modules[name] for name in _lab_modules()}
    for name in saved:
        del sys.modules[name]
    monkeypatch.setitem(sys.modules, "resource", None)
    try:
        for name in ("bench_agent", "bench_chat", "bench_coding"):
            importlib.import_module(name)
        assert importlib.import_module("sandbox").resource is None
    finally:
        # Later tests must get the lab modules that saw the real resource module.
        for name in _lab_modules():
            del sys.modules[name]
        sys.modules.update(saved)
