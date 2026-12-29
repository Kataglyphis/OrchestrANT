"""The monitor as an app with OmniAccelerANT's face: ANThology's frame around its pages."""

from __future__ import annotations

import locale
import re
import threading
import time
from contextlib import suppress
from typing import TYPE_CHECKING, Any, NamedTuple

import flet
from loguru import logger

from orchestrant.pipeline.ui import anthology, words
from orchestrant.pipeline.ui.assistant_page import AssistantPage
from orchestrant.pipeline.ui.pages import AboutPage, DevicesPage, PhotoPage
from orchestrant.pipeline.ui.viewmodel import NAME


if TYPE_CHECKING:
    import asyncio
    from collections.abc import Callable

    from orchestrant.pipeline.ui.flet_viewer import Snapshot
    from orchestrant.pipeline.ui.pages import Page, Parts


DOCS_URL = "https://orchestr-ant-ion.jonasheinle.de/"
# A model tells dozens of pieces a second; each redraw sends the page's changes to the client.
REDRAW_INTERVAL_S = 0.1
LIVE, PHOTO = 0, 1
# The steps of a picture through the monitor, in their order.
STAGES = {
    "capture_wait": "Wait for the next picture",
    "preprocess": "Prepare the input",
    "inference": "Run the model",
    "decode": "Decode the output",
    "draw": "Draw into the picture",
    "present": "Hand it over to the window",
}
# The owner's profile, as the footer of the family's other apps shows it.
LINKS = {
    "GitHub": "https://www.github.com/Kataglyphis/",
    "LinkedIn": "https://www.linkedin.com/in/jonas-heinle-0b2a301a0/",
    "YouTube": "https://www.youtube.com/channel/UC3LZiH4sZzzaVBCUV8knYeg",
    "X": "https://www.twitter.com/Cataglyphis_",
    "Instagram": "https://www.instagram.com/jotrockenmitlocken",
    "Facebook": "https://www.facebook.com/jonas.heinle/",
    "PayPal": "https://www.paypal.me/JonasHeinle",
}

CAMERA_LABELS = (
    "resolution",
    "capture",
    "pipeline",
    "cpu_model",
    "ram_total",
    "gpu_model",
    "vram_total",
    "proc",
)
FIGURE_LABELS = (
    "camera_fps",
    "inference_ms",
    "budget",
    "headroom",
    "sys_cpu",
    "sys_ram",
    "gpu",
    "vram",
    "power",
    "energy",
)


def system_language() -> str:
    """German or French on such a system, else English."""
    code = (locale.getlocale()[0] or "").lower()
    if code.startswith(("de", "german")):
        return "de"
    return "fr" if code.startswith(("fr", "french")) else "en"


def pair(label: str) -> tuple[str, str]:
    """A label such as ``Camera Input: 30.0 FPS`` as its name and its value."""
    name, _, value = label.partition(": ")
    return name, value


def figure(value: str, language: str) -> str:
    """The headline part of a value: ``42.5 ms/frame`` is ``42,5 ms`` in German and French."""
    head = value.replace("/frame", "").split(" | ")[0].split(" (")[0]
    head = re.sub(r"(?<=\d)(?=[%WC]$)", " ", head)
    return re.sub(r"(?<=\d)\.(?=\d)", ",", head) if language != "en" else head


class _Place(NamedTuple):
    """A page on the rail: its English name, its icon open and closed, and its controls."""

    name: str
    icon: flet.IconData
    selected_icon: flet.IconData
    build: Callable[[], list[flet.Control]]


class AppView:
    """The controls of one window or tab, and how a snapshot fills them."""

    def __init__(
        self,
        image: flet.Control,
        *,
        language: str | None = None,
        parts: Parts | None = None,
        live: bool = True,
    ) -> None:
        """Lay the pages out around `image`, the live picture; without `parts` only those that need nothing else.

        Without `live`, as on a phone, the camera page looks at photos and no page tells of a running camera.
        """
        self.live = live
        self.language = language or system_language()
        self.found = anthology.StatusLine(icon=flet.Icons.HOURGLASS_EMPTY)
        self.details = flet.Column(spacing=4)
        self.log = flet.Text("", font_family="monospace", selectable=True)
        self.tiles = anthology.FigureTiles()
        self.rate = anthology.LineChart(unit="FPS")
        self.time = anthology.LineChart(unit="ms", cut=True)
        self.load = anthology.LineChart(unit="%")
        self.steps = anthology.ValueBars(unit="ms", sequence=True)
        self.picture = anthology.DetectionFrame(content=image)
        self._live_open = False
        self.shell = anthology.Shell(
            title=NAME,
            docs_url=DOCS_URL,
            languages=list(words.LANGUAGES),
            links=dict(LINKS),
            expand=True,
            on_change=lambda _event: self.open(),
            on_language_change=lambda event: self.speak(event.data),
            on_brightness_change=self._brightness,
            on_legal_page=lambda event: self.open(legal=event.data),
        )
        self.photo = PhotoPage(self, parts) if parts else None
        self.assistant = AssistantPage(self, parts) if parts else None
        self.devices = DevicesPage(self, parts) if parts else None
        self.about = AboutPage(self)
        self.camera_mode = LIVE if live else PHOTO
        self._shown: Page | None = None
        self._last: Snapshot | None = None
        self._lock = threading.Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._update: Callable[[], None] = lambda: None
        self._waiting = False
        self._drawn_at = float("-inf")
        self.places = self._places()
        self.speak(self.language)

    def _places(self) -> tuple[_Place, ...]:
        icons = flet.Icons
        camera = _Place(
            "Camera",
            icons.CAMERA_ENHANCE_OUTLINED,
            icons.CAMERA_ENHANCE,
            self._camera_page,
        )
        profiling = _Place(
            "Profiling", icons.SPEED_OUTLINED, icons.SPEED, self._profiling_page
        )
        about = _Place("About me", icons.PERSON_OUTLINE, icons.PERSON, self._about_page)
        if self.assistant is None:
            return camera, profiling, about
        assistant = _Place(
            "Assistant",
            icons.SMART_TOY_OUTLINED,
            icons.SMART_TOY,
            self._assistant_page,
        )
        if not self.live:
            return camera, assistant, about
        devices = _Place("Devices", icons.USB_OUTLINED, icons.USB, self._devices_page)
        return camera, assistant, devices, profiling, about

    def attach(
        self, loop: asyncio.AbstractEventLoop, update: Callable[[], None]
    ) -> None:
        """Draw on `loop` from now on, and send what changed with `update`."""
        self._loop, self._update = loop, update

    def close(self) -> None:
        """End what runs for this window only."""
        self._loop, self._update = None, lambda: None
        for page in (self.photo, self.assistant, self.devices):
            if page is not None:
                page.close()

    def redraw(self) -> None:
        """Refresh the open page soon, a few times a second at most; safe from any thread."""
        loop = self._loop
        if loop is None:
            return
        with self._lock:
            if self._waiting:
                return
            self._waiting = True
        # A loop that ended has nothing left to draw on.
        with suppress(RuntimeError):
            loop.call_soon_threadsafe(self._draw_soon, loop)

    def _draw_soon(self, loop: asyncio.AbstractEventLoop) -> None:
        rest = self._drawn_at + REDRAW_INTERVAL_S - time.monotonic()
        loop.call_later(max(rest, 0.0), self._draw)

    def _draw(self) -> None:
        # Before the refresh: what changes during it is drawn next time.
        with self._lock:
            self._waiting = False
        self._drawn_at = time.monotonic()
        try:
            if self._shown is not None:
                self._shown.refresh()
            self._update()
        except Exception as exc:  # a window closing under an update ends nothing else
            logger.warning("The page could not be redrawn: {}", exc)

    def work(self, task: Callable[[], None]) -> None:
        """Run `task` on a thread of its own, then redraw."""

        def run() -> None:
            try:
                task()
            finally:
                self.redraw()

        threading.Thread(target=run, name="page-work", daemon=True).start()

    def show(self, page: str) -> None:
        """Open a page by its English name; the camera shows its live picture where there is one."""
        self.camera_mode = LIVE if self.live else PHOTO
        names = [place.name for place in self.places]
        self.shell.selected_index = names.index(page)
        self.open()

    def word(self, english: str, **values: object) -> str:
        """The sentence in the window's language, its `{names}` filled from `values`."""
        return words.word(english, self.language, **values)

    def speak(self, language: str) -> None:
        """Name the pages in `language` and show the open one."""
        self.language = language
        word = self.word
        self.shell.language = language
        self.shell.destinations = [
            flet.NavigationRailDestination(
                icon=place.icon,
                selected_icon=place.selected_icon,
                label=word(place.name),
            )
            for place in self.places
        ]
        if self._last is None:
            self.found.text = word("Waiting for the first picture …")
        else:
            self.fill(self._last)
        self.open()

    def open(self, legal: str | None = None) -> None:
        """Show the page the rail marks, or a legal text of the footer."""
        self._shown = None
        self._live_open = False
        if legal is None:
            place = self.places[self.shell.selected_index]
            self.shell.content = anthology.PageColumn(controls=place.build())
        else:
            self.shell.content = anthology.PageColumn(
                max_width=760, controls=[anthology.LegalText(route=legal)]
            )

    def _opened(self, page: Page) -> list[flet.Control]:
        """`page`'s controls; from now on a redraw is a refresh of it."""
        controls = page.controls()
        self._shown = page
        return controls

    def _header(
        self,
        title: str,
        modes: tuple[tuple[str, flet.IconData], ...],
        mode: int,
        choose: Callable[[int], None],
    ) -> anthology.ModeHeader:
        def changed(event: Any) -> None:  # noqa: ANN401 - a flet.Event
            choose(event.control.selected_index)
            self.open()

        return anthology.ModeHeader(
            title=self.word(title),
            modes=[
                flet.NavigationRailDestination(icon=icon, label=self.word(name))
                for name, icon in modes
            ],
            selected_index=mode,
            on_change=changed,
        )

    def _choose_camera(self, mode: int) -> None:
        self.camera_mode = mode

    def _camera_page(self) -> list[flet.Control]:
        title = anthology.ModeHeader(title=self.word("Camera"))
        if self.photo is None:
            return [title, *self._live()]
        if not self.live:
            return [title, *self._opened(self.photo)]
        header = self._header(
            "Camera",
            (
                ("Live", flet.Icons.VIDEOCAM_OUTLINED),
                ("Photo", flet.Icons.IMAGE_SEARCH),
            ),
            self.camera_mode,
            self._choose_camera,
        )
        live = self.camera_mode == LIVE
        return [header, *(self._live() if live else self._opened(self.photo))]

    def _live(self) -> list[flet.Control]:
        self._live_open = True
        return [
            anthology.StageCard(content=self.picture, status=self.found),
            anthology.DetailsTile(
                title=self.word("Technical details"), controls=[self.details]
            ),
            anthology.DetailsTile(title=self.word("Log"), controls=[self.log]),
        ]

    def _assistant_page(self) -> list[flet.Control]:
        assistant = self.assistant
        if assistant is None:
            return []
        header = self._header(
            "Assistant",
            (
                ("Chat", flet.Icons.CHAT_BUBBLE_OUTLINE),
                ("Agent", flet.Icons.SMART_TOY_OUTLINED),
            ),
            assistant.mode,
            assistant.set_mode,
        )
        return [header, *self._opened(assistant)]

    def _devices_page(self) -> list[flet.Control]:
        if self.devices is None:
            return []
        header = anthology.ModeHeader(title=self.word("Devices"))
        return [header, *self._opened(self.devices)]

    def _about_page(self) -> list[flet.Control]:
        header = anthology.ModeHeader(title=self.word("About me"))
        return [header, *self.about.controls()]

    def _profiling_page(self) -> list[flet.Control]:
        return [
            anthology.ModeHeader(title=self.word("Profiling")),
            flet.Text(
                self.word(
                    "Where the time and the machine's load go, since this window opened."
                )
            ),
            self.tiles,
            anthology.TitledCard(title=self.word("Frame rate"), content=self.rate),
            anthology.TitledCard(
                title=self.word("Time per picture"), content=self.time
            ),
            anthology.TitledCard(
                title=self.word("Time per step"),
                hint=self.word(
                    "The median of the latest pictures. Each bar starts where the one above ended."
                ),
                content=self.steps,
            ),
            anthology.TitledCard(title=self.word("Load"), content=self.load),
        ]

    def figure(self, value: str) -> str:
        """The headline part of a value, as the window's language writes numbers."""
        return figure(value, self.language)

    def _brightness(self, event: Any) -> None:  # noqa: ANN401 - a flet.Event
        light = event.data in (True, "true")
        event.page.theme_mode = flet.ThemeMode.LIGHT if light else flet.ThemeMode.DARK

    def mark(self, snapshot: Snapshot) -> None:
        """Lay the snapshot's boxes over the live picture; only that control is sent."""
        height, width = snapshot.frame.shape[:2]
        told = [float(width), float(height)], snapshot.boxes
        if told == (self.picture.size, self.picture.boxes):
            return
        self.picture.size, self.picture.boxes = told
        if self._live_open and self._loop is not None:
            self.picture.update()

    def _steps(self, stages: dict[str, tuple[float, float]]) -> list[list]:
        whole = sum(median for median, _ in stages.values()) or 1.0
        name = self.word("Median")
        return [
            [
                self.word(STAGES[stage]),
                round(median, 2),
                f"{100 * median / whole:.0f} %",
                f"{name}: {self.figure(f'{median:.2f} ms')}\n95 %: {self.figure(f'{high:.2f} ms')}",
            ]
            for stage, (median, high) in stages.items()
        ]

    def fill(self, snapshot: Snapshot) -> None:
        """Set every figure and line from one snapshot."""
        self._last = snapshot
        labels, word = snapshot.labels, self.word
        _, count = pair(labels.detections)
        _, milliseconds = pair(labels.inference_ms)
        _, rate = pair(labels.camera_fps)
        some = count not in {"", "0"}
        self.found.tone = "success" if some else "neutral"
        self.found.icon = flet.Icons.CHECK_CIRCLE if some else flet.Icons.SEARCH
        head = f"{count} {word('found')}" if some else word("Nothing found")
        self.found.text = " · ".join(
            part
            for part in (head, self.figure(milliseconds), self.figure(rate))
            if part
        )
        self.details.controls = [
            flet.Text(f"{word(name)}: {value}", selectable=True)
            for name, value in map(pair, _present(labels, CAMERA_LABELS))
        ]
        self.log.value = snapshot.log
        self.tiles.figures = [
            [word(name), self.figure(value)]
            for name, value in map(pair, _present(labels, FIGURE_LABELS))
        ]
        self.steps.bars = self._steps(snapshot.stages)
        self._chart(self.rate, snapshot, (("Camera", "camera_fps"),))
        self._chart(self.time, snapshot, (("Detection", "inference_ms"),))
        self._chart(
            self.load,
            snapshot,
            (("System CPU", "cpu"), ("System RAM", "ram"), ("GPU Load", "gpu")),
        )

    def _chart(
        self,
        chart: anthology.LineChart,
        snapshot: Snapshot,
        lines: tuple[tuple[str, str], ...],
    ) -> None:
        start = snapshot.times[0] if snapshot.times else 0.0
        at = [round(moment - start, 2) for moment in snapshot.times]
        chart.seconds = max(at[-1] if at else 0.0, 1.0)
        chart.series = [
            [
                self.word(label),
                [
                    [moment, round(value, 2)]
                    for moment, value in zip(at, snapshot.trends[name], strict=True)
                    # The first reading comes before the first rate.
                    if value > 0 or name != "camera_fps"
                ],
            ]
            for label, name in lines
        ]


def _present(labels: Any, names: tuple[str, ...]) -> list[str]:  # noqa: ANN401 - ViewLabels
    return [text for name in names if (text := getattr(labels, name))]
