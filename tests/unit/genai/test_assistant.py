"""The assistant without a window: a conversation, the agent's runs, the models and the settings, over fakes."""

from __future__ import annotations

import json
import threading
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from orchestrant import oxidant
from orchestrant.genai import assistant, models as text_models
from orchestrant.genai.assistant import Agent, Chat, Engines, Settings, Source
from orchestrant.genai.engine import GenaiError, GenerationResult
from orchestrant.genai.models import Download, ModelProblem, TextModels


if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


class ModelFailure(Exception):  # noqa: N818 -- the bridge's own name
    """The bridge's exception: args are (kind, message)."""


class _Control:
    """The bridge's AgentControl, which keeps what it was told."""

    def __init__(self) -> None:
        self.told: list[tuple[str, ...]] = []

    def approve(self, call_id: str) -> None:
        self.told.append(("approve", call_id))

    def deny(self, call_id: str) -> None:
        self.told.append(("deny", call_id))

    def cancel(self) -> None:
        self.told.append(("cancel",))


class _Engine:
    """An engine whose runs do what the test hands it."""

    def __init__(self, run: Callable[..., Any]) -> None:
        self.run = run
        self.asked: list[Any] = []

    def generate(self, messages: Any, options: Any, on_text: Any, cancel: Any) -> Any:  # noqa: ANN401
        self.asked.append((messages, options))
        return self.run(on_text, cancel)

    def run_agent(
        self,
        messages: Any,  # noqa: ANN401
        tools: Any,  # noqa: ANN401
        on_event: Any,  # noqa: ANN401
        control: Any,  # noqa: ANN401
        options: Any,  # noqa: ANN401
    ) -> None:
        del tools
        self.asked.append((messages, options))
        self.run(on_event, control)


def engines_over(engine: _Engine, **installed: Path) -> Engines:
    """Engines that open `engine` for every source."""
    models = SimpleNamespace(
        installed=installed,
        runs_here=True,
        first_of=lambda names: next((n for n in names if n in installed), None),
    )
    engines = Engines(cast("TextModels", models))
    engines.opened = []  # ty: ignore[unresolved-attribute]

    def opened(source: Source, api_key: str) -> _Engine:
        engines.opened.append((source, api_key))  # ty: ignore[unresolved-attribute]
        return engine

    engines.open = opened  # ty: ignore[invalid-assignment]
    return engines


def done(runs: Chat | Agent) -> None:
    """Wait for the run's thread."""
    assert runs.worker is not None
    runs.worker.join(5)
    assert not runs.worker.is_alive()


def answer(on_text: Any, _cancel: Any) -> GenerationResult:  # noqa: ANN401
    """Two pieces and their result."""
    on_text("Two ")
    on_text("cats.")
    return GenerationResult(
        text="Two cats.",
        tokens=[1, 2, 3],
        finish_reason="stop",
        time_to_first_token_ms=12.0,
        decode_tokens_per_second=30.0,
        thinking="Hm.",
    )


def test_a_conversation_keeps_its_turns_and_an_answers_figures() -> None:
    """The next question carries the whole conversation; the system prompt stands before it but is no message."""
    engine = _Engine(answer)
    chat = Chat(engines_over(engine))
    settings = Settings(system="Be brief.", model="m", api_key="k")
    chat.send(" What is there? ", settings)
    done(chat)
    chat.send("Sure?", settings)
    done(chat)
    shown = chat.shown()
    assert [m["role"] for m in shown] == ["user", "assistant"] * 2
    assert shown[0]["text"] == "What is there?"
    assert shown[1] == {
        "role": "assistant",
        "text": "Two cats.",
        "streaming": False,
        "thinking": "Hm.",
        "figures": {
            "completion_tokens": 3,
            "time_to_first_token_ms": 12.0,
            "decode_tokens_per_second": 30.0,
            "finish_reason": "stop",
            "thinking_chars": 3,
        },
    }
    messages, _options = engine.asked[1]
    assert [m["content"] for m in messages] == [
        "Be brief.",
        "What is there?",
        "Two cats.",
        "Sure?",
    ]
    assert not chat.busy


def test_a_failed_answer_leaves_its_question_and_says_why() -> None:
    """No empty bubble stays behind; the next question clears the failure."""

    def fail(_on_text: Any, _cancel: Any) -> GenerationResult:  # noqa: ANN401
        msg = "refused"
        raise GenaiError(msg, kind="endpoint_unreachable")

    engine = _Engine(fail)
    chat = Chat(engines_over(engine))
    chat.send("hi", Settings())
    done(chat)
    assert [m["role"] for m in chat.shown()] == ["user"]
    assert chat.failure is not None
    assert chat.failure.kind == "endpoint_unreachable"
    engine.run = answer
    chat.send("again", Settings())
    done(chat)
    assert chat.failure is None


def test_only_one_answer_runs_and_stop_keeps_what_is_there() -> None:
    """A second question during an answer is ignored; stop ends the run it was meant for."""
    started = threading.Event()

    def wait(on_text: Any, cancel: threading.Event) -> GenerationResult:  # noqa: ANN401
        on_text("Two ")
        started.set()
        assert cancel.wait(5)
        return GenerationResult(text="Two ", tokens=[1], finish_reason="cancelled")

    engine = _Engine(wait)
    chat = Chat(engines_over(engine))
    chat.send("first", Settings())
    assert started.wait(5)
    chat.send("second", Settings())
    assert len(engine.asked) == 1
    assert chat.shown()[1]["streaming"] is True
    chat.stop()
    done(chat)
    assert chat.shown()[1]["text"] == "Two "


def test_a_cleared_conversation_hears_nothing_of_its_old_answer() -> None:
    """The old run ends in the background and cannot write into the new conversation."""
    started, go_on = threading.Event(), threading.Event()

    def late(on_text: Any, _cancel: Any) -> GenerationResult:  # noqa: ANN401
        started.set()
        assert go_on.wait(5)
        on_text("late")
        msg = "late too"
        raise GenaiError(msg, kind="generation_failed")

    chat = Chat(engines_over(_Engine(late)))
    chat.send("old", Settings())
    assert started.wait(5)
    chat.clear()
    assert (chat.shown(), chat.busy) == ([], False)
    go_on.set()
    done(chat)
    assert (chat.shown(), chat.failure) == ([], None)


@pytest.fixture
def control(monkeypatch: pytest.MonkeyPatch) -> None:
    """The bridge with only its AgentControl."""
    monkeypatch.setattr(oxidant, "load", lambda: SimpleNamespace(AgentControl=_Control))


@pytest.mark.usefixtures("control")
def test_the_agents_text_is_told_in_events_that_never_change() -> None:
    """A page draws while pieces arrive; what it drew must stay, or the client would tell it twice."""
    drawn, go_on = threading.Event(), threading.Event()

    def run(on_event: Any, _control: Any) -> None:  # noqa: ANN401
        on_event(json.dumps({"kind": "step", "index": 0}))
        on_event(json.dumps({"kind": "piece", "text": "The "}))
        on_event(json.dumps({"kind": "piece", "text": "camera "}))
        drawn.set()
        assert go_on.wait(5)
        on_event(json.dumps({"kind": "piece", "text": "runs."}))
        on_event(json.dumps({"kind": "finished"}))

    engine = _Engine(run)
    agent = Agent(engines_over(engine), cast("Any", None))
    agent.ask("Is it on?", Settings(temperature=0.9, system="Be brief."))
    assert drawn.wait(5)
    first = agent.shown()
    go_on.set()
    done(agent)
    events = agent.shown()
    assert events[: len(first)] == first
    told = [json.loads(event) for event in events]
    assert [event["kind"] for event in told] == ["step", "piece", "piece", "finished"]
    assert [event["text"] for event in told[1:3]] == ["The camera ", "runs."]
    messages, options = engine.asked[0]
    # A drawn token breaks a call's JSON, so the agent is greedy whatever the chat samples with.
    assert options.temperature == 0
    # The rule to ask a tool first stands before the reader's own prompt.
    assert [m["role"] for m in messages] == ["system", "user"]
    assert messages[0]["content"].endswith("sentence.\n\nBe brief.")
    assert (agent.run, agent.question) == (1, "Is it on?")


@pytest.mark.usefixtures("control")
def test_a_call_is_approved_or_denied_on_the_run_that_asked() -> None:
    """Each run has its own control; a new conversation ends the old run."""
    waiting, go_on = threading.Event(), threading.Event()
    controls: list[_Control] = []

    def run(_on_event: Any, control: _Control) -> None:  # noqa: ANN401
        controls.append(control)
        waiting.set()
        assert go_on.wait(5)

    agent = Agent(engines_over(_Engine(run)), cast("Any", None))
    agent.approve("nobody asked")
    agent.ask("Forget it", Settings())
    assert waiting.wait(5)
    agent.approve("call-1")
    agent.deny("call-2")
    agent.clear()
    assert controls[0].told == [("approve", "call-1"), ("deny", "call-2"), ("cancel",)]
    assert (agent.run, agent.shown(), agent.busy) == (0, [], False)
    go_on.set()
    done(agent)
    agent.ask("Again", Settings())
    done(agent)
    # Never the number of a run the client has drawn already.
    assert agent.run == 2


def test_the_agent_prefers_a_model_of_this_disk_that_calls_tools() -> None:
    """SmolLM2 calls no tools, so the server answers unless Qwen3 is here and GenAI loads."""
    settings = Settings(base_url="http://here", server_model="big")
    server = Source(base_url="http://here", server_model="big")

    def among(*names: str, runs_here: bool = True) -> Any:  # noqa: ANN401
        return SimpleNamespace(
            runs_here=runs_here,
            first_of=lambda asked: next((n for n in asked if n in names), None),
        )

    assert assistant.agent_source(settings, among("smollm2-cpu")) == server
    assert assistant.agent_source(settings, among("qwen3_0_6b-cpu")) == Source(
        "qwen3_0_6b-cpu", "cpu"
    )
    both = among("qwen3_0_6b-cpu", "qwen3_0_6b-dml")
    assert assistant.agent_source(settings, both).provider == "dml"
    nowhere = among("qwen3_0_6b-cpu", runs_here=False)
    assert assistant.agent_source(settings, nowhere) == server


def test_a_loaded_model_stays_until_another_is_asked_for(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Loading takes seconds, and two models at once may not fit."""
    loaded: list[tuple[Path, str]] = []

    def load(folder: Path, provider: str) -> object:
        loaded.append((folder, provider))
        return object()

    monkeypatch.setattr(oxidant, "RustGenaiEngine", load)
    models = SimpleNamespace(installed={"a": tmp_path / "a", "b": tmp_path / "b"})
    engines = Engines(cast("TextModels", models))
    first = engines.open(Source("a", "cpu"), "")
    assert engines.open(Source("a", "cpu"), "") is first
    assert engines.open(Source("b", "cpu"), "") is not first
    assert loaded == [(tmp_path / "a", "cpu"), (tmp_path / "b", "cpu")]
    with pytest.raises(GenaiError, match="not on this disk") as caught:
        engines.open(Source("c", "cpu"), "")
    assert caught.value.kind == "model_load_failed"


def test_the_settings_come_back_without_the_api_key(tmp_path: Path) -> None:
    """The key is a secret and the file is not; an unreadable file is the defaults."""
    path = tmp_path / "deep" / "assistant.json"
    kept = Settings(source="endpoint", api_key="secret", top_k=0, stop=("a", "b"))
    kept.write(path)
    assert "secret" not in path.read_text(encoding="utf-8")
    assert Settings.read(path) == Settings(source="endpoint", top_k=0, stop=("a", "b"))
    assert Settings.read(tmp_path / "none.json") == Settings()
    path.write_text('{"top_k": 7, "of_a_later_version": 1}', encoding="utf-8")
    assert Settings.read(path) == Settings(top_k=7)
    for broken in ("{", "[]"):
        path.write_text(broken, encoding="utf-8")
        assert Settings.read(path) == Settings()


class _Models:
    """The bridge's model functions: two in the lock, one on the disk."""

    ModelFailure = ModelFailure

    def __init__(self) -> None:
        self.here = {"small": "/models/small"}
        self.fail: ModelFailure | None = None
        self.stopped = False

    def language_models(self) -> list[str]:
        return ["small", "large", "offline"]

    def installed_model(self, name: str, _root: str) -> str | None:
        return self.here.get(name)

    def model_bytes(self, name: str) -> int | None:
        if name == "offline":
            kind = "unreachable"
            raise ModelFailure(kind, "no route")
        return 7_000_000

    def genai_available(self) -> bool:
        return True

    def fetch_model(self, name: str, root: str, progress: Any) -> str:  # noqa: ANN401
        for step in (1, 2):
            if not progress(step, 2):
                self.stopped = True
                kind = "cancelled"
                raise ModelFailure(kind, "stopped")
        if self.fail is not None:
            raise self.fail
        self.here[name] = f"{root}/{name}"
        return self.here[name]


@pytest.fixture
def lock(monkeypatch: pytest.MonkeyPatch) -> _Models:
    """The bridge with only its model functions."""
    bridge = _Models()
    monkeypatch.setattr(oxidant, "available", lambda: True)
    monkeypatch.setattr(oxidant, "load", lambda: bridge)
    return bridge


def finished(worker: threading.Thread | None) -> None:
    """Wait for a thread the models started."""
    assert worker is not None
    worker.join(5)
    assert not worker.is_alive()


@pytest.mark.usefixtures("lock")
def test_the_list_knows_the_disk_first_and_the_sizes_where_a_server_answers(
    tmp_path: Path,
) -> None:
    """Without a network the list still offers what is here."""
    models = TextModels(tmp_path)
    told: list[int] = []
    leave = models.changes.listen(lambda: told.append(len(models.sizes)))
    finished(models.load())
    assert models.load() is None
    assert list(models.installed) == ["small"]
    assert models.sizes == {"large": 7_000_000}
    assert models.runs_here is True
    assert models.first_of(["large", "small"]) == "small"
    assert told == [0, 1]
    leave()
    models.changes.tell()
    assert told == [0, 1]


def test_a_download_reports_ends_and_can_be_stopped(
    lock: _Models, tmp_path: Path
) -> None:
    """One at a time; its failure keeps OxidANT's kind for the page to word."""
    models = TextModels(tmp_path)
    finished(models.load())
    seen: list[Download | None] = []
    models.changes.listen(lambda: seen.append(models.download))
    finished(models.fetch("large"))
    assert Download("large", 2, 2) in seen
    assert models.download is None
    assert "large" in models.installed

    lock.fail = ModelFailure("hash_mismatch", "abc is not def")
    finished(models.fetch("offline"))
    assert models.problem == ModelProblem("hash_mismatch", "abc is not def")

    refused: list[object] = []

    def stop() -> None:
        if models.download is not None:
            refused.append(models.fetch("large"))
            models.cancel()

    leave = models.changes.listen(stop)
    lock.fail = None
    finished(models.fetch("offline"))
    leave()
    # A second one during the first is refused.
    assert set(refused) == {None}
    assert lock.stopped
    assert models.problem == ModelProblem("cancelled", "stopped")


def test_an_install_without_the_bridge_offers_no_model(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The page then says so instead of waiting for a list."""
    monkeypatch.setattr(text_models.oxidant, "available", lambda: False)
    models = TextModels(tmp_path)
    finished(models.load())
    assert (models.names, models.runs_here) == ((), False)
