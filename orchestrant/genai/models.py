"""The language models OxidANT's lock names: which are on this disk, how large the others are, and one download."""

from __future__ import annotations

import threading
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from orchestrant import oxidant
from orchestrant.paths import language_models_dir
from orchestrant.pipeline.changes import Changes


if TYPE_CHECKING:
    from collections.abc import Sequence

# The models that call tools, in the order the agent tries them; the lock offers `-dml` only on Windows.
AGENT_MODELS = ("qwen3_0_6b-dml", "qwen3_0_6b-cpu")


@dataclass(frozen=True)
class ModelProblem:
    """Why a model is not on disk: OxidANT's kind, which a window words, and its detail."""

    kind: str
    detail: str


@dataclass(frozen=True)
class Download:
    """The running download and its bytes so far."""

    name: str
    done: int = 0
    total: int | None = None


class TextModels:
    """One model directory shared by every window; `changes` tells when anything below changed."""

    def __init__(self, root: Path | None = None) -> None:
        """Keep the models under `root`, the user's own directory unless one is named."""
        self.root = root or language_models_dir()
        self.changes = Changes()
        self.names: tuple[str, ...] = ()
        self.installed: dict[str, Path] = {}
        self.sizes: dict[str, int] = {}
        self.download: Download | None = None
        self.problem: ModelProblem | None = None
        # Whether the chain GenAI loads here; None until load() asked.
        self.runs_here: bool | None = None
        self._lock = threading.Lock()
        self._asked = False
        self._cancelled = threading.Event()

    def load(self) -> threading.Thread | None:
        """Look at the lock, the disk and the library, then ask the servers for sizes; None once that was started."""
        with self._lock:
            if self._asked:
                return None
            self._asked = True
        worker = threading.Thread(target=self._load, name="model-list", daemon=True)
        worker.start()
        return worker

    def _load(self) -> None:
        if not oxidant.available():
            self.runs_here = False
            self.changes.tell()
            return
        bridge = oxidant.load()
        self.names = tuple(bridge.language_models())
        self._look(bridge)
        self.runs_here = bool(bridge.genai_available())
        self.changes.tell()
        for name in self.names:
            if name in self.installed:
                continue
            try:
                size = bridge.model_bytes(name)
            except bridge.ModelFailure:
                # Offline: the row says that its size is unknown.
                continue
            if size:
                self.sizes = {**self.sizes, name: size}
                self.changes.tell()

    def _look(self, bridge: Any) -> None:  # noqa: ANN401 -- the bridge module
        found = {n: bridge.installed_model(n, str(self.root)) for n in self.names}
        self.installed = {name: Path(path) for name, path in found.items() if path}

    def first_of(self, names: Sequence[str]) -> str | None:
        """The first of `names` that is on this disk."""
        return next((name for name in names if name in self.installed), None)

    def fetch(self, name: str) -> threading.Thread | None:
        """Start downloading `name`; None while another download runs."""
        with self._lock:
            if self.download is not None:
                return None
            self.download = Download(name)
            self.problem = None
            self._cancelled.clear()
        worker = threading.Thread(
            target=self._fetch, args=(name,), name="model-download", daemon=True
        )
        worker.start()
        self.changes.tell()
        return worker

    def _fetch(self, name: str) -> None:
        bridge = oxidant.load()

        def progress(done: int, total: int | None) -> bool:
            self.download = Download(name, done, total)
            self.changes.tell()
            return not self._cancelled.is_set()

        try:
            bridge.fetch_model(name, str(self.root), progress)
        except bridge.ModelFailure as failure:
            self.problem = ModelProblem(*failure.args)
        finally:
            self._look(bridge)
            self.download = None
            self.changes.tell()

    def cancel(self) -> None:
        """End the download before its next piece; nothing of it stays."""
        self._cancelled.set()
