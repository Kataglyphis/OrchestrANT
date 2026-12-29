"""The pages beside the live camera as OmniAccelerANT has them: a photo, the board and the owner."""

from __future__ import annotations

import importlib.metadata
import platform
from dataclasses import dataclass
from importlib.resources import files
from typing import TYPE_CHECKING, Any, Protocol

import flet

from orchestrant import oxidant
from orchestrant.paths import profile_dir
from orchestrant.pipeline.ui import anthology


if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from orchestrant.genai.assistant import Engines
    from orchestrant.oxidant import AgentTools
    from orchestrant.pipeline.board import BoardLink

BLOG_URL = "https://jonasheinle.de/#/landingPage"
# What OpenCV reads on every platform of the packages.
PICTURES = ("jpg", "jpeg", "png", "webp", "bmp")
EXAMPLE = "two-cats.jpg"
UNKNOWN = "—"


class Photo(Protocol):
    """A picture with its boxes drawn in, and what was found."""

    @property
    def jpeg(self) -> bytes:
        """The picture."""

    @property
    def found(self) -> tuple[tuple[str, float], ...]:
        """Each detection's class and score."""

    @property
    def milliseconds(self) -> float:
        """How long the detector took."""


@dataclass(frozen=True)
class Parts:
    """What stands behind the pages: one of each for the whole program, however many windows show it."""

    look: Callable[[bytes], Photo]
    # The score a detection needs.
    conf: float
    tools: AgentTools
    board: BoardLink
    engines: Engines
    # Where the assistant's settings are kept; None in a browser, whose visitors share nothing.
    settings: Path | None = None
    # Whether the reader may name a server that this machine then asks.
    endpoint: bool = True


class Host(Protocol):
    """The window around a page."""

    language: str

    def word(self, english: str, **values: object) -> str:
        """The sentence in the window's language."""

    def figure(self, value: str) -> str:
        """A number as the window's language writes it."""

    def redraw(self) -> None:
        """Refresh the open page soon; safe from any thread."""

    def work(self, task: Callable[[], None]) -> None:
        """Run `task` off the event loop, then redraw."""

    def show(self, page: str) -> None:
        """Open a page by its English name."""


class Page:
    """A page's state, which outlives its controls: they are built anew whenever the page opens."""

    def __init__(self, host: Host, parts: Parts) -> None:
        """Keep the window and what stands behind the page."""
        self.host = host
        self.parts = parts

    def controls(self) -> list[flet.Control]:
        """The page's controls below its heading, already filled."""
        raise NotImplementedError

    def refresh(self) -> None:
        """Fill the controls from the state; on the event loop only."""

    def close(self) -> None:
        """The window closed."""


def small(text: str) -> flet.Text:
    """A quiet line."""
    return flet.Text(text, size=12, color=flet.Colors.ON_SURFACE_VARIANT)


class PhotoPage(Page):
    """One picture through the monitor's own detector."""

    def __init__(self, host: Host, parts: Parts) -> None:
        """No picture yet."""
        super().__init__(host, parts)
        self.photo: Photo | None = None
        self.busy = False
        self.failure: str | None = None
        self.body = flet.Column(spacing=12)

    def controls(self) -> list[flet.Control]:
        """The notice, the picture and the buttons."""
        self.body = flet.Column(spacing=12)
        self.refresh()
        return [self.body]

    def refresh(self) -> None:
        """Draw the start, or the picture with what was found in it."""
        word = self.host.word
        drawn: list[flet.Control] = []
        if self.failure is not None:
            drawn.append(
                anthology.StatusNotice(
                    lines=[word("Detection failed: {message}", message=self.failure)],
                    tone="error",
                    icon=flet.Icons.ERROR_OUTLINE,
                )
            )
        if self.photo is None:
            drawn.append(anthology.StageCard(content=self._start()))
        else:
            drawn += self._result(self.photo)
        self.body.controls = drawn

    def _start(self) -> flet.Control:
        hint = "Choose an image file. It stays on this device: the monitor's own detector looks at it."
        return flet.Column(
            [
                flet.Icon(
                    flet.Icons.ADD_PHOTO_ALTERNATE_OUTLINED,
                    size=56,
                    color=flet.Colors.ON_SURFACE_VARIANT,
                ),
                flet.Text(self.host.word(hint), text_align=flet.TextAlign.CENTER),
                self._buttons(flet.MainAxisAlignment.CENTER),
            ],
            alignment=flet.MainAxisAlignment.CENTER,
            horizontal_alignment=flet.CrossAxisAlignment.CENTER,
            spacing=16,
            expand=True,
        )

    def _result(self, photo: Photo) -> list[flet.Control]:
        word = self.host.word
        milliseconds = photo.milliseconds
        time = (
            f"{milliseconds:.0f} ms"
            if milliseconds < 1000
            else self.host.figure(f"{milliseconds / 1000:.1f} s")
        )
        some = len(photo.found) > 0
        line = (
            word("{count} found in {time}", count=len(photo.found), time=time)
            if some
            else word(
                "Nothing found at {threshold} or more.",
                threshold=self.host.figure(f"{self.parts.conf:.2f}"),
            )
        )
        return [
            anthology.StageCard(
                content=flet.Image(
                    src=photo.jpeg, fit=flet.BoxFit.CONTAIN, gapless_playback=True
                ),
                status=anthology.StatusLine(
                    text=word("Detecting…") if self.busy else line,
                    tone="success" if some and not self.busy else "neutral",
                    icon=flet.Icons.CHECK_CIRCLE if some else flet.Icons.SEARCH,
                ),
            ),
            flet.Row(
                [
                    flet.Chip(label=flet.Text(f"{name} {score:.0%}"))
                    for name, score in photo.found
                ],
                wrap=True,
                visible=some,
            ),
            self._buttons(flet.MainAxisAlignment.START),
        ]

    def _buttons(self, along: flet.MainAxisAlignment) -> flet.Row:
        word = self.host.word
        return flet.Row(
            [
                flet.FilledButton(
                    word("Detecting…") if self.busy else word("Pick an image"),
                    icon=flet.Icons.IMAGE_OUTLINED,
                    disabled=self.busy,
                    on_click=self._pick,
                ),
                flet.OutlinedButton(
                    word("Try an example"),
                    disabled=self.busy,
                    on_click=lambda _event: self.detect(example_picture()),
                ),
                flet.TextButton(
                    word("Watch the camera"),
                    icon=flet.Icons.VIDEOCAM_OUTLINED,
                    on_click=lambda _event: self.host.show("Camera"),
                ),
            ],
            alignment=along,
            wrap=True,
        )

    async def _pick(self, _event: Any) -> None:  # noqa: ANN401 -- a flet.Event
        chosen = await flet.FilePicker().pick_files(
            dialog_title=self.host.word("Pick an image"),
            file_type=flet.FilePickerFileType.CUSTOM,
            allowed_extensions=list(PICTURES),
            with_data=True,
        )
        picked: Any = chosen[0] if chosen else None
        if picked is not None and picked.bytes:
            self.detect(picked.bytes)

    def detect(self, picture: bytes) -> None:
        """Look at `picture`; a failure keeps the last one and its boxes."""
        if self.busy:
            return
        self.busy = True
        self.failure = None
        self.refresh()

        def look() -> None:
            try:
                self.photo = self.parts.look(picture)
            except (ValueError, RuntimeError) as exc:
                self.failure = str(exc)
            finally:
                self.busy = False

        self.host.work(look)


def example_picture() -> bytes:
    """Two cats for whoever has no picture at hand."""
    return files("orchestrant.pipeline.ui").joinpath(EXAMPLE).read_bytes()


def uptime(milliseconds: int | None) -> str:
    """How long the board runs, in its two largest units."""
    if milliseconds is None:
        return UNKNOWN
    minutes, seconds = divmod(milliseconds // 1000, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m {seconds}s" if minutes else f"{seconds}s"


class DevicesPage(Page):
    """The ESP32-S3 board: its port, what it reports, its LED and a ping."""

    COLOURS = (("R", "RED"), ("G", "GREEN"), ("B", "BLUE"))

    def __init__(self, host: Host, parts: Parts) -> None:
        """Listen to the link; the first showing lists the ports."""
        super().__init__(host, parts)
        self.board = parts.board
        self.colour = [0, 0, 255]
        self._leave = self.board.changes.listen(host.redraw)
        self._listed = False

    def close(self) -> None:
        """Leave the link open: another window may show it."""
        self._leave()

    def controls(self) -> list[flet.Control]:
        """One card with the port, and below it what a connected board offers."""
        word = self.host.word
        if self.board.available and not self._listed:
            self._listed = True
            self.board.refresh()
        self.status = anthology.StatusLine()
        self.notice = anthology.StatusNotice(
            tone="error", icon=flet.Icons.ERROR_OUTLINE, visible=False
        )
        self.port = flet.Dropdown(
            label=word("Serial port"),
            expand=True,
            on_select=lambda event: self.board.choose(event.control.value),
        )
        self.rescan = flet.IconButton(
            flet.Icons.REFRESH,
            tooltip=word("Rescan serial ports"),
            on_click=lambda _event: self.board.refresh(),
        )
        self.hint = small("")
        self.link = flet.FilledButton("", on_click=self._link)
        self.facts = anthology.FigureTiles()
        self.pong = flet.OutlinedButton(
            "Ping",
            icon=flet.Icons.NETWORK_PING,
            on_click=lambda _event: self.board.ping(),
        )
        self.panel = flet.Column(
            [
                anthology.TitledCard(
                    title=word("Board"),
                    content=flet.Column([self.facts, self.pong], spacing=12),
                ),
                anthology.TitledCard(
                    title=word("Status LED"),
                    hint=word(
                        "The board shows any colour as on and black as off. "
                        "A detection flashes the LED for 120 to 300 ms."
                    ),
                    content=self._led(),
                ),
            ],
            spacing=12,
        )
        intro = (
            "A small board on a USB port. It reports its state here, and you can switch its LED. "
            "Whenever the camera detects something, the LED flashes."
        )
        self.refresh()
        return [
            anthology.TitledCard(
                title=word("ESP32-S3 board"),
                content=flet.Column(
                    [
                        self.status,
                        flet.Text(word(intro)),
                        self.notice,
                        flet.Row([self.port, self.rescan], visible=self._here),
                        self.hint,
                        self.link,
                    ],
                    spacing=12,
                ),
            ),
            self.panel,
        ]

    @property
    def _here(self) -> bool:
        return self.board.available

    def _led(self) -> flet.Control:
        word = self.host.word
        self.swatch = flet.Container(
            width=28,
            height=28,
            bgcolor=self._hex(),
            border=flet.Border.all(1, flet.Colors.OUTLINE_VARIANT),
        )

        def slider(at: int, name: str, colour: str) -> flet.Control:
            figure = flet.Text(str(self.colour[at]), width=36)

            def moved(event: Any) -> None:  # noqa: ANN401 -- a flet.Event
                self.colour[at] = round(event.control.value)
                figure.value = str(self.colour[at])
                self.swatch.bgcolor = self._hex()

            return flet.Row(
                [
                    flet.Text(name, width=20),
                    flet.Slider(
                        min=0,
                        max=255,
                        divisions=255,
                        value=self.colour[at],
                        active_color=getattr(flet.Colors, colour),
                        expand=True,
                        on_change=moved,
                    ),
                    figure,
                ]
            )

        return flet.Column(
            [
                self.swatch,
                *(slider(i, *colour) for i, colour in enumerate(self.COLOURS)),
                flet.Row(
                    [
                        flet.FilledButton(
                            word("Apply"),
                            on_click=lambda _event: self.board.led(*self.colour),
                        ),
                        flet.OutlinedButton(
                            word("Pulse 0.5 s"),
                            on_click=lambda _event: self.board.led(*self.colour, 500),
                        ),
                        flet.TextButton(
                            word("Off"),
                            on_click=lambda _event: self.board.led(0, 0, 0),
                        ),
                    ],
                    wrap=True,
                ),
            ],
            spacing=8,
        )

    def _hex(self) -> str:
        return "#{:02x}{:02x}{:02x}".format(*self.colour)

    def _link(self, _event: Any) -> None:  # noqa: ANN401 -- a flet.Event
        if self.board.open:
            self.board.disconnect()
        else:
            self.board.connect()

    def refresh(self) -> None:
        """Everything but the sliders, which only the reader moves."""
        board, word = self.board, self.host.word
        state = board.state
        self.status.tone, self.status.text = self._standing()
        self.status.icon = flet.Icons.CIRCLE
        lacking = "This install has no link to the board: it lacks OxidANT's bridge."
        self.notice.visible = board.error is not None or not self._here
        self.notice.tone = "error" if self._here else "neutral"
        self.notice.lines = [
            word("There is a problem with the board." if self._here else lacking)
        ]
        self.notice.detail = board.error
        self.port.options = [
            flet.DropdownOption(key=port["path"], text=port_label(port))
            for port in board.ports
        ]
        self.port.value = board.chosen
        self.port.hint_text = word("No serial port found")
        self.rescan.disabled = board.busy
        self.hint.visible = self._here and not board.ports
        self.hint.value = word(
            "Attach the board with its USB port and rescan. It appears as a serial device from Espressif."
        )
        self.link.visible = self._here
        self.link.disabled = board.busy or board.chosen is None
        self.link.content = word("Disconnect" if board.open else "Connect")
        self.link.icon = flet.Icons.LINK_OFF if board.open else flet.Icons.LINK
        self.panel.visible = state.connected
        self.facts.figures = self._figures()
        self.pong.content = (
            word("Ping (last id {id})", id=state.pong) if state.pong else "Ping"
        )

    def _standing(self) -> tuple[str, str]:
        board = self.board
        if board.state.connected:
            return "success", self.host.word("Connected")
        if board.error is not None:
            return "error", self.host.word("Error")
        waiting = board.busy or board.open
        return "neutral", self.host.word("Connecting…" if waiting else "Disconnected")

    def _figures(self) -> list[list[str]]:
        state, word, figure = self.board.state, self.host.word, self.host.figure
        heap, heat = state.free_heap, state.temperature_centi_c
        rows = [
            ["Firmware", state.firmware or UNKNOWN],
            ["MAC", state.mac or UNKNOWN],
            [word("Uptime"), uptime(state.uptime_ms)],
            [
                word("Free heap"),
                figure(f"{heap / 1024:.1f} KiB") if heap else UNKNOWN,
            ],
            [
                word("Chip temperature"),
                figure(f"{heat / 100:.1f} °C") if heat else UNKNOWN,
            ],
            [
                word("BOOT button"),
                word("held down" if state.button_down else "released"),
            ],
            [word("Latest detections"), str(state.detections)],
        ]
        if state.camera is not None:
            hits, permille = state.camera
            told = (
                word("{count} hits, {percent} %", count=hits, percent=permille // 10)
                if hits
                else word("no hits yet")
            )
            rows.append([word("On-device camera"), told])
        return rows


def port_label(port: dict[str, Any]) -> str:
    """A serial port as the list names it."""
    product = port.get("product") or port.get("manufacturer")
    named = [port["path"], product, port.get("serial_number")]
    head = "ESP32 · " if port.get("espressif") else ""
    return head + " · ".join(part for part in named if part)


def versions() -> list[list[str]]:
    """What this install is made of."""

    def of(distribution: str) -> str | None:
        try:
            return importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            return None

    bridge = oxidant.load().__version__ if oxidant.available() else None
    found = [
        ("OrchestrANT", of("OrchestrANT")),
        ("OxidANT", bridge),
        ("Python", platform.python_version()),
        ("ONNX Runtime", of("onnxruntime")),
        ("Flet", of("flet")),
    ]
    return [[name, version] for name, version in found if version]


class AboutPage:
    """Who made this app, from the profile every app of the family reads, and what this install is made of."""

    def __init__(self, host: Host) -> None:
        """The profile's files are read when the page opens."""
        self.host = host

    def controls(self) -> list[flet.Control]:
        """The owner beside the skills, or only the versions where the profile is missing."""
        word = self.host.word
        blog = flet.TextButton(
            word("Read my blog"), icon=flet.Icons.ARTICLE_OUTLINED, url=BLOG_URL
        )
        parts = anthology.FigureTiles(figures=versions())
        folder = profile_dir()
        if folder is None:
            missing = "The owner's profile is not part of this install."
            return [
                anthology.StatusNotice(lines=[word(missing)], icon=flet.Icons.PERSON),
                blog,
                parts,
            ]
        skills = folder / "skills" / f"{self.host.language}.json"
        return [
            anthology.AboutMe(
                profile=(folder / "profile.json").read_text(encoding="utf-8"),
                skills=skills.read_text(encoding="utf-8"),
                photo=(folder / "photo.jpg").read_bytes(),
                links=[blog],
                controls=[parts],
            )
        ]
