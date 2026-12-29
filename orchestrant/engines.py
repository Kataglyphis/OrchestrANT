"""Which engine `--engine auto` means in this build, decided without importing either engine or numpy."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import sysconfig
from pathlib import Path
from typing import TYPE_CHECKING

from orchestrant.paths import packaged_data_dir


if TYPE_CHECKING:
    import argparse

    from orchestrant.genai.engine import GenaiEngine
    from orchestrant.oxidant import RustGenaiEngine

NO_BRIDGE = "this build has no orchestrant._oxidant (a cross build, an sdist or riscv64), so Python's ONNX Runtime runs"

NO_BRIDGE_IN_PACKAGE = (
    "this package has no orchestrant._oxidant, so the slower Python engine would run; "
    "build its wheel from a checkout with third_party/OxidANT and cargo"
)

NO_NOTICES_IN_PACKAGE = (
    "this package has orchestrant._oxidant without all files of orchestrant/_oxidant_licenses, "
    "the notices of the Rust crates in it"
)

FLET_WITHOUT_CLIENT = (
    "this package has flet and no desktop client in FLET_VIEW_PATH, "
    "so its first window would download one"
)

CLIENT_WITHOUT_FLET = (
    "this package has Flet's desktop client and no flet, "
    "so yolo-monitor would open OpenCV's window instead"
)

NO_GENAI_IN_PACKAGE = (
    "this package's Rust engine finds no ONNX Runtime GenAI of the chain, "
    "so the assistant could run no language model on this device"
)


def bridge_built() -> bool:
    """Whether this install carries OxidANT's PyO3 module."""
    return importlib.util.find_spec("orchestrant._oxidant") is not None


def resolve_engine(name: str) -> tuple[str, str | None]:
    """The engine `auto` means here: oxidant where the bridge is built, else python with the reason; others as named."""
    if name != "auto":
        return name, None
    return ("oxidant", None) if bridge_built() else ("python", NO_BRIDGE)


def notices_beside_bridge() -> bool:
    """Whether the module has every notice that the manifest beside it names; true without a module."""
    spec = importlib.util.find_spec("orchestrant._oxidant")
    if spec is None or spec.origin is None:
        return True
    notices = Path(spec.origin).with_name("_oxidant_licenses")
    try:
        crates = json.loads((notices / "manifest.json").read_text(encoding="utf-8"))[
            "packages"
        ]
        texts = [notices / file["path"] for crate in crates for file in crate["files"]]
    except (OSError, ValueError, KeyError):
        return False
    return bool(texts) and all(text.is_file() for text in texts)


def package_fault() -> str | None:
    """What is wrong with a package's Rust engine: missing, or without its crates' notices; None outside a package."""
    if packaged_data_dir() is None:
        return None
    if bridge_built():
        return None if notices_beside_bridge() else NO_NOTICES_IN_PACKAGE
    # The arm64 cross lane builds no module (setup.py), so its package runs Python by design.
    return None if sysconfig.get_platform() == "win-arm64" else NO_BRIDGE_IN_PACKAGE


def package_backend_fault(fallback_reason: str | None) -> str | None:
    """What is wrong with a package whose Rust engine fell back from ONNX Runtime to tract; None outside a package."""
    if fallback_reason is None or packaged_data_dir() is None:
        return None
    return f"this package's Rust engine cannot use ONNX Runtime and fell back to tract: {fallback_reason}"


def package_window() -> tuple[str, str | None]:
    """The window `--ui auto` opens here, and what is wrong with a package that carries one half of Flet."""
    flet = importlib.util.find_spec("flet")
    # A test run brings a flet of its own beside the package's interpreter.
    carried = flet is not None and Path(flet.origin or "").is_relative_to(sys.prefix)
    view = os.environ.get("FLET_VIEW_PATH")
    client = view is not None and any(
        (Path(view) / name).is_file() for name in ("flet", "flet.exe")
    )
    window = "flet" if flet else "opencv"
    if carried == client or packaged_data_dir() is None:
        return window, None
    return window, FLET_WITHOUT_CLIENT if carried else CLIENT_WITHOUT_FLET


def package_genai() -> tuple[bool, str | None]:
    """Whether the bridge loads the chain's GenAI here, and what is wrong with a package that lacks it."""
    if not bridge_built():
        return False, None
    from orchestrant.oxidant import load  # noqa: PLC0415 -- only this question loads the native bridge

    # riscv64's bridge has no text engine.
    there = bool(getattr(load(), "genai_available", bool)())
    missing = not there and packaged_data_dir() is not None
    return there, NO_GENAI_IN_PACKAGE if missing else None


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
