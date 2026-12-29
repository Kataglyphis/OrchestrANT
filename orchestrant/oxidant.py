"""OxidANT's Rust engine, OmniAccelerANT's devices: the detector on every ORT provider and tract, GenAI and the ESP32."""

from __future__ import annotations

import contextlib
import importlib
import importlib.util
import os
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

from orchestrant import engines
from orchestrant.genai.engine import (
    GenaiError,
    GenerationOptions,
    GenerationResult,
    added_tokens,
    check_request,
    context_length,
    refusal_kind,
)


if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Sequence
    from types import ModuleType

    import numpy as np

    from orchestrant.yolo.core.detector import Detected
    from orchestrant.yolo.core.postprocess import Detection

# How often a run looks at its cancel event while a pull blocks, in seconds.
_CANCEL_POLL = 0.1

# The wheel's core is libonnxruntime.so.1.31.1, which Python loads; the amd bundle's plugin core .so.1 beside it is not.
_ORT_GLOB = "onnxruntime.dll" if sys.platform == "win32" else "libonnxruntime.so.*.*.*"


def _wheel_ort() -> Path | None:
    """The installed onnxruntime wheel's library: the chain build in a package, which OxidANT verifies on load."""
    spec = importlib.util.find_spec("onnxruntime")
    if spec is None or not spec.submodule_search_locations:
        return None
    capi = Path(next(iter(spec.submodule_search_locations))) / "capi"
    return next((p for p in sorted(capi.glob(_ORT_GLOB)) if p.is_file()), None)


def load() -> ModuleType:
    """Import the bridge, pointing OxidANT at the wheel's ONNX Runtime unless ORT_DYLIB_PATH names one."""
    if not available():
        msg = (
            "this install has no OxidANT engine (orchestrant._oxidant builds from a checkout with "
            "third_party/OxidANT and cargo); pass --engine python to use ONNX Runtime from Python"
        )
        raise ModuleNotFoundError(msg, name="orchestrant._oxidant")
    if not os.environ.get("ORT_DYLIB_PATH") and (found := _wheel_ort()) is not None:
        os.environ["ORT_DYLIB_PATH"] = str(found)
    return importlib.import_module("orchestrant._oxidant")


def available() -> bool:
    """Whether this install carries the bridge."""
    return engines.bridge_built()


def devices() -> list[str]:
    """The device names the Rust detector takes here, `auto` first and `tract` last; empty without the bridge."""
    return list(load().devices()) if available() else []


def rgba(frame: np.ndarray) -> bytes:
    """An OpenCV BGR (or gray) frame as the RGBA bytes OxidANT reads."""
    import numpy as np  # noqa: PLC0415 -- a phone has none and brings its pixels as bytes

    if frame.ndim == 2:
        frame = np.repeat(frame[:, :, None], 3, axis=2)
    out = np.empty((frame.shape[0], frame.shape[1], 4), dtype=np.uint8)
    out[:, :, :3] = frame[:, :, 2::-1]
    out[:, :, 3] = 255
    return out.tobytes()


@dataclass(frozen=True, slots=True)
class RustDetector:
    """The Rust detector behind the monitor's `Detector` interface; it preprocesses and decodes inside OxidANT."""

    engine: Any
    input_size: tuple[int, int] = (640, 640)
    input_name: str = "oxidant"

    @classmethod
    def open(
        cls, model: str | Path, device: str = "auto", *, gpu: int | None = None
    ) -> RustDetector:
        """Load `model` on `device`; a named device runs or raises, only `auto` falls back to tract."""
        if gpu is not None and device == "directml":
            # OxidANT reads the adapter from the environment, as the app's packages set it.
            os.environ["KATAGLYPHIS_DIRECTML_DEVICE_ID"] = str(gpu)
        return cls(engine=load().Detector(str(model), device))

    def describe(self) -> dict[str, Any]:
        """The self-test's provider fields for this engine."""
        return {
            "engine": "oxidant",
            "device": self.engine.device,
            "backend": self.engine.backend,
            "execution_provider": self.engine.execution_provider,
            "fallback_reason": self.engine.fallback_reason,
        }

    def detect_rgba(
        self, pixels: bytes, size: tuple[int, int], conf_threshold: float
    ) -> list[Detection]:
        """Detect in a picture's RGBA bytes, `size` its width and height."""
        rows = self.engine.detect(pixels, *size, conf_threshold)
        return [
            {
                "bbox": [int(x1), int(y1), int(x2), int(y2)],
                "score": float(score),
                "class_id": int(cls_id),
            }
            for x1, y1, x2, y2, score, cls_id in rows
        ]

    def detect(
        self,
        frame: np.ndarray,
        *,
        conf_threshold: float,
        debug_boxes: bool = False,
        debug_output: bool = False,
    ) -> Detected:
        """Detect in `frame`; the debug flags belong to the Python decoder and change nothing here."""
        from orchestrant.yolo.core.detector import Detected  # noqa: PLC0415 -- needs numpy

        del debug_boxes, debug_output
        started = time.perf_counter()
        pixels = rgba(frame)
        ran = time.perf_counter()
        found = self.detect_rgba(
            pixels, (frame.shape[1], frame.shape[0]), conf_threshold
        )
        finished = time.perf_counter()
        return Detected(
            found,
            None,
            [],
            inference_ms=(finished - ran) * 1000,
            preprocess_ms=(ran - started) * 1000,
        )


def thinking_tokens(
    tokens: Sequence[int], opening: int | None, closing: int | None
) -> int:
    """How many of a reply's `tokens` its thinking took, the tags included; 0 for a tokenizer without the tags."""
    count, inside = 0, False
    for seen, token in enumerate(tokens, start=1):
        inside = inside or token == opening
        count += inside
        if token == closing:
            # A close without an open: the chat template opened the block, so all before it was thinking.
            count, inside = (count if inside else seen), False
    return count


def hidden_tokens(
    done: dict[str, Any], opening: int | None, closing: int | None
) -> int:
    """How many tokens of a finished run its thinking took: counted by the tags, else estimated by its characters."""
    tokens, chars = done["tokens"], done["thinking_chars"]
    counted = thinking_tokens(tokens, opening, closing)
    if counted or not chars:
        return counted
    # Rounded down, so an answer keeps a token: a rate divides what is left by the time after the thinking.
    return len(tokens) * chars // (chars + len(done["text"]))


class AgentTools(Protocol):
    """What the agent may call, and who answers."""

    def offered(self) -> list[tuple[str, str, str, bool]]:
        """Return each tool's name, description, JSON schema and whether it needs the user's approval."""

    def answer(self, name: str, arguments: str) -> str:
        """Return the call's JSON text; the model reads what this raises."""


def _turns(messages: Sequence[dict[str, Any]]) -> list[tuple[str, str]]:
    return [(m["role"], m["content"]) for m in messages]


def _asked(options: GenerationOptions) -> dict[str, Any]:
    """The bridge's names for a run's options."""
    return {
        "max_new_tokens": options.max_new_tokens,
        "temperature": options.temperature,
        "top_p": options.top_p,
        # A greedy run ignores top_k, and clients send -1 for "off".
        "top_k": options.top_k if options.temperature > 0 else None,
        "seed": options.seed,
        "json_schema": options.json_schema,
        "stop": list(options.stop),
    }


class _RustText:
    """What the chain GenAI and a server share: one run at a time, OxidANT's failures and its agent loop."""

    _generator: Any

    def __init__(self) -> None:
        self._check = check_request
        self._lock = threading.Lock()
        try:
            self._bridge = load()
        except ImportError as exc:
            raise GenaiError(str(exc), kind="library_unavailable") from exc

    @contextlib.contextmanager
    def _failures(self) -> Generator[None]:
        try:
            yield
        except self._bridge.TextFailure as failure:
            kind, message, genai = failure.args
            # GenAI checks a run's values as it creates the generator, and OxidANT calls each refusal a failed generation.
            step, _, words = genai.partition(": ")
            if step == "generator":
                kind = refusal_kind(words)
            raise GenaiError(
                f"{message} ({genai})" if genai else message, kind=kind
            ) from failure

    @contextlib.contextmanager
    def _forwarded(self, cancel: threading.Event | None) -> Generator[None]:
        """Hand `cancel` to Rust also while a pull blocks: one pull decodes a model's whole hidden thinking."""
        if cancel is None:
            yield
            return
        done = threading.Event()

        def forward() -> None:
            # Not once but until the run ends, since a start resets Rust's own flag.
            while not done.wait(_CANCEL_POLL):
                if cancel.is_set():
                    self._generator.cancel()

        thread = threading.Thread(target=forward, daemon=True)
        thread.start()
        try:
            yield
        finally:
            done.set()
            thread.join()

    @contextlib.contextmanager
    def _converted(self, options: GenerationOptions) -> Generator[dict[str, Any]]:
        """The options as the bridge takes them; what its u32 and UTF-8 arguments cannot hold is an invalid option."""
        asked = _asked(options)
        try:
            yield asked
        except (OverflowError, UnicodeEncodeError) as exc:
            msg = f"{exc} (max_new_tokens {options.max_new_tokens}, top_k {asked['top_k']})"
            raise GenaiError(msg, kind="invalid_options") from exc

    def run_agent(
        self,
        messages: Sequence[dict[str, Any]],
        tools: AgentTools,
        on_event: Callable[[str], None],
        control: Any,  # noqa: ANN401 -- the bridge's AgentControl
        options: GenerationOptions | None = None,
    ) -> None:
        """Run OxidANT's agent loop to its end, each event as JSON text; `control` approves, denies and cancels.

        The model thinks before it answers: a small one skips the tools otherwise.
        """
        options = options or GenerationOptions()
        self._check(messages, options)
        with self._lock, self._failures(), self._converted(options) as asked:
            self._generator.run_agent(
                _turns(messages),
                tools.offered(),
                tools.answer,
                on_event,
                control,
                enable_thinking=True,
                **asked,
            )

    def cancel(self) -> None:
        """End the running generation after its current token, from any thread."""
        self._generator.cancel()


class RustGenaiEngine(_RustText):
    """The chain GenAI through OxidANT on `cpu`, `cuda` or `dml`, behind `GenaiEngine`'s `generate` and `cancel`."""

    def __init__(self, model_dir: str | Path, provider: str = "cpu") -> None:
        """Load the model directory; a failure raises `GenaiError` with OxidANT's kind."""
        super().__init__()
        self.model_dir = Path(model_dir)
        with self._failures():
            self._generator = self._bridge.TextGenerator(str(model_dir), provider)
        self.context_tokens = context_length(self.model_dir)
        added = added_tokens(self.model_dir)
        self.control_tokens = frozenset(added)
        self._think_tags = added.get("<think>"), added.get("</think>")

    def generate(
        self,
        messages: Sequence[dict[str, Any]],
        options: GenerationOptions | None = None,
        on_text: Callable[[str], None] | None = None,
        cancel: threading.Event | None = None,
    ) -> GenerationResult:
        """Stream each piece to `on_text`; `cancel` (or `self.cancel()`) ends the run after its current token."""
        options = options or GenerationOptions()
        self._check(messages, options)
        streamed = 0
        # The lock first: a caller that left while it waited must not cancel the run before its own.
        with self._lock, self._failures(), self._forwarded(cancel):
            with self._converted(options) as asked:
                self._generator.start(_turns(messages), **asked)
            while True:
                if cancel is not None and cancel.is_set():
                    self._generator.cancel()
                text, done = self._generator.pull()
                if text and on_text is not None:
                    on_text(text)
                    streamed += len(text)
                if done is not None:
                    break
        return GenerationResult(
            text=done["text"],
            tokens=list(done["tokens"]),
            finish_reason=done["finish_reason"],
            prompt_tokens=done["prompt_tokens"],
            time_to_first_token_ms=done["time_to_first_token_ms"],
            decode_tokens_per_second=done["decode_tokens_per_second"],
            # A block the prompt opened streams as text until its end shows what it was, so it was not hidden.
            hidden_thinking_tokens=0
            if streamed > len(done["text"])
            else hidden_tokens(done, *self._think_tags),
            thinking=done["thinking"],
        )


class RustEndpoint(_RustText):
    """A server with OpenAI's chat API, such as `orchestrant-serve`, through OxidANT's client."""

    def __init__(self, base_url: str, model: str = "", api_key: str = "") -> None:
        """Name the server, without `/v1`; nothing is asked before the first run."""
        super().__init__()
        self._generator = self._bridge.TextEndpoint(
            base_url, model or None, api_key or None
        )

    def generate(
        self,
        messages: Sequence[dict[str, Any]],
        options: GenerationOptions | None = None,
        on_text: Callable[[str], None] | None = None,
        cancel: threading.Event | None = None,
    ) -> GenerationResult:
        """Stream each piece to `on_text`; `cancel` ends the answer after its current piece."""
        options = options or GenerationOptions()
        self._check(messages, options)

        def told(piece: str) -> None:
            if on_text is not None:
                on_text(piece)

        with (
            self._lock,
            self._failures(),
            self._forwarded(cancel),
            self._converted(options) as asked,
        ):
            done = self._generator.generate(_turns(messages), told, **asked)
        return GenerationResult(
            text=done["text"],
            finish_reason=done["finish_reason"],
            prompt_tokens=done["prompt_tokens"],
            time_to_first_token_ms=done["time_to_first_token_ms"],
            decode_tokens_per_second=done["decode_tokens_per_second"],
            thinking=done["thinking"],
            reported_tokens=done["completion_tokens"],
        )
