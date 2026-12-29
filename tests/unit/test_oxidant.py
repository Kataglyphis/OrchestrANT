"""OxidANT's Rust engine behind the monitor and chat interfaces: fakes for the adapter, the real bridge where built."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import sysconfig
import threading
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest

from orchestrant import engines, oxidant
from orchestrant.genai import engine as engine_module
from orchestrant.genai.engine import GenaiError, GenerationOptions


if TYPE_CHECKING:
    from collections.abc import Callable


def test_the_wheels_versioned_core_library_is_the_one_named(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """OxidANT gets the wheel's libonnxruntime.so.1.31.1: never a provider, nor the amd plugin core .so.1 beside it."""
    capi = tmp_path / "onnxruntime" / "capi"
    capi.mkdir(parents=True)
    names = [
        "libonnxruntime_providers_shared.so",
        "libonnxruntime.so.1",
        "libonnxruntime.so.1.31.1",
        "onnxruntime.dll",
    ]
    for name in names:
        (capi / name).write_bytes(b"")
    spec = SimpleNamespace(submodule_search_locations=[str(capi.parent)])
    monkeypatch.setattr(oxidant.importlib.util, "find_spec", lambda _name: spec)
    found = oxidant._wheel_ort()  # noqa: SLF001 -- the lookup the package's ORT_DYLIB_PATH comes from
    want = "onnxruntime.dll" if sys.platform == "win32" else "libonnxruntime.so.1.31.1"
    assert found is not None
    assert found.name == want


def test_a_bgr_frame_becomes_opaque_rgba() -> None:
    """Blue, green and red swap places and alpha is 255; a gray frame repeats its channel."""
    frame = np.array([[[1, 2, 3], [4, 5, 6]]], dtype=np.uint8)
    assert oxidant.rgba(frame) == bytes([3, 2, 1, 255, 6, 5, 4, 255])
    assert oxidant.rgba(np.array([[7]], dtype=np.uint8)) == bytes([7, 7, 7, 255])


class FakeEngine:
    """The bridge's Detector: one cat and one couch, whatever the frame."""

    device, backend, execution_provider, fallback_reason = "tract", "tract", "cpu", None

    def __init__(self) -> None:
        """Nothing seen yet."""
        self.calls: list[tuple[int, int, int, float]] = []

    def detect(
        self, rgba: bytes, width: int, height: int, threshold: float
    ) -> list[tuple[Any, ...]]:
        """Record the frame's size and threshold."""
        self.calls.append((len(rgba), width, height, threshold))
        return [(0.4, 1.6, 30.9, 40.0, 0.9, 15), (2.0, 3.0, 4.0, 5.0, 0.5, 57)]


def test_the_rust_detector_answers_the_loops_detected() -> None:
    """Boxes truncate to ints as the Python decode's, with no raw outputs and the frame's own size."""
    engine = FakeEngine()
    found = oxidant.RustDetector(engine=engine).detect(
        np.zeros((2, 3, 3), np.uint8), conf_threshold=0.4
    )
    assert engine.calls == [(24, 3, 2, 0.4)]
    assert found.detections[0] == {"bbox": [0, 1, 30, 40], "score": 0.9, "class_id": 15}
    assert (found.outputs, found.classification) == ([], None)
    assert found.inference_ms >= 0


def test_the_self_test_names_the_oxidant_device() -> None:
    """What describe() reports is what the self-test prints beside ORT's module."""
    described = oxidant.RustDetector(engine=FakeEngine()).describe()
    assert described == {
        "engine": "oxidant",
        "device": "tract",
        "backend": "tract",
        "execution_provider": "cpu",
        "fallback_reason": None,
    }


def test_directml_takes_the_gpu_index_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """OxidANT reads KATAGLYPHIS_DIRECTML_DEVICE_ID, so --gpu lands there for directml only."""
    monkeypatch.delenv("KATAGLYPHIS_DIRECTML_DEVICE_ID", raising=False)
    opened: list[tuple[str, str]] = []
    bridge = SimpleNamespace(
        Detector=lambda model, device: opened.append((model, device)) or FakeEngine()
    )
    monkeypatch.setattr(oxidant, "load", lambda: bridge)
    oxidant.RustDetector.open("m.onnx", "cpu", gpu=2)
    assert "KATAGLYPHIS_DIRECTML_DEVICE_ID" not in os.environ
    oxidant.RustDetector.open("m.onnx", "directml", gpu=2)
    assert os.environ["KATAGLYPHIS_DIRECTML_DEVICE_ID"] == "2"
    assert opened == [("m.onnx", "cpu"), ("m.onnx", "directml")]


class FakeTextFailureError(Exception):
    """The bridge's TextFailure: args are (kind, message, genai)."""


class FakeEndpoint:
    """The bridge's TextEndpoint: it streams two pieces and keeps what it was asked."""

    def __init__(self, *source: str | None) -> None:
        """Keep the server, the model and the key."""
        self.source = source
        self.ran: dict[str, Any] = {}

    def generate(
        self,
        turns: list[tuple[str, str]],
        on_text: Any,  # noqa: ANN401
        **options: Any,  # noqa: ANN401
    ) -> dict[str, Any]:
        """Stream, then name no token ids, as a server does."""
        self.ran = {"turns": turns, **options}
        on_text("Two ")
        on_text("cats.")
        return {
            "text": "Two cats.",
            "finish_reason": "stop",
            "prompt_tokens": 7,
            "completion_tokens": 4,
            "time_to_first_token_ms": 1.5,
            "decode_tokens_per_second": 99.0,
            "thinking": "Hm.",
        }

    def run_agent(
        self,
        turns: list[tuple[str, str]],
        tools: list[tuple[str, str, str, bool]],
        call: Callable[[str, str], str],
        tell: Callable[[str], None],
        control: object,
        **options: object,
    ) -> None:
        """Call the one tool and tell its answer."""
        self.ran = {"turns": turns, "tools": tools, "control": control, **options}
        tell(call("look", "{}"))

    def cancel(self) -> None:
        """Nothing runs that long."""


class FakeGenerator:
    """The bridge's TextGenerator: two pieces, then the result; cancel ends it early."""

    def __init__(self, model_dir: str, provider: str) -> None:
        """Refuse a provider GenAI has no route to, as OxidANT does."""
        del model_dir
        if provider == "migraphx":
            kind, why = "provider_unavailable", "'migraphx' is not cpu, cuda or dml"
            raise FakeTextFailureError(kind, why, "")
        self.pieces = ["Two ", "cats."]
        self.thinking_chars = 0
        self.started: dict[str, Any] = {}
        self.cancelled = threading.Event()

    def start(self, turns: list[tuple[str, str]], **options: Any) -> None:  # noqa: ANN401
        """Convert the arguments as PyO3 does, u32 and UTF-8, then keep what the run was asked."""
        for name in ("max_new_tokens", "top_k", "seed"):
            if options[name] is not None and not 0 <= options[name] < 2**32:
                msg = "out of range integral type conversion attempted"
                raise OverflowError(msg)
        for text in (*(part for turn in turns for part in turn), *options["stop"]):
            text.encode()
        self.started = {"turns": turns, **options}

    def pull(self) -> tuple[str, dict[str, Any] | None]:
        """The next piece; the result once the pieces or the cancel end it."""
        if self.pieces and not self.cancelled.is_set():
            return self.pieces.pop(0), None
        finish = "cancelled" if self.cancelled.is_set() else "stop"
        return "", {
            "text": "Two cats." if finish == "stop" else "Two ",
            "tokens": [1, 2, 3],
            "finish_reason": finish,
            "prompt_tokens": 7,
            "time_to_first_token_ms": 1.5,
            "decode_tokens_per_second": 99.0,
            "thinking": "h" * self.thinking_chars,
            "thinking_chars": self.thinking_chars,
        }

    def cancel(self) -> None:
        """Ask the run to end."""
        self.cancelled.set()


@pytest.fixture
def fake_bridge(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """The bridge with fake text classes, and a model directory with a config."""
    (tmp_path / "genai_config.json").write_text(
        '{"model": {"context_length": 2048}}', encoding="utf-8"
    )
    monkeypatch.setattr(
        oxidant,
        "load",
        lambda: SimpleNamespace(
            TextGenerator=FakeGenerator,
            TextEndpoint=FakeEndpoint,
            TextFailure=FakeTextFailureError,
        ),
    )
    return tmp_path


def test_the_rust_text_engine_streams_and_reports_like_the_python_one(
    fake_bridge: Path,
) -> None:
    """Pieces reach on_text, options cross by name, and the result is a GenerationResult."""
    engine = oxidant.RustGenaiEngine(fake_bridge)
    pieces: list[str] = []
    options = GenerationOptions(max_new_tokens=9, stop=("\n",))
    result = engine.generate(
        [{"role": "user", "content": "hi"}], options, pieces.append
    )
    assert pieces == ["Two ", "cats."]
    assert (
        result.text,
        result.finish_reason,
        result.completion_tokens,
        result.prompt_tokens,
    ) == ("Two cats.", "stop", 3, 7)
    started = engine._generator.started  # noqa: SLF001 -- the fake keeps what crossed
    assert started["turns"] == [("user", "hi")]
    assert (started["max_new_tokens"], started["stop"]) == (9, ["\n"])
    assert engine.context_tokens == 2048


@pytest.mark.parametrize(
    ("tokens", "hidden"),
    [
        ([5, 6], 0),
        ([1, 5, 2, 6], 3),
        ([1, 5, 6], 3),
        ([5, 6, 2, 7], 3),
        ([5, 1, 6, 2, 7], 3),
        ([], 0),
    ],
    ids=["none", "block", "cut", "opened_in_the_prompt", "after_text", "nothing"],
)
def test_the_tokens_of_a_thinking_block_are_counted_with_its_tags(
    tokens: list[int], hidden: int
) -> None:
    """1 opens and 2 closes; a tokenizer without the tags counts nothing."""
    assert oxidant.thinking_tokens(tokens, 1, 2) == hidden
    assert oxidant.thinking_tokens(tokens, None, None) == 0


@pytest.mark.parametrize(
    ("text", "chars", "hidden"),
    [("Two cats.", 0, 0), ("Two cats.", 9, 2), ("7", 4000, 3), ("", 9, 4)],
    ids=["no_thinking", "half", "one_word", "no_answer"],
)
def test_thinking_whose_tags_are_no_tokens_is_estimated_by_its_characters(
    text: str, chars: int, hidden: int
) -> None:
    """With no count, orchestrant-bench read the thinking as answer tokens; an answer keeps one of the four at least."""
    done = {"tokens": [5, 6, 7, 8], "text": text, "thinking_chars": chars}
    assert oxidant.hidden_tokens(done, None, None) == hidden


@pytest.mark.parametrize(
    ("added", "pieces", "chars", "hidden"),
    [
        ({"<think>": 1, "</think>": 2}, ["Two ", "cats."], 9, 2),
        ({"</think>": 2}, ["Hm. ", "Two ", "cats."], 12, 0),
        ({}, ["Two ", "cats."], 9, 1),
        ({}, ["Two ", "cats."], 0, 0),
    ],
    ids=["hidden", "streamed_before_its_end", "tags_are_no_tokens", "no_thinking"],
)
def test_the_result_counts_the_thinking_no_reader_got(
    fake_bridge: Path,
    added: dict[str, int],
    pieces: list[str],
    chars: int,
    hidden: int,
) -> None:
    """The fake decodes tokens 1 to 3 to "Two cats."; what it streamed beyond that was not hidden."""
    entries = [{"id": token, "content": text} for text, token in added.items()]
    (fake_bridge / "tokenizer.json").write_text(
        json.dumps({"added_tokens": entries}), encoding="utf-8"
    )
    engine = oxidant.RustGenaiEngine(fake_bridge)
    engine._generator.pieces = list(pieces)  # noqa: SLF001
    engine._generator.thinking_chars = chars  # noqa: SLF001
    result = engine.generate(
        [{"role": "user", "content": "hi"}], on_text=lambda _text: None
    )
    assert (result.hidden_thinking_tokens, result.completion_tokens) == (hidden, 3)
    assert engine.control_tokens == frozenset(added)


def test_a_run_cancel_event_reaches_the_rust_generator(fake_bridge: Path) -> None:
    """A set event cancels before the first pull, as GenaiEngine's per-run cancel does."""
    cancel = threading.Event()
    cancel.set()
    result = oxidant.RustGenaiEngine(fake_bridge).generate(
        [{"role": "user", "content": "hi"}], cancel=cancel
    )
    assert result.finish_reason == "cancelled"


def test_a_cancel_reaches_a_pull_that_hides_thinking(
    fake_bridge: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One pull decodes a whole thinking block, so an event set meanwhile must not wait for the block's end."""
    engine = oxidant.RustGenaiEngine(fake_bridge)
    generator = engine._generator  # noqa: SLF001 -- the fake whose pull blocks here
    cancel = threading.Event()
    reached: list[bool] = []

    def think() -> tuple[str, dict[str, Any] | None]:
        cancel.set()
        reached.append(generator.cancelled.wait(timeout=10))
        return FakeGenerator.pull(generator)

    monkeypatch.setattr(generator, "pull", think)
    result = engine.generate([{"role": "user", "content": "hi"}], cancel=cancel)
    assert (reached, result.finish_reason) == ([True], "cancelled")
    # The thread that handed it over ended with the run, so it cannot cancel the next one.
    generator.cancelled.clear()
    assert not generator.cancelled.wait(timeout=0.5)


def test_a_waiting_callers_cancel_leaves_the_run_before_it_alone(
    fake_bridge: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The second caller has left before its turn; the run that holds the generator meanwhile is not its own."""
    engine = oxidant.RustGenaiEngine(fake_bridge)
    generator = engine._generator  # noqa: SLF001 -- the fake whose first pull blocks here
    pulling = threading.Event()

    def pull() -> tuple[str, dict[str, Any] | None]:
        if not pulling.is_set():
            pulling.set()
            # Long enough for a cancel to cross; the right order lets none come.
            generator.cancelled.wait(timeout=0.5)
        return FakeGenerator.pull(generator)

    monkeypatch.setattr(generator, "pull", pull)
    ends: dict[str, str] = {}

    def run(name: str, cancel: threading.Event | None = None) -> None:
        turn = [{"role": "user", "content": "hi"}]
        ends[name] = engine.generate(turn, cancel=cancel).finish_reason

    first = threading.Thread(target=run, args=("first",))
    first.start()
    assert pulling.wait(timeout=10)
    left = threading.Event()
    left.set()
    run("second", left)
    first.join(timeout=10)
    assert ends == {"first": "stop", "second": "cancelled"}


@pytest.mark.usefixtures("fake_bridge")
def test_a_server_answers_through_the_bridge_and_counts_its_own_tokens() -> None:
    """An empty model or key is none, and without token ids the server's count is the result's."""
    engine = oxidant.RustEndpoint("http://here", "", "")
    assert engine._generator.source == ("http://here", None, None)  # noqa: SLF001
    pieces: list[str] = []
    result = engine.generate([{"role": "user", "content": "hi"}], None, pieces.append)
    assert pieces == ["Two ", "cats."]
    assert (result.text, result.thinking) == ("Two cats.", "Hm.")
    assert (result.completion_tokens, result.prompt_tokens) == (4, 7)


@pytest.mark.usefixtures("fake_bridge")
def test_the_agent_thinks_first_and_reaches_the_callers_tools() -> None:
    """Qwen3 0.6B called no tool without its thinking and made the answer up."""
    tools = SimpleNamespace(
        offered=lambda: [("look", "Looks.", "{}", False)],
        answer=lambda name, arguments: name + arguments,
    )
    engine = oxidant.RustEndpoint("http://here")
    told: list[str] = []
    control = object()
    engine.run_agent([{"role": "user", "content": "hi"}], tools, told.append, control)
    ran = engine._generator.ran  # noqa: SLF001
    assert told == ["look{}"]
    assert (ran["enable_thinking"], ran["control"]) == (True, control)
    assert ran["tools"] == [("look", "Looks.", "{}", False)]


def test_a_bridge_failure_is_a_genai_error_of_its_kind(fake_bridge: Path) -> None:
    """The kind survives, so the server maps it to the same HTTP status."""
    with pytest.raises(GenaiError) as raised:
        oxidant.RustGenaiEngine(fake_bridge, "migraphx")
    assert raised.value.kind == "provider_unavailable"


def test_a_bad_request_is_refused_before_the_bridge(fake_bridge: Path) -> None:
    """check_request runs first: an unknown role never reaches Rust."""
    engine = oxidant.RustGenaiEngine(fake_bridge)
    with pytest.raises(GenaiError):
        engine.generate([{"role": "robot", "content": "hi"}])
    assert engine._generator.started == {}  # noqa: SLF001


@pytest.mark.parametrize(
    ("content", "options"),
    [
        ("hi", GenerationOptions(max_new_tokens=2**32)),
        ("hi", GenerationOptions(temperature=0.7, top_k=-1)),
        ("\ud800", GenerationOptions()),
        ("hi", GenerationOptions(stop=("\ud800",))),
    ],
    ids=["budget", "top_k", "message", "stop"],
)
def test_what_the_bridge_cannot_convert_is_an_invalid_option(
    fake_bridge: Path, content: str, options: GenerationOptions
) -> None:
    """PyO3 raises OverflowError or UnicodeEncodeError there, and callers of an engine catch only GenaiError."""
    with pytest.raises(GenaiError) as raised:
        oxidant.RustGenaiEngine(fake_bridge).generate(
            [{"role": "user", "content": content}], options
        )
    assert raised.value.kind == "invalid_options"


@pytest.fixture
def failed_kind(
    fake_bridge: Path, monkeypatch: pytest.MonkeyPatch
) -> Callable[[str], str]:
    """The kind of a run that OxidANT calls generation_failed, by GenAI's own words."""

    def kind(words: str) -> str:
        engine = oxidant.RustGenaiEngine(fake_bridge)

        def refuse(*_args: object, **_options: object) -> None:
            name = "generation_failed"
            raise FakeTextFailureError(name, "generation failed", words)

        monkeypatch.setattr(engine._generator, "start", refuse)  # noqa: SLF001
        with pytest.raises(GenaiError) as raised:
            engine.generate([{"role": "user", "content": "hi"}])
        return raised.value.kind

    return kind


def test_a_generator_genai_does_not_create_is_the_kind_python_gives_it(
    failed_kind: Callable[[str], str], generator_words: tuple[str, str]
) -> None:
    """A refused value is a 400 though OxidANT names no difference; out of memory and a lost device stay a 500."""
    words, kind = generator_words
    assert failed_kind(f"generator: {words}") == kind


@pytest.mark.parametrize(
    "words",
    ["next token: top_k must be 0 or greater", ""],
    ids=["decoding", "no_words"],
)
def test_a_failure_of_a_later_step_is_never_the_requests_fault(
    failed_kind: Callable[[str], str], words: str
) -> None:
    """Only creating the generator refuses a value, so another step's words do not count."""
    assert failed_kind(words) == "generation_failed"


@pytest.mark.parametrize(
    ("temperature", "top_k", "crossed"), [(0.0, -1, None), (0.7, 7, 7)]
)
def test_only_a_sampled_run_hands_top_k_over(
    fake_bridge: Path, temperature: float, top_k: int, crossed: int | None
) -> None:
    """Greedy decoding ignores top_k, so a client's -1 for "off" must not refuse the request."""
    engine = oxidant.RustGenaiEngine(fake_bridge)
    options = GenerationOptions(temperature=temperature, top_k=top_k)
    result = engine.generate([{"role": "user", "content": "hi"}], options)
    assert result.text == "Two cats."
    assert engine._generator.started["top_k"] == crossed  # noqa: SLF001


def test_a_build_without_the_bridge_is_the_contracts_library_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The commands print a GenaiError and exit 2; a ModuleNotFoundError would be their traceback."""
    monkeypatch.setattr(engines, "bridge_built", lambda: False)
    with pytest.raises(GenaiError, match="pass --engine python") as raised:
        oxidant.RustGenaiEngine(tmp_path)
    assert raised.value.kind == "library_unavailable"


def test_auto_runs_rust_where_the_bridge_is_built_and_names_the_python_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`auto` is oxidant with the bridge and python with the reason without it; a named engine stays named."""
    monkeypatch.setattr(engines, "bridge_built", lambda: True)
    assert engines.resolve_engine("auto") == ("oxidant", None)
    assert oxidant.available()
    monkeypatch.setattr(engines, "bridge_built", lambda: False)
    assert engines.resolve_engine("auto") == ("python", engines.NO_BRIDGE)
    assert engines.resolve_engine("oxidant") == ("oxidant", None)
    assert engines.resolve_engine("python") == ("python", None)


@pytest.mark.parametrize(
    ("layout", "platform", "built", "faulty"),
    [
        ("package", "win-amd64", False, True),
        ("package", "linux-x86_64", False, True),
        ("package", "win-arm64", False, False),
        ("package", "win-amd64", True, False),
        ("checkout", "win-amd64", False, False),
    ],
    ids=["windows_x64", "linux", "windows_arm64", "with_the_module", "checkout"],
)
def test_only_a_package_must_carry_the_module(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    layout: str,
    platform: str,
    built: bool,  # noqa: FBT001
    faulty: bool,  # noqa: FBT001
) -> None:
    """A package without it fails whichever engine is named; only the arm64 cross package is built that way."""
    data_dir = json.loads(
        (Path(__file__).parents[2] / "packaging/app.json").read_text(encoding="utf-8")
    )["data_dir"]
    if layout == "package":
        (tmp_path / data_dir).mkdir(parents=True)
    monkeypatch.setattr(sys, "prefix", str(tmp_path / "runtime"))
    monkeypatch.setattr(sysconfig, "get_platform", lambda: platform)
    monkeypatch.setattr(engines, "bridge_built", lambda: built)
    monkeypatch.setattr(engines, "notices_beside_bridge", lambda: True)
    assert (engines.package_fault() is not None) is faulty


@pytest.mark.parametrize(
    ("manifest", "text", "staged"),
    [
        ('{"packages": [{"files": [{"path": "tract/LICENSE"}]}]}', True, True),
        ('{"packages": [{"files": [{"path": "tract/LICENSE"}]}]}', False, False),
        ('{"packages": []}', True, False),
        ("{}", True, False),
        (None, True, False),
    ],
    ids=["staged", "no_text", "no_crate", "no_list", "no_manifest"],
)
def test_a_package_with_the_module_must_carry_its_crate_notices(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    manifest: str | None,
    text: bool,  # noqa: FBT001
    staged: bool,  # noqa: FBT001
) -> None:
    """The self-test fails for a module without its manifest, or without a text that the manifest names."""
    module = tmp_path / "_oxidant.pyd"
    notices = tmp_path / "_oxidant_licenses"
    (notices / "tract").mkdir(parents=True)
    if manifest is not None:
        (notices / "manifest.json").write_text(manifest)
    if text:
        (notices / "tract/LICENSE").write_text("MIT")
    spec = importlib.machinery.ModuleSpec(
        "orchestrant._oxidant", None, origin=str(module)
    )
    monkeypatch.setattr(importlib.util, "find_spec", lambda _name: spec)
    monkeypatch.setattr(engines, "packaged_data_dir", lambda: tmp_path)
    expected = None if staged else engines.NO_NOTICES_IN_PACKAGE
    assert engines.package_fault() == expected


@pytest.mark.parametrize(
    ("named", "kind", "runs"),
    [
        ("auto", "library_unavailable", True),
        ("oxidant", "library_unavailable", False),
        ("auto", "model_load_failed", False),
    ],
    ids=["auto", "named", "another_failure"],
)
def test_only_auto_goes_on_without_the_chains_genai(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    named: str,
    kind: str,
    runs: bool,  # noqa: FBT001
) -> None:
    """A wheel carries the bridge but no GenAI, and Rust refuses the one PyPI installs beside it."""

    def refuse(*_args: object) -> None:
        said = "not the chain's GenAI"
        raise GenaiError(said, kind=kind)

    monkeypatch.setattr(engines, "bridge_built", lambda: True)
    monkeypatch.setattr(oxidant, "RustGenaiEngine", refuse)
    monkeypatch.setattr(engine_module, "GenaiEngine", lambda *args: args)
    if runs:
        opened = engines.open_text_engine("serve", named, tmp_path, "cpu")
        assert opened == (tmp_path, "cpu")
        assert "serve: not the chain's GenAI, so " in capsys.readouterr().err
        return
    with pytest.raises(GenaiError) as raised:
        engines.open_text_engine("serve", named, tmp_path, "cpu")
    assert raised.value.kind == kind


def test_a_rust_only_device_without_the_bridge_names_why(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """`--device tract` on a build without the bridge is refused with the build's reason, not a bare engine name."""
    cli = pytest.importorskip("orchestrant.yolo.cli")
    monkeypatch.setattr(engines, "bridge_built", lambda: False)
    with pytest.raises(SystemExit):
        cli.parse_args(["--model", __file__, "--device", "tract"])
    assert engines.NO_BRIDGE in capsys.readouterr().err
    args = cli.parse_args(["--model", __file__, "--device", "cpu"])
    assert (args.engine, args.engine_fallback) == ("python", engines.NO_BRIDGE)


def test_choosing_the_engine_imports_neither_engine() -> None:
    """The CLI's choice loads no numpy-backed module: suites that fake numpy import the CLI (test_ort_profile)."""
    code = (
        "import sys; import orchestrant.yolo.cli; "
        "bad = [m for m in ('orchestrant.oxidant', 'orchestrant.yolo.core.constants') if m in sys.modules]; "
        "sys.exit(len(bad))"
    )
    done = subprocess.run([sys.executable, "-c", code], check=False)  # nosec B603  # noqa: S603 -- this interpreter, argv built here
    assert done.returncode == 0


def test_the_bridge_offers_auto_first_and_tract_last(bridge: Any) -> None:  # noqa: ANN401
    """OmniAccelerANT's device set, this platform's share of it."""
    names = bridge.devices()
    assert names[0] == "auto"
    assert names[-1] == "tract"
    assert oxidant.devices() == list(names)


def test_the_bridge_refuses_an_unknown_device(bridge: Any) -> None:  # noqa: ANN401
    """A typo is an error naming the devices, never a silent CPU run."""
    with pytest.raises(RuntimeError, match="unknown device 'npu'"):
        bridge.Detector("unused.onnx", "npu")
