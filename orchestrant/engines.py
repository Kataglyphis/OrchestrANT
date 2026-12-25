"""Which engine `--engine auto` means in this build, decided without importing either engine or numpy."""

from __future__ import annotations

import importlib.util
import sys
import sysconfig
from typing import TYPE_CHECKING

from orchestrant.paths import packaged_data_dir


if TYPE_CHECKING:
    import argparse
    from pathlib import Path

    from orchestrant.genai.engine import GenaiEngine
    from orchestrant.oxidant import RustGenaiEngine

NO_BRIDGE = "this build has no orchestrant._oxidant (a cross build, an sdist or riscv64), so Python's ONNX Runtime runs"

NO_BRIDGE_IN_PACKAGE = (
    "this package has no orchestrant._oxidant, so the slower Python engine would run; "
    "build its wheel from a checkout with third_party/OxidANT and cargo"
)


def bridge_built() -> bool:
    """Whether this install carries OxidANT's PyO3 module."""
    return importlib.util.find_spec("orchestrant._oxidant") is not None


def resolve_engine(name: str) -> tuple[str, str | None]:
    """The engine `auto` means here: oxidant where the bridge is built, else python with the reason; others as named."""
    if name != "auto":
        return name, None
    return ("oxidant", None) if bridge_built() else ("python", NO_BRIDGE)


def package_fault(fallback: str | None) -> str | None:
    """What is wrong with a package whose `auto` fell back to Python; None outside a package."""
    # The arm64 cross lane builds no module (setup.py), so its package runs Python by design.
    if (
        fallback is None
        or packaged_data_dir() is None
        or sysconfig.get_platform() == "win-arm64"
    ):
        return None
    return NO_BRIDGE_IN_PACKAGE


def add_text_engine_option(parser: argparse.ArgumentParser) -> None:
    """Add the `--engine` of a command that loads its model with `open_text_engine`."""
    parser.add_argument(
        "--engine",
        default="auto",
        choices=["auto", "python", "oxidant"],
        help="auto (default): oxidant where this build has it and the chain GenAI is there, else python; "
        "oxidant: the chain GenAI through OxidANT's Rust engine; python: onnxruntime-genai from Python",
    )


def open_text_engine(
    command: str, name: str, model_dir: Path, provider: str
) -> GenaiEngine | RustGenaiEngine:
    """The engine `--engine` names, `auto` resolved; both answer `generate` and `cancel` alike."""
    from orchestrant.genai.engine import GenaiEngine, GenaiError  # noqa: PLC0415 -- the choice alone imports neither engine

    engine, fallback = resolve_engine(name)
    if engine == "oxidant":
        from orchestrant.oxidant import RustGenaiEngine  # noqa: PLC0415 -- only this engine loads the native bridge

        try:
            return RustGenaiEngine(model_dir, provider)
        except GenaiError as exc:
            # A wheel carries the bridge but no GenAI, and Rust refuses the one PyPI installs beside it.
            if name != "auto" or exc.kind != "library_unavailable":
                raise
            fallback = f"{exc.detail}, so onnxruntime-genai runs from Python"
    if fallback:
        sys.stderr.write(f"{command}: {fallback}\n")
    return GenaiEngine(model_dir, provider)
