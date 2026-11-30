"""Which engine `--engine auto` means in this build, decided without importing either engine or numpy."""

from __future__ import annotations

import importlib.util


NO_BRIDGE = "this build has no orchestrant._oxidant (a cross build, an sdist or riscv64), so Python's ONNX Runtime runs"


def bridge_built() -> bool:
    """Whether this install carries OxidANT's PyO3 module."""
    return importlib.util.find_spec("orchestrant._oxidant") is not None


def resolve_engine(name: str) -> tuple[str, str | None]:
    """The engine `auto` means here: oxidant where the bridge is built, else python with the reason; others as named."""
    if name != "auto":
        return name, None
    return ("oxidant", None) if bridge_built() else ("python", NO_BRIDGE)
