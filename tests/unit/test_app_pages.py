"""The pages beside the live camera: what each shows of its state, built without a Flet client."""

from __future__ import annotations

import ast
import asyncio
import dataclasses
import json
import threading
import types
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import pytest


pytest.importorskip("flet", reason="the frontend extra")
pytest.importorskip("cv2", reason="OpenCV has no free-threaded wheel")

import flet

from orchestrant import oxidant
from orchestrant.genai.assistant import Settings
from orchestrant.genai.engine import GenaiError
from orchestrant.genai.models import Download, ModelProblem
from orchestrant.pipeline.board import BoardState
from orchestrant.pipeline.changes import Changes
from orchestrant.pipeline.ui import anthology, app_view, pages, words


if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

SMALL, TOOLS = "smollm2_135m_instruct-cpu", "qwen3_0_6b-cpu"
CATS = [[1.0, 2.0, 30.0, 40.0, "cat", 0.93], [5.0, 6.0, 70.0, 80.0, "dog", 0.5]]
PHOTO = types.SimpleNamespace(
    jpeg=b"jpeg", size=(640, 480), boxes=CATS, milliseconds=1234.0
)


class _Models:
    """The language models; the test decides what is here."""

    def __init__(self, *installed: str, runs_here: bool | None = True) -> None:
        self.changes = Changes()
        self.names = (SMALL, TOOLS)
        self.installed = dict.fromkeys(installed)
        self.sizes = {SMALL: 70_149_824}
        self.download: Download | None = None
        self.problem: ModelProblem | None = None
        self.runs_here = runs_here
        self.asked: list[str] = []

    def load(self) -> None:
        self.asked.append("load")

    def fetch(self, name: str) -> None:
        self.asked.append(f"fetch {name}")

    def cancel(self) -> None:
        self.asked.append("cancel")

    def first_of(self, names: tuple[str, ...]) -> str | None:
        return next((name for name in names if name in self.installed), None)


class _Board:
    """The board's link; the test decides its state."""

    def __init__(self) -> None:
        self.changes = Changes()
        self.available = True
        self.ports: list[dict[str, Any]] = []
        self.chosen: str | None = None
        self.state = BoardState()
        self.error: str | None = None
        self.busy = self.open = False
        self.told: list[tuple[Any, ...]] = []

    def __getattr__(self, name: str) -> Callable[..., None]:
        """Every command is only noted."""
        if name.startswith("_"):
            raise AttributeError(name)
        return lambda *values: self.told.append((name, *values))


@pytest.fixture(autouse=True)
def bridge(monkeypatch: pytest.MonkeyPatch) -> None:
    """A bridge that knows its providers."""
    native = types.SimpleNamespace(
        genai_providers=lambda: ["cpu", "cuda", "dml"], __version__="9.9.9"
    )
    monkeypatch.setattr(oxidant, "available", lambda: True)
    monkeypatch.setattr(oxidant, "load", lambda: native)


def parts(models: _Models | None = None, **changed: Any) -> pages.Parts:  # noqa: ANN401
    """Everything behind the pages, faked."""
    engines = types.SimpleNamespace(models=models or _Models())
    given: dict[str, Any] = {
        "look": lambda _picture: PHOTO,
        "conf": 0.4,
        "tools": None,
        "board": _Board(),
        "engines": engines,
    }
    return pages.Parts(**given | changed)


def window(
    language: str = "en",
    **given: Any,  # noqa: ANN401
) -> app_view.AppView:
    """The app in `language` with every page."""
    return app_view.AppView(flet.Text("live"), language=language, parts=parts(**given))


def everything(control: Any) -> Iterator[Any]:  # noqa: ANN401
    """`control` and every control below it."""
    if control is None:
        return
    yield control
    for name in ("content", "status", "start", "label"):
        below = getattr(control, name, None)
        if isinstance(below, flet.Control):
            yield from everything(below)
    for name in ("controls", "links"):
        for below in getattr(control, name, None) or ():
            yield from everything(below)


def lines(control: Any) -> list[str]:  # noqa: ANN401
    """Every text a reader sees below `control`."""
    said: list[str] = []
    for each in everything(control):
        for name in ("value", "text", "title", "content"):
            text = getattr(each, name, None)
            if isinstance(text, str) and each.visible is not False:
                said.append(text)
        said += [] if each.visible is False else getattr(each, "lines", None) or []
    return said


def press(control: Any, label: str) -> None:  # noqa: ANN401
    """Press the button or chip `label` below `control`."""
    for each in everything(control):
        if getattr(each, "on_click", None) and label in lines(each):
            assert not each.disabled, f"{label} is disabled"
            each.on_click(types.SimpleNamespace(control=each))
            return
    pytest.fail(f"no {label!r} among {lines(control)}")


def content(app: app_view.AppView) -> Any:  # noqa: ANN401 -- its controls are of every kind
    """The open page."""
    shown = app.shell.content
    assert isinstance(shown, anthology.PageColumn)
    return shown


def test_the_rail_has_omniaccelerants_pages_in_its_order() -> None:
    """A window without anything behind the pages offers only what works there."""
    names = [page.label for page in window("de").shell.destinations]
    german = "Kamera Assistent Geräte Profiling Über mich"  # codespell:ignore
    assert " ".join(names) == german
    alone = app_view.AppView(flet.Text("live"), language="en")
    assert [page.label for page in alone.shell.destinations] == [
        "Camera",
        "Profiling",
        "About me",
    ]
    assert content(alone).controls[0].modes == []


def test_the_camera_switches_between_live_and_a_photo() -> None:
    """The choice stays while the reader looks at another page."""
    app = window()
    header = content(app).controls[0]
    assert [mode.label for mode in header.modes] == ["Live", "Photo"]
    header.selected_index = 1
    header.on_change(types.SimpleNamespace(control=header))
    assert content(app).controls[2].pick_label == "Pick an image"
    app.shell.selected_index = 3
    app.open()
    app.shell.selected_index = 0
    app.open()
    content(app).controls[2].on_camera(None)
    assert app.camera_mode == app_view.LIVE
    assert "live" in lines(content(app))


def wait_for_work() -> None:
    """Until the page's thread has ended."""
    for thread in threading.enumerate():
        if thread.name == "page-work":
            thread.join(5)


def test_a_photo_shows_what_was_found_and_how_long_it_took() -> None:
    """In the reader's own numbers; the client draws the boxes and names each find."""
    app = window("de")
    app.camera_mode = app_view.PHOTO
    app.open()
    page = app.photo
    assert page is not None
    assert page.stage.image is None
    page.stage.on_example(None)
    assert page.stage.busy
    assert page.stage.pick_label == "Erkennung läuft …"
    assert page.stage.pending == pages.example_picture()
    wait_for_work()
    page.refresh()
    stage = content(app).controls[2]
    assert (stage.image, stage.size, stage.boxes) == (b"jpeg", [640, 480], CATS)
    assert (stage.line, stage.busy, stage.pending) == (
        "2 gefunden in 1,2 s",
        False,
        None,
    )


def test_an_empty_or_a_failed_photo_says_so() -> None:
    """A failure keeps the last picture; the threshold tells why something may be missing."""
    given = [types.SimpleNamespace(jpeg=b"", size=(4, 4), boxes=[], milliseconds=80.0)]

    def look(_picture: bytes) -> Any:  # noqa: ANN401
        if not given:
            msg = "no picture"
            raise ValueError(msg)
        return given.pop()

    page = window(look=look).photo
    assert page is not None
    page.detect(b"first")
    wait_for_work()
    page.refresh()
    assert (page.stage.line, page.notice.visible) == (
        "Nothing found at 0.40 or more.",
        False,
    )
    page.detect(b"second")
    wait_for_work()
    page.refresh()
    assert page.notice.visible
    assert page.notice.lines == ["Detection failed: no picture"]
    assert page.stage.line == "Nothing found at 0.40 or more."


def test_the_example_picture_ships_with_the_package() -> None:
    """A JPEG, read from the package's own files."""
    assert pages.example_picture()[:2] == b"\xff\xd8"


def test_the_devices_page_follows_the_link() -> None:
    """The first showing lists the ports; the panel hears every word of the board and hands every wish on."""
    app = window("de")
    app.show("Devices")
    page = app.devices
    assert page is not None
    board = cast("_Board", page.board)
    panel = content(app).controls[1]
    assert board.told == [("refresh",)]
    assert (panel.ports, panel.connected, panel.unavailable) == ([], False, None)

    board.ports = [{"path": "/dev/ttyACM0", "product": "JTAG", "espressif": True}]
    board.chosen, board.error = "/dev/ttyACM0", "permission denied"
    board.state = BoardState(
        connected=True, firmware="1.4.0", uptime_ms=3_724_000, camera=(2, 873), pong=3
    )
    page.refresh()
    assert panel.ports == board.ports
    assert (panel.chosen, panel.error) == ("/dev/ttyACM0", "permission denied")
    assert (panel.connected, panel.firmware, panel.mac) == (True, "1.4.0", None)
    assert (panel.uptime_ms, panel.camera, panel.pong) == (3_724_000, [2, 873], 3)

    for wish, data in (
        ("choose", "/dev/ttyUSB0"),
        ("rescan", None),
        ("connect", None),
        ("ping", None),
        ("led", [0, 0, 255, 500]),
        ("disconnect", None),
    ):
        getattr(panel, f"on_{wish}")(types.SimpleNamespace(data=data))
    assert board.told[1:] == [
        ("choose", "/dev/ttyUSB0"),
        ("refresh",),
        ("connect",),
        ("ping",),
        ("led", 0, 0, 255, 500),
        ("disconnect",),
    ]


def test_the_panel_has_a_field_for_everything_the_board_says() -> None:
    """A new field of the link would be set on the control and never reach the client."""
    told = {field.name for field in dataclasses.fields(BoardState)}
    assert told <= {field.name for field in dataclasses.fields(anthology.BoardPanel)}


def test_a_missing_bridge_is_told() -> None:
    """Without it there is nothing to press."""
    app = window("fr")
    app.show("Devices")
    page = app.devices
    assert page is not None
    cast("_Board", page.board).available = False
    page.refresh()
    assert page.panel.unavailable == (
        "Cette installation n'a pas de liaison avec la carte : "
        "il lui manque le pont d'OxidANT."  # codespell:ignore
    )


def test_the_assistant_starts_with_the_models_and_then_the_examples() -> None:
    """Nobody answers before a model is here, so the examples wait for one."""
    models = _Models()
    app = window("de", engines=types.SimpleNamespace(models=models))
    app.show("Assistant")
    page = app.assistant
    assert page is not None
    assert page.panel.closed == "Erst ein Modell herunterladen"  # codespell:ignore
    said = lines(content(app))
    assert f"{SMALL}: 70 MB" in said
    assert f"{TOOLS}: Größe noch unbekannt" in said
    assert "Zum Ausprobieren:" not in said
    press(content(app), "Herunterladen")
    assert models.asked == ["load", f"fetch {SMALL}"]

    models.download = Download(SMALL, 35_000_000, 70_000_000)
    page.refresh()
    assert page.list.bar.value == pytest.approx(0.5)
    assert "Laden und prüfen: 35 von 70 MB" in lines(content(app))
    press(content(app), "Download abbrechen")
    assert models.asked[-1] == "cancel"

    models.download = None
    models.problem = ModelProblem("hash_mismatch", "abc")
    page.refresh()
    assert words.OWN[words.DOWNLOAD_PROBLEMS["hash_mismatch"]][0] in lines(content(app))

    models.problem = None
    models.installed[SMALL] = None
    page.refresh()
    said = lines(content(app))
    assert page.panel.closed is None
    assert {"In Verwendung", "Zum Ausprobieren:"} <= set(said)
    assert page.who.value == f"genai on cpu · {SMALL}"


def test_a_message_goes_to_the_chat_and_the_models_move_into_the_settings() -> None:
    """The conversation takes the card; what stood there is still at hand below it."""
    app = window(engines=types.SimpleNamespace(models=_Models(SMALL)))
    app.show("Assistant")
    page = app.assistant
    assert page is not None
    sent: list[tuple[str, Settings]] = []
    said: list[dict[str, Any]] = []

    def send(text: str, settings: Settings) -> None:
        sent.append((text, settings))
        said.append({"role": "user", "text": text})

    page.chat.send = send  # ty: ignore[invalid-assignment]
    page.chat.shown = lambda: list(said)  # ty: ignore[invalid-assignment]
    panel: Any = page.panel
    panel.on_send(types.SimpleNamespace(data="hello"))
    assert sent == [("hello", Settings(model=SMALL))]
    assert panel.messages == said
    assert page.panel.start is None
    assert page.list.control in page.tile.controls
    assert page.again.visible
    page.chat.failure = GenaiError("io: refused", kind="context_length_exceeded")
    page.refresh()
    assert page.notice.lines == [words.RUN_PROBLEMS["context_length_exceeded"]]
    assert page.notice.detail == "io: refused"


def test_the_agent_says_who_answers_and_hands_on_every_decision() -> None:
    """A model without tools never answers it: the page names the server instead."""
    models = _Models(SMALL)
    app = window(engines=types.SimpleNamespace(models=models))
    app.show("Assistant")
    page = app.assistant
    assert page is not None
    header = content(app).controls[0]
    header.selected_index = 1
    header.on_change(types.SimpleNamespace(control=header))
    panel = page.panel
    assert isinstance(panel, anthology.AgentPanel)
    server = "the endpoint http://127.0.0.1:18200 (smollm2_135m_instruct-cpu)"
    assert f"Answers come from {server}." in lines(panel)
    models.installed[TOOLS] = None
    page.refresh()
    assert f"Answers come from {TOOLS} on this device." in lines(panel)

    heard: list[tuple[str, str]] = []
    for name in ("approve", "deny"):
        setattr(page.agent, name, lambda call, name=name: heard.append((name, call)))
        getattr(panel, f"on_{name}")(types.SimpleNamespace(data="call-1"))
    assert heard == [("approve", "call-1"), ("deny", "call-1")]
    page.agent.run, page.agent.question = 4, "Is it on?"
    page.agent.shown = lambda: ["{}"]  # ty: ignore[invalid-assignment]
    page.refresh()
    assert (panel.run, panel.question, panel.events) == (4, "Is it on?", ["{}"])


def field(app: app_view.AppView, label: str) -> Any:  # noqa: ANN401
    """The settings' field `label`."""
    page = app.assistant
    assert page is not None
    for each in everything(page.form):
        if getattr(each, "label", None) == label:
            return each
    return pytest.fail(f"no field {label!r}")


def typed(app: app_view.AppView, label: str, text: str) -> None:
    """Type `text` into the settings' field `label`."""
    control = field(app, label)
    control.value = text
    control.on_change(types.SimpleNamespace(control=control))


def test_the_settings_keep_the_last_valid_number_and_are_written(
    tmp_path: Path,
) -> None:
    """What is half typed changes nothing; the API key never reaches the file."""
    path = tmp_path / "assistant.json"
    Settings(source="endpoint").write(path)
    models = types.SimpleNamespace(models=_Models(SMALL))
    app = window(engines=models, settings=path)
    app.show("Assistant")
    page = app.assistant
    assert page is not None
    for text in ("64", "", "0", "many"):
        typed(app, "Maximum new tokens", text)
    typed(app, "Seed (empty: a fresh answer each time)", "7")
    typed(app, "Top-k (0 keeps every token)", "0")
    typed(app, "Stop strings, one per line", "END\n\nSTOP")
    typed(app, "Base URL (without /v1)", " http://there ")
    typed(app, "API key", "secret")
    now = page.settings
    assert (now.max_new_tokens, now.seed, now.top_k) == (64, 7, 0)
    assert (now.stop, now.base_url, now.api_key) == (
        ("END", "STOP"),
        "http://there",
        "secret",
    )
    page.chat.send = lambda _text, _settings: None  # ty: ignore[invalid-assignment]
    page.send("hello")
    kept = json.loads(path.read_text(encoding="utf-8"))
    assert kept["base_url"] == "http://there"
    assert "secret" not in path.read_text(encoding="utf-8")


def test_a_visitor_from_elsewhere_cannot_name_a_server() -> None:
    """The monitor's machine would ask it, from inside its own network."""
    models = types.SimpleNamespace(models=_Models(runs_here=False))
    app = window(engines=models, endpoint=False)
    app.show("Assistant")
    page = app.assistant
    assert page is not None
    kinds = [type(each) for each in everything(page.form)]
    assert flet.SegmentedButton not in kinds
    assert page.panel.closed is not None
    header = content(app).controls[0]
    header.selected_index = 1
    header.on_change(types.SimpleNamespace(control=header))
    assert page.panel.closed == "Download a model first"


def test_the_owners_page_reads_the_profile_of_the_family(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """In the window's language; a wheel without the profile still names its versions."""
    (tmp_path / "skills").mkdir()
    (tmp_path / "profile.json").write_text('{"name": "J"}', encoding="utf-8")
    (tmp_path / "skills" / "de.json").write_text('{"de": 1}', encoding="utf-8")
    (tmp_path / "photo.jpg").write_bytes(b"photo")
    monkeypatch.setattr(pages, "profile_dir", lambda: tmp_path)
    app = window("de")
    app.show("About me")
    about = content(app).controls[1]
    assert (about.profile, about.skills) == ('{"name": "J"}', '{"de": 1}')
    assert about.photo == b"photo"
    assert ["OxidANT", "9.9.9"] in about.controls[0].figures
    monkeypatch.setattr(pages, "profile_dir", lambda: None)
    app.show("About me")
    missing = "The owner's profile is not part of this install."
    assert words.OWN[missing][0] in lines(content(app))


def test_many_changes_are_one_redraw_and_a_closed_window_draws_no_more() -> None:
    """A model tells dozens of pieces a second; a closed tab must not keep its listeners."""
    loop = asyncio.new_event_loop()
    board = _Board()
    app = window(board=board)
    app.show("Devices")
    drawn: list[str] = []
    app.attach(loop, lambda: drawn.append("update"))
    assert app.devices is not None
    app.devices.refresh = lambda: drawn.append("refresh")  # ty: ignore[invalid-assignment]
    for _ in range(50):
        board.changes.tell()
    loop.run_until_complete(asyncio.sleep(0.05))
    assert drawn == ["refresh", "update"]
    board.changes.tell()
    loop.run_until_complete(asyncio.sleep(0.02))
    assert drawn == ["refresh", "update"]
    loop.run_until_complete(asyncio.sleep(app_view.REDRAW_INTERVAL_S))
    assert drawn == ["refresh", "update"] * 2
    app.close()
    board.changes.tell()
    loop.run_until_complete(asyncio.sleep(0.02))
    assert drawn == ["refresh", "update"] * 2
    loop.close()


def _sentences() -> set[str]:
    """Every English sentence the window's code hands to `word`, and those it takes from a table."""
    folder = Path(pages.__file__).parent
    found = {*words.DOWNLOAD_PROBLEMS.values(), *words.RUN_PROBLEMS.values()}
    found |= set(app_view.STAGES.values())
    for name in ("app_view", "pages", "assistant_page"):
        tree = ast.parse((folder / f"{name}.py").read_text(encoding="utf-8"))
        for call in ast.walk(tree):
            if isinstance(call, ast.Call) and call.args:
                called = getattr(call.func, "attr", getattr(call.func, "id", None))
                if called == "word":
                    found |= {
                        part.value
                        for part in ast.walk(call.args[0])
                        if isinstance(part, ast.Constant)
                        and isinstance(part.value, str)
                    }
    return found


@pytest.mark.parametrize("language", ["de", "fr"])
def test_every_sentence_is_translated_and_keeps_its_figures(language: str) -> None:
    """A sentence reworded in ANThology would show English here; its own ones must not repeat a shared one."""
    shared = words.shared(language)
    assert len(shared) > 150
    own = {english: said[language == "fr"] for english, said in words.OWN.items()}
    assert not own.keys() & shared.keys()
    known = own | shared
    # Names and units that read the same everywhere.
    assert _sentences() - known.keys() <= {"Agent", "Ping", "Firmware", "MAC"}
    for english, said in own.items():
        assert english.count("{") == said.count("{"), english
    assert words.word("Assistant", language) == words.word("Assistant", language)
    assert words.problem(words.RUN_PROBLEMS, "never heard of").startswith("The model")


def test_an_install_without_the_catalogues_speaks_english(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A wheel has no ANThology; its own sentences still are German."""
    monkeypatch.setattr(words, "l10n_dir", lambda: None)
    words.shared.cache_clear()
    try:
        assert words.word("Devices", "de") == "Devices"
        assert words.word("Load", "de") == "Auslastung"
        assert words.word("Devices", "en") == "Devices"
    finally:
        words.shared.cache_clear()
