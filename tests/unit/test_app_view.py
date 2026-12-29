"""The app's pages as ANThology draws them, built and filled without a Flet client."""

from __future__ import annotations

import dataclasses
import types
from typing import TYPE_CHECKING, Any, cast

import numpy as np
import pytest


pytest.importorskip("cv2", reason="OpenCV has no free-threaded wheel")
pytest.importorskip("flet", reason="the frontend extra")

import flet

from orchestrant.pipeline.metrics.performance import STAGES
from orchestrant.pipeline.ui import anthology, app_view, flet_viewer as fv
from orchestrant.pipeline.ui.viewmodel import ViewLabels


if TYPE_CHECKING:
    from pathlib import Path

LABELS = {
    "camera_fps": "Camera Input: 30.0 FPS",
    "inference_ms": "Inference Latency: 42.5 ms/frame",
    "detections": "Detections: 2",
    "sys_cpu": "System CPU: 48.1%",
    "resolution": "Resolution: 640x480",
}


def snapshot(**changed: str) -> fv.Snapshot:
    """Two readings, a second apart, and the labels of the second."""
    names = [name for _, series, _, _ in fv.TRENDS for name in series]
    labels = dict.fromkeys(ViewLabels.__dataclass_fields__, "") | LABELS | changed
    return fv.Snapshot(
        np.zeros((4, 4, 3), dtype=np.uint8),
        ViewLabels(**labels),
        "line 1",
        {name: [0.0, 42.5] for name in names},
        [100.0, 101.0],
        [[0.0, 1.0, 2.0, 3.0, "cat", 0.9]],
        {"capture_wait": (30.0, 33.0), "inference": (10.0, 12.5)},
    )


def view(language: str = "de") -> app_view.AppView:
    """The app in `language`, its live picture a plain text."""
    return app_view.AppView(flet.Text("picture"), language=language)


def test_the_camera_page_says_what_was_found_in_the_readers_language() -> None:
    """German figures have a comma; the count and the time stand on the picture's card."""
    german, english = view("de"), view("en")
    for each in (german, english):
        each.fill(snapshot())
    assert german.found.text == "2 gefunden · 42,5 ms · 30,0 FPS"
    assert english.found.text == "2 found · 42.5 ms · 30.0 FPS"
    assert german.found.tone == "success"
    page = german.shell.content
    assert page.controls[0].title == "Kamera"
    assert page.controls[1].status is german.found


def test_a_picture_with_nothing_on_it_says_so() -> None:
    """Zero is no success, and a label the machine cannot fill leaves no gap."""
    app = view()
    app.fill(snapshot(detections="Detections: 0", camera_fps=""))
    assert (app.found.text, app.found.tone) == ("Nichts gefunden · 42,5 ms", "neutral")


def test_the_tiles_leave_out_what_this_machine_does_not_measure() -> None:
    """Without a GPU there is no empty tile for it."""
    app = view()
    app.fill(snapshot())
    assert app.tiles.figures == [
        ["Kamera", "30,0 FPS"],
        ["Erkennung je Bild", "42,5 ms"],
        ["Prozessor", "48,1 %"],
    ]
    assert [text.value for text in app.details.controls] == ["Auflösung: 640x480"]


def test_a_chart_starts_at_its_first_reading_and_skips_the_missing_rate() -> None:
    """The camera's first rate is always zero: it is no reading."""
    app = view("en")
    app.fill(snapshot())
    assert app.rate.series == [["Camera", [[1.0, 42.5]]]]
    assert app.time.series == [["Detection", [[0.0, 0.0], [1.0, 42.5]]]]
    assert app.time.seconds == pytest.approx(1.0)
    assert [line[0] for line in app.load.series] == [
        "System CPU",
        "System RAM",
        "GPU Load",
    ]


def test_each_step_of_a_picture_has_its_bar() -> None:
    """The median as a share of all steps, the 95th percentile behind it."""
    app = view("fr")
    app.fill(snapshot())
    assert app.steps.bars == [
        [
            "Attendre l'image suivante",
            30.0,
            "75 %",
            "Médiane: 30,00 ms\n95 %: 33,00 ms",
        ],
        ["Calcul du modèle", 10.0, "25 %", "Médiane: 10,00 ms\n95 %: 12,50 ms"],
    ]


def test_every_step_the_monitor_measures_has_a_name() -> None:
    """A new step without one would break the page."""
    assert tuple(app_view.STAGES) == STAGES


def test_the_boxes_go_over_the_live_picture_and_only_there(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The client draws them; a page that does not show the picture is sent nothing."""
    sent: list[list] = []
    monkeypatch.setattr(
        anthology.DetectionFrame, "update", lambda frame: sent.append(frame.boxes)
    )
    app = view()
    app.attach(cast("Any", object()), lambda: None)
    app.mark(snapshot())
    app.mark(snapshot())
    boxes = [[0.0, 1.0, 2.0, 3.0, "cat", 0.9]]
    assert (app.picture.size, app.picture.boxes, sent) == ([4.0, 4.0], boxes, [boxes])
    app.shell.selected_index = 1
    app.open()
    app.mark(dataclasses.replace(snapshot(), boxes=[]))
    assert (app.picture.boxes, sent) == ([], [boxes])


def test_a_new_language_keeps_the_open_page_and_its_figures() -> None:
    """Every word changes at once, without waiting for the next picture."""
    app = view("de")
    app.fill(snapshot())
    app.shell.selected_index = 1
    app.shell.on_language_change(types.SimpleNamespace(data="en"))
    assert app.shell.language == "en"
    assert [page.label for page in app.shell.destinations] == [
        "Camera",
        "Profiling",
        "About me",
    ]
    assert app.shell.content.controls[2] is app.tiles
    assert app.tiles.figures[2] == ["System CPU", "48.1 %"]


def test_the_footer_opens_a_legal_text_and_the_rail_leads_back() -> None:
    """The text is ANThology's own, named by its route."""
    app = view()
    app.shell.on_legal_page(types.SimpleNamespace(data="/imprint"))
    assert app.shell.content.controls[0].route == "/imprint"
    app.shell.on_change(None)
    assert app.shell.content.controls[0].title == "Kamera"


@pytest.mark.parametrize(
    ("data", "mode"), [(True, "LIGHT"), ("true", "LIGHT"), (False, "DARK")]
)
def test_the_brightness_button_sets_the_pages_theme(data: Any, mode: str) -> None:  # noqa: ANN401
    """A tab sends the answer as text, a window as a truth value."""
    page = types.SimpleNamespace(theme_mode=None)
    view().shell.on_brightness_change(types.SimpleNamespace(data=data, page=page))
    assert page.theme_mode is flet.ThemeMode[mode]


@pytest.mark.parametrize(
    ("name", "language"),
    [
        ("de_DE", "de"),
        ("German_Germany", "de"),
        ("fr_CA", "fr"),
        ("French_France", "fr"),
        ("en_US", "en"),
        (None, "en"),
    ],
)
def test_the_window_starts_in_the_systems_language(
    monkeypatch: pytest.MonkeyPatch, name: str | None, language: str
) -> None:
    """Windows names a language, Linux its code."""
    monkeypatch.setattr(app_view.locale, "getlocale", lambda: (name, "UTF-8"))
    assert app_view.system_language() == language


@pytest.mark.parametrize(
    ("value", "shown"),
    [("42.5 ms/frame", "42,5 ms"), ("2.9/51.0 GB (6%)", "2,9/51,0 GB"), ("9%", "9 %")],
)
def test_a_tile_shows_the_headline_of_a_label(value: str, shown: str) -> None:
    """A label carries more than a tile has room for."""
    assert app_view.figure(value, "de") == app_view.figure(value, "fr") == shown


@pytest.mark.parametrize(
    ("web", "variable", "inside"),
    [
        (False, "FLET_VIEW_PATH", "data/flutter_assets"),
        (True, "FLET_WEB_PATH", "assets"),
    ],
)
def test_only_a_client_built_with_anthology_draws_it(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    web: bool,  # noqa: FBT001
    variable: str,
    inside: str,
) -> None:
    """Flet's own client would show a red box for every control."""
    monkeypatch.setenv(variable, str(tmp_path))
    assert not anthology.client_draws_anthology(web=web)
    (tmp_path / inside / "packages" / "anthology").mkdir(parents=True)
    assert anthology.client_draws_anthology(web=web)
    monkeypatch.delenv(variable)
    assert not anthology.client_draws_anthology(web=web)


@pytest.mark.parametrize("draws", [True, False])
def test_the_viewer_falls_back_to_the_plain_window(
    monkeypatch: pytest.MonkeyPatch,
    draws: bool,  # noqa: FBT001
) -> None:
    """Both windows take the same snapshots; only the client decides."""
    monkeypatch.setattr(anthology, "client_draws_anthology", lambda *, web: draws)  # noqa: ARG005
    page = types.SimpleNamespace(web=False, loop=None, update=lambda: None)
    session = fv._session(page)  # noqa: SLF001 -- the choice is private
    assert isinstance(session, fv._AppSession) is draws  # noqa: SLF001
    session.show(snapshot())
    assert not session.closed.is_set()
    assert isinstance(session.layout("Monitor"), anthology.Shell) is draws
