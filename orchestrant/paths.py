"""Where an installed OrchestrANT finds its data and writes its logs."""

from __future__ import annotations

import os
import sys
from pathlib import Path


LOCK_NAME = "models.lock"
# A checkout has no model until this runs; the packages carry theirs.
FETCH_COMMAND = "python third_party/ANTfrastructure/linux/scripts/lib/fetch-data-lock.py --lock resources/models/models.lock"


def packaged_data_dir() -> Path | None:
    """The data directory beside a package's own interpreter; None in a checkout or a plain venv."""
    # A bundle keeps the interpreter in <root>/runtime and its data in <root>/share/orchestrant.
    candidate = Path(sys.prefix).parent / "share" / "orchestrant"
    return candidate if candidate.is_dir() else None


def bundle_data_dir() -> Path | None:
    """The directory ORCHESTRANT_DATA_DIR names, else a packaged install's own; None in a checkout or a plain venv."""
    env = os.getenv("ORCHESTRANT_DATA_DIR")
    return Path(env) if env else packaged_data_dir()


def default_model_name() -> str:
    """The first .onnx file models.lock names; a bundle ships the lock beside its model, a checkout tracks it."""
    data = bundle_data_dir()
    locks = [data / "models" / LOCK_NAME] if data is not None else []
    # The package's own checkout before the working directory, which may be another project's.
    locks += [
        Path(__file__).resolve().parents[1] / "resources" / "models" / LOCK_NAME,
        Path("resources") / "models" / LOCK_NAME,
    ]
    lock = next((path for path in locks if path.is_file()), None)
    if lock is None:
        searched = ", ".join(map(str, locks))
        msg = f"no {LOCK_NAME} names the default model; looked in: {searched}"
        raise FileNotFoundError(msg)
    for line in lock.read_text(encoding="utf-8").splitlines():
        cols = line.split()
        if len(cols) >= 3 and not cols[0].startswith("#") and cols[1].endswith(".onnx"):
            return cols[1]
    msg = f"{lock} names no .onnx model"
    raise FileNotFoundError(msg)


def model_search_paths(name: str | None = None) -> list[Path]:
    """The places the default model is looked for, in order."""
    name = name or default_model_name()
    paths: list[Path] = []
    env = os.getenv("ORCHESTRANT_MODEL")
    if env:
        paths.append(Path(env))
    data = bundle_data_dir()
    if data is not None:
        paths.append(data / "models" / name)
    paths.append(Path("resources") / "models" / name)
    # An editable install started from outside its checkout.
    paths.append(Path(__file__).resolve().parents[1] / "resources" / "models" / name)
    return paths


def default_model_path(name: str | None = None) -> Path:
    """The first default model that exists, else the first candidate, so an error names it."""
    env = os.getenv("ORCHESTRANT_MODEL")
    if env and Path(env).is_file():
        return Path(env)
    paths = model_search_paths(name)
    return next((path for path in paths if path.is_file()), paths[0])


def missing_model_message(model: Path | str) -> str:
    """The error for a model that is not there, naming how to fetch the default one."""
    return f"model not found: {model}; fetch the default one with: {FETCH_COMMAND}"


def default_log_dir() -> Path:
    """A packaged install logs to the user's state dir, because its install dir may be read-only."""
    env = os.getenv("ORCHESTRANT_LOG_DIR")
    if env:
        return Path(env)
    if bundle_data_dir() is None:
        return Path("logs")
    if sys.platform == "win32":
        local = os.getenv("LOCALAPPDATA")
        base = Path(local) if local else Path.home() / "AppData" / "Local"
        return base / "OrchestrANT" / "logs"
    state = os.getenv("XDG_STATE_HOME")
    base = Path(state) if state else Path.home() / ".local" / "state"
    return base / "orchestrant" / "logs"
