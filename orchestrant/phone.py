"""OrchestrANT on Android: the window's photo page, assistant and owner's page over OxidANT alone, without OpenCV."""

from __future__ import annotations

import time
from functools import cache
from typing import TYPE_CHECKING

import flet
from loguru import logger

from orchestrant import oxidant
from orchestrant.genai.assistant import Engines
from orchestrant.genai.models import TextModels
from orchestrant.paths import default_model_path, user_data_dir
from orchestrant.pipeline.board import BoardLink
from orchestrant.pipeline.ui import theme
from orchestrant.pipeline.ui.app_view import AppView
from orchestrant.pipeline.ui.pages import Parts
from orchestrant.pipeline.ui.viewmodel import NAME
from orchestrant.yolo.memory import Memory, Seen


if TYPE_CHECKING:
    from orchestrant.yolo.memory import Look

# What the monitor starts with too.
CONF = 0.25


def looks_with(detector: oxidant.RustDetector) -> Look:
    """The photo page's look at a picture, which OxidANT reads as well."""

    def look(picture: bytes, conf: float) -> Seen:
        pixels, width, height = oxidant.load().read_picture(picture)
        started = time.perf_counter()
        found = detector.detect_rgba(pixels, (width, height), conf)
        milliseconds = (time.perf_counter() - started) * 1000
        return Seen(picture, (width, height), found, milliseconds)

    return look


@cache
def parts() -> Parts:
    """What stands behind the pages, made once: Android may open the window again in the same process."""
    detector = oxidant.RustDetector.open(default_model_path())
    logger.info("The detector: {}", detector.describe())
    board = BoardLink()
    # The bridge has no serial ports on Android.
    board.available = False
    memory = Memory(detector, CONF, board, looks_with(detector))
    return Parts(
        look=memory.look,
        conf=CONF,
        tools=memory,
        board=board,
        engines=Engines(TextModels()),
        settings=user_data_dir() / "assistant.json",
    )


def main(page: flet.Page) -> None:
    """Show the app; the model loads while a ring turns."""
    page.title = NAME
    page.padding = 0
    theme.dress(page)
    page.add(
        flet.Container(
            flet.ProgressRing(), alignment=flet.Alignment.CENTER, expand=True
        )
    )

    def start() -> None:
        behind = parts()
        page.loop.call_soon_threadsafe(open_window, behind)

    def open_window(behind: Parts) -> None:
        view = AppView(flet.Container(), parts=behind, live=False)
        view.attach(page.loop, page.update)
        page.on_close = lambda _event: view.close()
        page.controls = [view.shell]
        page.update()

    page.run_thread(start)
