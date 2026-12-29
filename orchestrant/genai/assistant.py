"""A conversation and an agent's runs without a window: each on a worker thread, through OxidANT's engines."""

from __future__ import annotations

import json
import threading
from dataclasses import asdict, dataclass, fields, replace
from typing import TYPE_CHECKING, Any

from loguru import logger

from orchestrant import oxidant
from orchestrant.genai.engine import GenaiError, GenerationOptions
from orchestrant.genai.models import AGENT_MODELS
from orchestrant.pipeline.changes import Changes


if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from orchestrant.genai.models import TextModels
    from orchestrant.oxidant import AgentTools, RustEndpoint, RustGenaiEngine

LOCAL, ENDPOINT = "local", "endpoint"
# The one setting that never reaches the disk.
_UNSAVED = "api_key"
# One step thinks before it calls; OxidANT's own budgets cap the run.
_AGENT_STEP_TOKENS = 1024
# Without this and without thinking, Qwen3 0.6B called no tool and made its answers up (docs/source/window.md).
_AGENT_RULE = (
    "You know nothing about the camera, the detector or the board until a tool has told you. "
    "Call the tool first, then answer from its result in one short sentence."
)


@dataclass(frozen=True)
class Settings:
    """Who answers and how; the defaults are OmniAccelerANT's, but for the local source."""

    source: str = LOCAL
    # A name of the lock, for the local source.
    model: str = ""
    provider: str = "cpu"
    base_url: str = "http://127.0.0.1:18200"
    server_model: str = "smollm2_135m_instruct-cpu"
    api_key: str = ""
    system: str = ""
    max_new_tokens: int = 256
    temperature: float = 0.0
    top_p: float = 1.0
    top_k: int = 50
    seed: int | None = None
    json_schema: str = ""
    stop: tuple[str, ...] = ()

    def options(self) -> GenerationOptions:
        """The run's options."""
        return GenerationOptions(
            max_new_tokens=self.max_new_tokens,
            temperature=self.temperature,
            top_p=self.top_p,
            top_k=self.top_k,
            seed=self.seed,
            json_schema=self.json_schema or None,
            stop=self.stop,
        )

    def messages(self, *turns: dict[str, Any]) -> list[dict[str, Any]]:
        """`turns` after the system prompt, if one is set."""
        head = [{"role": "system", "content": self.system}] if self.system else []
        return [*head, *turns]

    @classmethod
    def read(cls, path: Path) -> Settings:
        """What :meth:`write` kept; the defaults when there is nothing readable."""
        try:
            kept = json.loads(path.read_text(encoding="utf-8"))
            names = {item.name for item in fields(cls)} - {_UNSAVED}
            known = {name: kept[name] for name in names & kept.keys()}
            known["stop"] = tuple(known.get("stop", ()))
            return replace(cls(), **known)
        except FileNotFoundError:
            return cls()
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            logger.warning("The assistant's settings are not readable: {}", exc)
            return cls()

    def write(self, path: Path) -> None:
        """Keep everything but the API key."""
        kept = {name: value for name, value in asdict(self).items() if name != _UNSAVED}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(kept, indent=2), encoding="utf-8")


@dataclass(frozen=True)
class Source:
    """Who answers a run: a model of this disk on a provider, or a server."""

    model: str = ""
    provider: str = ""
    base_url: str = ""
    server_model: str = ""


def chat_source(settings: Settings) -> Source:
    """Who answers the chat."""
    if settings.source == ENDPOINT:
        return Source(base_url=settings.base_url, server_model=settings.server_model)
    return Source(model=settings.model, provider=settings.provider)


def agent_source(settings: Settings, models: TextModels) -> Source:
    """Who answers the agent: a model of this disk that calls tools, else the server."""
    name = models.first_of(AGENT_MODELS) if models.runs_here else None
    if name is None:
        return Source(base_url=settings.base_url, server_model=settings.server_model)
    return Source(model=name, provider="dml" if name.endswith("-dml") else "cpu")


class Engines:
    """The one loaded language model, shared by every window; another model replaces it."""

    def __init__(self, models: TextModels) -> None:
        """Nothing is loaded before the first run."""
        self.models = models
        self._lock = threading.Lock()
        self._loaded: tuple[Source, RustGenaiEngine] | None = None

    def open(self, source: Source, api_key: str) -> RustGenaiEngine | RustEndpoint:
        """The engine behind `source`; loading a model takes its time."""
        if source.base_url:
            return oxidant.RustEndpoint(source.base_url, source.server_model, api_key)
        folder = self.models.installed.get(source.model)
        if folder is None:
            msg = f"the model {source.model!r} is not on this disk"
            raise GenaiError(msg, kind="model_load_failed")
        with self._lock:
            if self._loaded is None or self._loaded[0] != source:
                # Dropped first: two models at once may not fit.
                self._loaded = None
                self._loaded = (
                    source,
                    oxidant.RustGenaiEngine(folder, source.provider),
                )
            return self._loaded[1]


class _Runs:
    """One run at a time on a worker thread; a run that was cleared away writes nothing any more."""

    def __init__(self, engines: Engines) -> None:
        self.engines = engines
        self.changes = Changes()
        self.failure: GenaiError | None = None
        self.worker: threading.Thread | None = None
        self._lock = threading.Lock()
        self._current: object | None = None

    @property
    def busy(self) -> bool:
        """Whether a run is going on."""
        return self._current is not None

    def _start(self, run: object, work: Callable[[], None]) -> None:
        self.failure = None
        self._current = run

        def guarded() -> None:
            failure = None
            try:
                work()
            except GenaiError as exc:
                failure = exc
            except Exception as exc:
                logger.exception("The assistant's run failed")
                failure = GenaiError(str(exc), kind="generation_failed")
            with self._lock:
                if self._current is run:
                    self._current = None
                    self.failure = failure
            self.changes.tell()

        self.worker = threading.Thread(target=guarded, name="assistant", daemon=True)
        self.worker.start()
        self.changes.tell()


class Chat(_Runs):
    """A conversation; its messages have the shape ANThology's chat reads."""

    def __init__(self, engines: Engines) -> None:
        """An empty conversation."""
        super().__init__(engines)
        self._messages: list[dict[str, Any]] = []
        self._cancel = threading.Event()

    def shown(self) -> list[dict[str, Any]]:
        """The messages as they are now, safe to hand to another thread."""
        with self._lock:
            return [dict(message) for message in self._messages]

    def send(self, text: str, settings: Settings) -> None:
        """Answer `text` after what was said so far; nothing happens during another answer."""
        text = text.strip()
        if self.busy or not text:
            return
        cancel = self._cancel = threading.Event()
        answer: dict[str, Any] = {"role": "assistant", "text": "", "streaming": True}
        with self._lock:
            self._messages.append({"role": "user", "text": text})
            asked = settings.messages(
                *({"role": m["role"], "content": m["text"]} for m in self._messages)
            )
            self._messages.append(answer)
        self._start(answer, lambda: self._answer(answer, asked, settings, cancel))

    def _answer(
        self,
        answer: dict[str, Any],
        asked: list[dict[str, Any]],
        settings: Settings,
        cancel: threading.Event,
    ) -> None:
        def write(piece: str) -> None:
            with self._lock:
                answer["text"] += piece
            self.changes.tell()

        try:
            engine = self.engines.open(chat_source(settings), settings.api_key)
            result = engine.generate(asked, settings.options(), write, cancel)
            with self._lock:
                answer["text"] = result.text
                answer["thinking"] = result.thinking
                answer["figures"] = {
                    "completion_tokens": result.completion_tokens,
                    "time_to_first_token_ms": result.time_to_first_token_ms,
                    "decode_tokens_per_second": result.decode_tokens_per_second,
                    "finish_reason": result.finish_reason,
                    "thinking_chars": len(result.thinking),
                }
        finally:
            with self._lock:
                answer["streaming"] = False
                # A failure is told beside the conversation, not as an empty answer.
                if "figures" not in answer and not answer["text"]:
                    self._messages = [m for m in self._messages if m is not answer]

    def stop(self) -> None:
        """End the answer after its current token; what is there stays."""
        self._cancel.set()

    def clear(self) -> None:
        """Forget the conversation and end its answer."""
        self._cancel.set()
        with self._lock:
            self._messages = []
            self._current = None
            self.failure = None
        self.changes.tell()


class Agent(_Runs):
    """One question after another to OxidANT's agent loop; its events have the shape ANThology's run view reads."""

    def __init__(self, engines: Engines, tools: AgentTools) -> None:
        """Nothing was asked yet."""
        super().__init__(engines)
        self.tools = tools
        # Which run is shown, counted from 1; 0 shows the start.
        self.run = 0
        self.question = ""
        self.source = Source()
        self._runs = 0
        self._events: list[str] = []
        self._piece = ""
        self._control: Any = None

    def shown(self) -> list[str]:
        """The events so far. What was told never changes: text that came since is an event of its own."""
        with self._lock:
            self._settle()
            return list(self._events)

    def _settle(self) -> None:
        if self._piece:
            self._events.append(json.dumps({"kind": "piece", "text": self._piece}))
            self._piece = ""

    def ask(self, question: str, settings: Settings) -> None:
        """Start a run; nothing happens during another one."""
        question = question.strip()
        if self.busy or not question:
            return
        control = oxidant.load().AgentControl()
        source = agent_source(settings, self.engines.models)
        with self._lock:
            self._runs += 1
            self.run = self._runs
            self.question, self.source = question, source
            self._events, self._piece = [], ""
            self._control = control

        def told(event: str) -> None:
            read = json.loads(event)
            with self._lock:
                if self._control is not control:
                    return
                if read["kind"] == "piece":
                    self._piece += read["text"]
                else:
                    self._settle()
                    self._events.append(event)
            self.changes.tell()

        def work() -> None:
            engine = self.engines.open(source, settings.api_key)
            ruled = replace(
                settings, system=f"{_AGENT_RULE}\n\n{settings.system}".strip()
            )
            asked = ruled.messages({"role": "user", "content": question})
            # Greedy whatever the chat samples with: a drawn token breaks a call's JSON.
            options = GenerationOptions(max_new_tokens=_AGENT_STEP_TOKENS)
            engine.run_agent(asked, self.tools, told, control, options)

        self._start(control, work)

    def approve(self, call_id: str) -> None:
        """Let the waiting call run."""
        if self._control is not None:
            self._control.approve(call_id)

    def deny(self, call_id: str) -> None:
        """Refuse the waiting call; the model reads that."""
        if self._control is not None:
            self._control.deny(call_id)

    def stop(self) -> None:
        """End the run; it tells its own end."""
        if self._control is not None:
            self._control.cancel()

    def clear(self) -> None:
        """End the run and go back to the start."""
        self.stop()
        with self._lock:
            self.run = 0
            self.question = ""
            self._events, self._piece = [], ""
            self._control = None
            self._current = None
            self.failure = None
        self.changes.tell()
