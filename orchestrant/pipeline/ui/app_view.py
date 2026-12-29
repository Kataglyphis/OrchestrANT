"""The monitor as an app with OmniAccelerANT's face: ANThology's frame, a camera page and a profiling page."""

from __future__ import annotations

import locale
import re
from typing import TYPE_CHECKING, Any

import flet

from orchestrant.pipeline.ui import anthology


if TYPE_CHECKING:
    from collections.abc import Callable

    from orchestrant.pipeline.ui.flet_viewer import Snapshot


NAME = "OrchestrANT"
DOCS_URL = "https://orchestr-ant-ion.jonasheinle.de/"
LANGUAGES = ("de", "en")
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

# English is the key; a language without a word shows it.
GERMAN = {
    "Camera": "Kamera",
    "Technical details": "Technische Details",
    "Log": "Protokoll",
    "Waiting for the first picture …": "Warte auf das erste Bild …",
    "Nothing found": "Nichts erkannt",
    "found": "erkannt",
    "Where the time and the machine's load go, since this window opened.": (
        "Wohin die Zeit geht und was der Rechner leistet, seit dieses Fenster offen ist."  # codespell:ignore ist,offen
    ),
    "Frame rate": "Bildrate",
    "Time per picture": "Zeit je Bild",
    "Load": "Auslastung",
    "Camera Input": "Kamera",
    "Inference Latency": "Erkennung je Bild",
    "Frame Budget Used": "Zeitbudget genutzt",
    "GPU Headroom": "Reserve",
    "System CPU": "Prozessor",
    "System RAM": "Arbeitsspeicher",
    "GPU Load": "Grafikkarte",
    "Power": "Leistung",
    "Energy": "Energie",
    "Detection": "Erkennung",
    "Resolution": "Auflösung",
    "Capture": "Aufnahme",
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
    """German on a German system, else English."""
    code = (locale.getlocale()[0] or "").lower()
    return "de" if code.startswith(("de", "german")) else "en"


def pair(label: str) -> tuple[str, str]:
    """A label such as ``Camera Input: 30.0 FPS`` as its name and its value."""
    name, _, value = label.partition(": ")
    return name, value


def figure(value: str, language: str) -> str:
    """The headline part of a value: ``42.5 ms/frame`` is ``42,5 ms`` in German."""
    head = value.replace("/frame", "").split(" | ")[0].split(" (")[0]
    head = re.sub(r"(?<=\d)(?=[%WC]$)", " ", head)
    return re.sub(r"(?<=\d)\.(?=\d)", ",", head) if language == "de" else head


class AppView:
    """The controls of one window or tab, and how a snapshot fills them."""

    def __init__(self, image: flet.Control, *, language: str | None = None) -> None:
        """Lay both pages out around `image`, the live picture."""
        self.language = language or system_language()
        self.found = anthology.StatusLine(icon=flet.Icons.HOURGLASS_EMPTY)
        self.details = flet.Column(spacing=4)
        self.log = flet.Text("", font_family="monospace", selectable=True)
        self.tiles = anthology.FigureTiles()
        self.rate = anthology.LineChart(unit="FPS")
        self.time = anthology.LineChart(unit="ms", cut=True)
        self.load = anthology.LineChart(unit="%")
        self.image = image
        self.shell = anthology.Shell(
            title=NAME,
            docs_url=DOCS_URL,
            languages=list(LANGUAGES),
            links=dict(LINKS),
            expand=True,
            on_change=lambda _event: self.open(),
            on_language_change=lambda event: self.speak(event.data),
            on_brightness_change=self._brightness,
            on_legal_page=lambda event: self.open(legal=event.data),
        )
        self._last: Snapshot | None = None
        self.speak(self.language)

    def word(self, english: str) -> str:
        """The word in the window's language."""
        return GERMAN.get(english, english) if self.language == "de" else english

    def speak(self, language: str) -> None:
        """Build both pages in `language` and show the open one."""
        self.language = language
        word = self.word
        self.shell.language = language
        self.shell.destinations = [
            flet.NavigationRailDestination(
                icon=flet.Icons.CAMERA_ENHANCE_OUTLINED,
                selected_icon=flet.Icons.CAMERA_ENHANCE,
                label=word("Camera"),
            ),
            flet.NavigationRailDestination(
                icon=flet.Icons.SPEED_OUTLINED,
                selected_icon=flet.Icons.SPEED,
                label="Profiling",
            ),
        ]
        self.pages: tuple[Callable[[], flet.Control], ...] = (
            self._camera_page,
            self._profiling_page,
        )
        if self._last is None:
            self.found.text = word("Waiting for the first picture …")
        else:
            self.fill(self._last)
        self.open()

    def open(self, legal: str | None = None) -> None:
        """Show the page the rail marks, or a legal text of the footer."""
        if legal is None:
            self.shell.content = self.pages[self.shell.selected_index]()
        else:
            self.shell.content = anthology.PageColumn(
                max_width=760, controls=[anthology.LegalText(route=legal)]
            )

    def _camera_page(self) -> flet.Control:
        return anthology.PageColumn(
            controls=[
                anthology.ModeHeader(title=self.word("Camera")),
                anthology.StageCard(content=self.image, status=self.found),
                anthology.DetailsTile(
                    title=self.word("Technical details"), controls=[self.details]
                ),
                anthology.DetailsTile(title=self.word("Log"), controls=[self.log]),
            ]
        )

    def _profiling_page(self) -> flet.Control:
        return anthology.PageColumn(
            controls=[
                anthology.ModeHeader(title="Profiling"),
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
                anthology.TitledCard(title=self.word("Load"), content=self.load),
            ]
        )

    def _figure(self, value: str) -> str:
        return figure(value, self.language)

    def _brightness(self, event: Any) -> None:  # noqa: ANN401 - a flet.Event
        light = event.data in (True, "true")
        event.page.theme_mode = flet.ThemeMode.LIGHT if light else flet.ThemeMode.DARK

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
            for part in (head, self._figure(milliseconds), self._figure(rate))
            if part
        )
        self.details.controls = [
            flet.Text(f"{word(name)}: {value}", selectable=True)
            for name, value in map(pair, _present(labels, CAMERA_LABELS))
        ]
        self.log.value = snapshot.log
        self.tiles.figures = [
            [word(name), self._figure(value)]
            for name, value in map(pair, _present(labels, FIGURE_LABELS))
        ]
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
