"""The pages beside the live camera as OmniAccelerANT has them: a photo, the board and the owner."""

from __future__ import annotations

import dataclasses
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


class Photo(Protocol):
    """A picture and what was found in it."""

    @property
    def jpeg(self) -> bytes:
        """The picture, without its boxes."""

    @property
    def size(self) -> tuple[int, int]:
        """Its width and height."""

    @property
    def boxes(self) -> list[list[Any]]:
        """Each detection as [left, top, right, bottom, class, score]."""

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
    # Whether a live camera page is there to open.
    live: bool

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
        self.pending: bytes | None = None
        self.failure: str | None = None
        self.notice = anthology.StatusNotice()
        self.stage = anthology.DetectionStage()

    @property
    def busy(self) -> bool:
        """Whether a picture is being looked at."""
        return self.pending is not None

    def controls(self) -> list[flet.Control]:
        """The notice, and the card with the picture and the buttons."""
        self.notice = anthology.StatusNotice(
            tone="error", icon=flet.Icons.ERROR_OUTLINE
        )
        self.stage = anthology.DetectionStage(
            on_pick=self._pick,
            on_example=lambda _event: self.detect(example_picture()),
            on_camera=self._camera if self.host.live else None,
        )
        self.refresh()
        return [self.notice, self.stage]

    def refresh(self) -> None:
        """The start, or the picture with what was found in it."""
        word, stage = self.host.word, self.stage
        failed = word("Detection failed: {message}", message=self.failure)
        self.notice.visible = self.failure is not None
        self.notice.lines = [failed]
        stage.hint = word(
            "Choose an image file. It stays on this device: the monitor's own detector looks at it."
        )
        stage.pick_label = word("Detecting…" if self.busy else "Pick an image")
        stage.busy = self.busy
        stage.pending = self.pending
        if self.photo is not None:
            stage.image = self.photo.jpeg
            stage.size = list(self.photo.size)
            stage.boxes = self.photo.boxes
            stage.line = self._line(self.photo)

    def _line(self, photo: Photo) -> str:
        word, figure = self.host.word, self.host.figure
        if not photo.boxes:
            threshold = figure(f"{self.parts.conf:.2f}")
            return word("Nothing found at {threshold} or more.", threshold=threshold)
        took = photo.milliseconds
        time = f"{took:.0f} ms" if took < 1000 else figure(f"{took / 1000:.1f} s")
        return word("{count} found in {time}", count=len(photo.boxes), time=time)

    def _camera(self, _event: Any) -> None:  # noqa: ANN401 -- a flet.Event
        self.host.show("Camera")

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
        self.pending = picture
        self.failure = None
        self.refresh()

        def look() -> None:
            try:
                self.photo = self.parts.look(picture)
            except (ValueError, RuntimeError) as exc:
                self.failure = str(exc)
            finally:
                self.pending = None

        self.host.work(look)


def example_picture() -> bytes:
    """Two cats for whoever has no picture at hand."""
    return files("orchestrant.pipeline.ui").joinpath(EXAMPLE).read_bytes()


class DevicesPage(Page):
    """The ESP32-S3 board: ANThology's panel over the program's one link."""

    def __init__(self, host: Host, parts: Parts) -> None:
        """Listen to the link; the first showing lists the ports."""
        super().__init__(host, parts)
        self.board = parts.board
        self.panel = anthology.BoardPanel()
        self._leave = self.board.changes.listen(host.redraw)
        self._listed = False

    def close(self) -> None:
        """Leave the link open: another window may show it."""
        self._leave()

    def controls(self) -> list[flet.Control]:
        """One card with the port, and in it what a connected board offers."""
        board = self.board
        if board.available and not self._listed:
            self._listed = True
            board.refresh()
        self.panel = anthology.BoardPanel(
            on_choose=lambda event: board.choose(event.data),
            on_rescan=lambda _event: board.refresh(),
            on_connect=lambda _event: board.connect(),
            on_disconnect=lambda _event: board.disconnect(),
            on_ping=lambda _event: board.ping(),
            on_led=lambda event: board.led(*event.data),
        )
        self.refresh()
        return [self.panel]

    def refresh(self) -> None:
        """What the link knows now."""
        board, panel = self.board, self.panel
        for name, value in dataclasses.asdict(board.state).items():
            setattr(panel, name, list(value) if name == "camera" and value else value)
        panel.ports = [dict(port) for port in board.ports]
        panel.chosen, panel.busy, panel.error = board.chosen, board.busy, board.error
        lacking = "This install has no link to the board: it lacks OxidANT's bridge."
        panel.unavailable = None if board.available else self.host.word(lacking)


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
