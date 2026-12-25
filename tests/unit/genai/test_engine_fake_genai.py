"""GenaiEngine's decode loop, provider choice and error kinds over a fake onnxruntime_genai module, on every host."""

from __future__ import annotations

import functools
import io
import json
import time
import types
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import pytest

from orchestrant.documents import cli as docs_cli
from orchestrant.genai import chat, engine as genai_engine, text_cli
from orchestrant.genai.engine import GenaiEngine, GenaiError, GenerationOptions


if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

EOS = 9
PROMPT = [10, 11, 12]
PIECES = {1: "The", 2: " capital", 3: " is", 4: " Paris", 5: ".", EOS: ""}
ANSWER = [1, 2, 3, 4, 5, EOS]


@dataclass
class Script:
    """What the fake library decodes and fails with, and what the engine asked of it."""

    tokens: list[int] = field(default_factory=lambda: list(ANSWER))
    load_error: str = ""
    template_error: str = ""
    generator_error: str = ""
    prompt_error: str = ""
    prefill_seconds: float = 0.0
    providers: list[str] = field(default_factory=list)
    cleared: bool = False
    search: dict[str, Any] = field(default_factory=dict)
    chats: list[str] = field(default_factory=list)
    guidance: tuple[str, str] | None = None
    overlays: list[dict[str, Any]] = field(default_factory=list)
    # The one native call that raises RuntimeError: config, tokenizer, encode, params, search, create_stream, is_done or decode.
    failing: str = ""


def fail_if(script: Script, call: str) -> None:
    """Raise the native RuntimeError where the script says."""
    if script.failing == call:
        msg = f"native {call} failed"
        raise RuntimeError(msg)


class Config:
    """``og.Config``: records the provider list the engine leaves."""

    def __init__(self, script: Script, _path: str) -> None:
        """Start with the config file's own provider, as GenAI does."""
        self.script = script
        fail_if(script, "config")
        script.providers.append("default")

    def clear_providers(self) -> None:
        """Drop every provider."""
        self.script.providers.clear()
        self.script.cleared = True

    def append_provider(self, name: str) -> None:
        """Add one provider."""
        self.script.providers.append(name)

    def overlay(self, text: str) -> None:
        """Record the overlay the engine lays over genai_config.json."""
        self.script.overlays.append(json.loads(text))


class Model:
    """``og.Model``: fails to load when the script says so."""

    def __init__(self, config: Config) -> None:
        """Load, or raise the scripted load error."""
        self.script = config.script
        if self.script.load_error:
            raise RuntimeError(self.script.load_error)


class Stream:
    """``Tokenizer.create_stream()``: one piece per token."""

    def __init__(self, script: Script) -> None:
        """Share the script."""
        self.script = script

    def decode(self, token: int) -> str:
        """Return the token's piece."""
        fail_if(self.script, "decode")
        return PIECES[token]


class Tokenizer:
    """``og.Tokenizer``: a fixed prompt, and a template that records its chat."""

    def __init__(self, model: Model) -> None:
        """Share the model's script."""
        self.script = model.script
        fail_if(self.script, "tokenizer")

    def encode(self, _text: str) -> list[int]:
        """Return the fixed prompt ids."""
        fail_if(self.script, "encode")
        return list(PROMPT)

    def apply_chat_template(self, chat: str, *, add_generation_prompt: bool) -> str:
        """Record the chat, or raise the scripted template error."""
        if self.script.template_error:
            raise RuntimeError(self.script.template_error)
        self.script.chats.append(chat)
        return f"<prompt add={add_generation_prompt}>"

    def create_stream(self) -> Stream:
        """Return a fresh stream."""
        fail_if(self.script, "create_stream")
        return Stream(self.script)


class GeneratorParams:
    """``og.GeneratorParams``: records the search options."""

    def __init__(self, model: Model) -> None:
        """Share the model's script."""
        self.script = model.script
        fail_if(self.script, "params")

    def set_search_options(self, **options: object) -> None:
        """Record the options."""
        fail_if(self.script, "search")
        self.script.search = dict(options)

    def set_guidance(self, kind: str, schema: str) -> None:
        """Accept a schema, as a GenAI with llguidance does; the text and docs commands ask for one."""
        self.script.guidance = (kind, schema)


class Generator:
    """``og.Generator``: decodes the scripted tokens until the end token, the budget or the script runs out."""

    def __init__(self, model: Model, _params: GeneratorParams) -> None:
        """Build, or raise the scripted generator error."""
        self.script = model.script
        if self.script.generator_error:
            raise RuntimeError(self.script.generator_error)
        self.left = list(self.script.tokens)
        self.length = 0
        self.last = -1

    def append_tokens(self, prompt: Sequence[int]) -> None:
        """Take the prompt after the scripted prefill time, or raise the scripted prompt error."""
        if self.script.prompt_error:
            raise RuntimeError(self.script.prompt_error)
        time.sleep(self.script.prefill_seconds)
        self.length = len(prompt)

    def is_done(self) -> bool:
        """Return whether the end token, the budget or the script ended it."""
        fail_if(self.script, "is_done")
        budget = int(self.script.search["max_length"])
        return not self.left or self.last == EOS or self.length >= budget

    def generate_next_token(self) -> None:
        """Decode the next scripted token."""
        self.last = self.left.pop(0)
        self.length += 1

    def get_next_tokens(self) -> list[int]:
        """Return the token just decoded."""
        return [self.last]


def fake_genai(script: Script) -> types.ModuleType:
    """Return a module with the names the engine calls on ``onnxruntime_genai``, driven by ``script``."""
    module = types.ModuleType("onnxruntime_genai")
    vars(module).update(
        Config=functools.partial(Config, script),
        Model=Model,
        Tokenizer=Tokenizer,
        GeneratorParams=GeneratorParams,
        Generator=Generator,
    )
    return module


@pytest.fixture
def model_dir(tmp_path: Path) -> Path:
    """Write the one file the engine reads itself, naming the end token."""
    (tmp_path / "genai_config.json").write_text(
        json.dumps({"model": {"eos_token_id": [EOS]}}), encoding="utf-8"
    )
    return tmp_path


def user(text: str) -> list[dict[str, str]]:
    """Return one user message."""
    return [{"role": "user", "content": text}]


def test_greedy_decoding_streams_each_piece_and_stops_at_the_end_token(
    model_dir: Path,
) -> None:
    """The text, ids, prompt size and search options of a greedy run up to the end token."""
    script = Script()
    pieces: list[str] = []
    engine = GenaiEngine(model_dir, og=fake_genai(script))
    result = engine.generate(
        user("Capital?"), GenerationOptions(max_new_tokens=10), pieces.append
    )
    assert result.text == "The capital is Paris."
    assert pieces == ["The", " capital", " is", " Paris", "."]
    assert result.tokens == ANSWER
    assert result.finish_reason == "stop"
    assert result.prompt_tokens == len(PROMPT)
    assert script.search == {"max_length": len(PROMPT) + 10, "do_sample": False}


def test_the_budget_ends_a_run_with_length(model_dir: Path) -> None:
    """Two new tokens after a three-token prompt, and no end token among them."""
    script = Script()
    engine = GenaiEngine(model_dir, og=fake_genai(script))
    result = engine.generate(user("Capital?"), GenerationOptions(max_new_tokens=2))
    assert result.tokens == [1, 2]
    assert result.finish_reason == "length"


def test_a_temperature_asks_for_sampling_with_its_options(model_dir: Path) -> None:
    """Sampling passes temperature, top_p and top_k on."""
    script = Script()
    engine = GenaiEngine(model_dir, og=fake_genai(script))
    options = GenerationOptions(max_new_tokens=4, temperature=0.7, top_p=0.9, top_k=5)
    engine.generate(user("Capital?"), options)
    assert script.search == {
        "max_length": len(PROMPT) + 4,
        "do_sample": True,
        "temperature": 0.7,
        "top_p": 0.9,
        "top_k": 5,
    }


@pytest.mark.parametrize(
    ("provider", "appended"), [("cpu", []), ("cuda", ["cuda"]), ("dml", ["dml"])]
)
def test_the_provider_replaces_the_configs_own_list(
    model_dir: Path, provider: str, appended: list[str]
) -> None:
    """CPU appends nothing, as GenAI's CPU path needs no provider entry."""
    script = Script()
    GenaiEngine(model_dir, provider=provider, og=fake_genai(script))
    assert script.cleared
    assert script.providers == appended


@pytest.mark.parametrize(
    ("provider", "message", "kind"),
    [
        ("cuda", "CUDA execution provider is not available", "provider_unavailable"),
        ("cuda", "model.onnx: bad weights", "model_load_failed"),
        ("cpu", "CUDA execution provider is not available", "model_load_failed"),
    ],
)
def test_a_load_failure_names_the_provider_only_when_it_is_to_blame(
    model_dir: Path, provider: str, message: str, kind: str
) -> None:
    """A load error blames the provider only when it names the one that was asked for."""
    with pytest.raises(GenaiError) as caught:
        GenaiEngine(
            model_dir, provider=provider, og=fake_genai(Script(load_error=message))
        )
    assert caught.value.kind == kind


def test_a_template_failure_is_its_own_kind(model_dir: Path) -> None:
    """The server maps it to 400, not 500."""
    engine = GenaiEngine(model_dir, og=fake_genai(Script(template_error="no template")))
    with pytest.raises(GenaiError) as caught:
        engine.generate(user("Capital?"))
    assert caught.value.kind == "chat_template_failed"


def test_only_a_value_genai_refuses_is_the_requests_fault(
    model_dir: Path, generator_words: tuple[str, str]
) -> None:
    """GenAI also takes the model's memory as it creates the generator, and running out of it is a 500."""
    words, kind = generator_words
    engine = GenaiEngine(model_dir, og=fake_genai(Script(generator_error=words)))
    with pytest.raises(GenaiError) as caught:
        engine.generate(user("Capital?"))
    assert (caught.value.kind, caught.value.detail) == (kind, words)


def test_a_failure_as_the_prompt_goes_in_is_never_the_requests_fault(
    model_dir: Path,
) -> None:
    """GenAI has taken every value of the request by then, and an empty prompt was refused before it."""
    script = Script(prompt_error="top_k must be 0 or greater")
    engine = GenaiEngine(model_dir, og=fake_genai(script))
    with pytest.raises(GenaiError) as caught:
        engine.generate(user("Capital?"))
    assert caught.value.kind == "generation_failed"


def test_the_template_sees_only_role_and_content(model_dir: Path) -> None:
    """Keys a client adds, such as ``name``, never reach the chat template."""
    script = Script()
    engine = GenaiEngine(model_dir, og=fake_genai(script))
    engine.generate([{"role": "user", "content": "Capital?", "name": "jonas"}])
    assert json.loads(script.chats[0]) == user("Capital?")


def test_a_cancel_during_the_run_ends_it_after_the_current_token(
    model_dir: Path,
) -> None:
    """The first piece cancels, so the end token after it is never decoded."""
    engine = GenaiEngine(model_dir, og=fake_genai(Script(tokens=[1, EOS])))
    result = engine.generate(user("Capital?"), on_text=lambda _piece: engine.cancel())
    assert result.tokens == [1]
    assert result.finish_reason == "cancelled"


def test_a_cancel_before_the_run_does_not_stop_it(model_dir: Path) -> None:
    """A cancel that arrived with no run in flight is cleared when the next one starts."""
    engine = GenaiEngine(model_dir, og=fake_genai(Script()))
    engine.cancel()
    result = engine.generate(user("Capital?"))
    assert result.tokens == ANSWER
    assert result.finish_reason == "stop"


def test_the_first_tokens_time_counts_the_prefill_in_milliseconds(
    model_dir: Path,
) -> None:
    """A 50 ms prefill shows up in the first token's time."""
    engine = GenaiEngine(model_dir, og=fake_genai(Script(prefill_seconds=0.05)))
    result = engine.generate(user("Capital?"))
    assert result.time_to_first_token_ms >= 50


@pytest.mark.parametrize(
    "call", ["encode", "params", "search", "create_stream", "is_done", "decode"]
)
def test_a_native_error_at_any_call_site_is_generation_failed(
    model_dir: Path, call: str
) -> None:
    """Outside GenaiError these left the server as a 500 without a kind and ended the describer's thread."""
    engine = GenaiEngine(model_dir, og=fake_genai(Script(failing=call)))
    with pytest.raises(GenaiError) as raised:
        engine.generate(user("Capital?"))
    assert raised.value.kind == "generation_failed"
    assert f"native {call} failed" in str(raised.value)
    # The lock was let go: a second run reaches the same call instead of waiting for ever.
    with pytest.raises(GenaiError):
        engine.generate(user("Capital?"))


@pytest.mark.parametrize("call", ["config", "tokenizer"])
def test_a_native_error_while_loading_is_model_load_failed(
    model_dir: Path, call: str
) -> None:
    """A broken genai_config.json or tokenizer left the CLIs with a traceback instead of exit 2."""
    with pytest.raises(GenaiError) as raised:
        GenaiEngine(model_dir, og=fake_genai(Script(failing=call)))
    assert raised.value.kind == "model_load_failed"


def test_a_native_error_while_counting_the_prompt_is_generation_failed(
    model_dir: Path,
) -> None:
    """The text tasks size their input with prompt_tokens before any answer."""
    engine = GenaiEngine(model_dir, og=fake_genai(Script(failing="encode")))
    with pytest.raises(GenaiError) as raised:
        engine.prompt_tokens(user("Capital?"))
    assert raised.value.kind == "generation_failed"


def docs_ask(model_dir: Path, tmp_path: Path) -> int:
    """Index one file, then ask about it, so the command reaches the model."""
    root = tmp_path / "share"
    root.mkdir()
    (root / "a.txt").write_text("Die Nummer lautet 4711.", encoding="utf-8")
    db = str(tmp_path / "i.db")
    assert (
        docs_cli.main(["index", "--root", str(root), "--db", db], stdout=io.StringIO())
        == 0
    )
    argv = ["ask", "Nummer", "--db", db, "--model-dir", str(model_dir)]
    return docs_cli.main(argv, stdout=io.StringIO())


COMMANDS = {
    "orchestrant-chat": lambda model, _tmp: chat.main(
        ["--engine", "python", "--model-dir", str(model), "--prompt", "Capital?"],
        stdout=io.StringIO(),
    ),
    "orchestrant-text": lambda model, _tmp: text_cli.main(
        [
            "classify",
            "--model-dir",
            str(model),
            "--text",
            "Hallo Welt",
            "--labels",
            "a, b",
        ],
        stdout=io.StringIO(),
    ),
    "orchestrant-docs": docs_ask,
}


@pytest.mark.parametrize(
    ("call", "kind"),
    [
        ("tokenizer", "model_load_failed"),
        ("encode", "generation_failed"),
        ("decode", "generation_failed"),
    ],
)
@pytest.mark.parametrize("command", sorted(COMMANDS))
def test_each_command_exits_2_naming_a_native_error(
    model_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    command: str,
    call: str,
    kind: str,
) -> None:
    """A native GenAI error is a named error with exit 2 in every command, never a traceback."""
    monkeypatch.setattr(
        genai_engine, "import_genai", lambda: fake_genai(Script(failing=call))
    )
    assert COMMANDS[command](model_dir, tmp_path) == 2
    assert f"{command}: {kind}: native {call} failed" in capsys.readouterr().err


def test_a_thread_cap_reaches_the_decoder_session_and_none_takes_the_text_rule(
    model_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """yolo-monitor caps the describe engine at one thread (owner decision); with no cap the text rule decides."""
    script = Script()
    GenaiEngine(model_dir, og=fake_genai(script), threads=1)
    assert script.overlays == [
        {"model": {"decoder": {"session_options": {"intra_op_num_threads": 1}}}}
    ]
    for usable, expected in ((4, 1), (8, 3), (32, 4)):
        monkeypatch.setattr(genai_engine.cpus, "usable_cpus", lambda n=usable: n)
        uncapped = Script()
        GenaiEngine(model_dir, og=fake_genai(uncapped))
        assert uncapped.overlays == [
            {
                "model": {
                    "decoder": {"session_options": {"intra_op_num_threads": expected}}
                }
            }
        ], usable


def test_a_model_that_names_its_own_threads_keeps_them(tmp_path: Path) -> None:
    """A count in genai_config.json wins over the text rule."""
    (tmp_path / "genai_config.json").write_text(
        json.dumps(
            {
                "model": {
                    "eos_token_id": [EOS],
                    "decoder": {"session_options": {"intra_op_num_threads": 6}},
                }
            }
        ),
        encoding="utf-8",
    )
    script = Script()
    GenaiEngine(tmp_path, og=fake_genai(script))
    assert script.overlays == []
