"""ANThology's Flutter widgets as Flet controls, so a window looks like OmniAccelerANT.

Only a client built with ANThology's ``anthology_flet`` draws them: :func:`client_draws_anthology`
tells whether this one does. Any other client shows a red "Unknown control" in their place.
"""

import importlib.util
import os
from dataclasses import field
from pathlib import Path
from typing import Annotated, Any

import flet


# Flutter bundles a package's pictures and fonts under its name.
_ASSETS = Path("packages", "anthology")


def client_draws_anthology(*, web: bool) -> bool:
    """Whether the client this process opens, or with `web` serves, was built with ANThology."""
    if web:
        found = importlib.util.find_spec("flet_web")
        root = Path(found.origin).parent / "web" if found and found.origin else None
        root = Path(os.environ.get("FLET_WEB_PATH") or root or "")
        return (root / "assets" / _ASSETS).is_dir()
    view = os.environ.get("FLET_VIEW_PATH")
    return view is not None and Path(view, "data", "flutter_assets", _ASSETS).is_dir()


@flet.control("AnthologyShell")
class Shell(flet.LayoutControl):
    """The apps' frame: the bar with the name, the pages on the rail, the footer, the theme and its words."""

    title: str = ""
    destinations: list[flet.NavigationRailDestination] = field(default_factory=list)
    # The client moves it: Flet drops what a client sends for any other field.
    selected_index: Annotated[int, flet.ClientPolicy.WRITABLE] = 0
    content: flet.Control | None = None
    docs_url: str | None = None
    # Two-letter codes; the button for them shows from two on.
    languages: list[str] = field(default_factory=list)
    language: str = "en"
    # A network ANThology has an icon for, and its https address.
    links: dict[str, str] = field(default_factory=dict)
    footer: bool = True
    on_change: flet.ControlEventHandler["Shell"] | None = None
    on_language_change: flet.ControlEventHandler["Shell"] | None = None
    on_brightness_change: flet.ControlEventHandler["Shell"] | None = None
    on_legal_page: flet.ControlEventHandler["Shell"] | None = None


@flet.control("AnthologyPageColumn")
class PageColumn(flet.LayoutControl):
    """One readable column, 900 wide unless `max_width` says otherwise, that scrolls between bar and footer."""

    controls: list[flet.Control] = field(default_factory=list)


@flet.control("AnthologyModeHeader")
class ModeHeader(flet.LayoutControl):
    """A page's heading and, from two `modes` on, the switch between them."""

    title: str = ""
    modes: list[flet.NavigationRailDestination] = field(default_factory=list)
    # The client moves it: Flet drops what a client sends for any other field.
    selected_index: Annotated[int, flet.ClientPolicy.WRITABLE] = 0
    on_change: flet.ControlEventHandler["ModeHeader"] | None = None


@flet.control("AnthologyStageCard")
class StageCard(flet.LayoutControl):
    """A page's main card, as tall as the window leaves it, with `status` at its lower edge."""

    content: flet.Control | None = None
    status: flet.Control | None = None


@flet.control("AnthologyDetailsTile")
class DetailsTile(flet.LayoutControl):
    """A titled tile that opens to show its controls."""

    title: str = ""
    controls: list[flet.Control] = field(default_factory=list)
    expanded: bool = False


@flet.control("AnthologyTitledCard")
class TitledCard(flet.LayoutControl):
    """A card with a heading and a hint on how to read it."""

    title: str = ""
    hint: str | None = None
    content: flet.Control | None = None


@flet.control("AnthologyFigureTiles")
class FigureTiles(flet.LayoutControl):
    """Headline figures, each a name and its value."""

    figures: list[list[str]] = field(default_factory=list)


@flet.control("AnthologyLineChart")
class LineChart(flet.LayoutControl):
    """Lines over `seconds`; each of `series` is a label and its [second, value] points."""

    series: list[list] = field(default_factory=list)
    seconds: float = 1.0
    unit: str = ""
    limit: float | None = None
    limit_label: str | None = None
    cut: bool = False


@flet.control("AnthologyValueBars")
class ValueBars(flet.LayoutControl):
    """Named values as bars from [name, value, note, detail]; with `sequence` each starts where the last one ended."""

    bars: list[list] = field(default_factory=list)
    unit: str = ""
    sequence: bool = False
    # The value of a full bar; 0 takes the largest.
    full_at: float = 0.0


@flet.control("AnthologyStatusLine")
class StatusLine(flet.LayoutControl):
    """An icon in the colour of its `tone` (neutral, success, warning, error) beside a line."""

    text: str = ""
    tone: str = "neutral"
    icon: flet.IconData | None = None
    color_text: bool = False


@flet.control("AnthologyStatusNotice")
class StatusNotice(flet.LayoutControl):
    """A boxed status, with a small `detail` for whoever looks into it."""

    lines: list[str] = field(default_factory=list)
    tone: str = "neutral"
    icon: flet.IconData | None = None
    detail: str | None = None


@flet.control("AnthologyLegalText")
class LegalText(flet.LayoutControl):
    """One of the footer's legal texts, by the route :attr:`Shell.on_legal_page` names."""

    route: str = ""


@flet.control("AnthologyChatPanel")
class ChatPanel(flet.LayoutControl):
    """A conversation in a card with its question field; `closed` says why nobody answers, `start` fills it until then.

    Each of `messages` has a `role` (user, assistant) and a `text`; an answer may have `streaming`, `thinking` and
    the `figures` completion_tokens, time_to_first_token_ms, decode_tokens_per_second, finish_reason and
    thinking_chars.
    """

    messages: list[dict[str, Any]] = field(default_factory=list)
    busy: bool = False
    closed: str | None = None
    start: flet.Control | None = None
    # `data` is the question.
    on_send: flet.ControlEventHandler["ChatPanel"] | None = None
    on_stop: flet.ControlEventHandler["ChatPanel"] | None = None


@flet.control("AnthologyAgentPanel")
class AgentPanel(flet.LayoutControl):
    """An agent's run in a card: its steps, and Approve and Deny at a call that changes something.

    Another `run` starts afresh, 0 shows `start`. `events` are OxidANT's, as JSON text; a run's list only gets longer.
    """

    run: int = 0
    events: list[str] = field(default_factory=list)
    question: str = ""
    answered_by: str | None = None
    busy: bool = False
    closed: str | None = None
    start: flet.Control | None = None
    # `data` is the question.
    on_send: flet.ControlEventHandler["AgentPanel"] | None = None
    on_stop: flet.ControlEventHandler["AgentPanel"] | None = None
    # `data` is the call's id.
    on_approve: flet.ControlEventHandler["AgentPanel"] | None = None
    on_deny: flet.ControlEventHandler["AgentPanel"] | None = None


@flet.control("AnthologyAboutMe")
class AboutMe(flet.LayoutControl):
    """The owner: portrait, name and `links` beside the skills, and `controls` below them.

    `profile` and `skills` are the JSON texts of the Kataglyphis repository's profile, `photo` its picture.
    """

    profile: str = "{}"
    skills: str = "{}"
    photo: bytes | None = None
    links: list[flet.Control] = field(default_factory=list)
    controls: list[flet.Control] = field(default_factory=list)


@flet.control("AnthologyDetectionFrame")
class DetectionFrame(flet.LayoutControl):
    """A picture with its `boxes` over it, [left, top, right, bottom, class, score] in a picture of `size`."""

    content: flet.Control | None = None
    size: list[float] = field(default_factory=list)
    boxes: list[list] = field(default_factory=list)


@flet.control("AnthologyDetectionStage")
class DetectionStage(flet.LayoutControl):
    """A photo page's card: how to hand a picture over, then `image` with its boxes and `line` below it.

    `pending` is the picture being looked at now; it covers the last result.
    """

    hint: str = ""
    pick_label: str = ""
    busy: bool = False
    pending: bytes | None = None
    image: bytes | None = None
    size: list[float] = field(default_factory=list)
    boxes: list[list] = field(default_factory=list)
    line: str = ""
    on_pick: flet.ControlEventHandler["DetectionStage"] | None = None
    on_example: flet.ControlEventHandler["DetectionStage"] | None = None
    on_camera: flet.ControlEventHandler["DetectionStage"] | None = None


@flet.control("AnthologyBoardPanel")
class BoardPanel(flet.LayoutControl):
    """The ESP32-S3 board: its ports, what it reports, its LED and a ping; `unavailable` says why there is no link."""

    ports: list[dict[str, Any]] = field(default_factory=list)
    chosen: str | None = None
    busy: bool = False
    connected: bool = False
    error: str | None = None
    firmware: str | None = None
    mac: str | None = None
    uptime_ms: int | None = None
    free_heap: int | None = None
    temperature_centi_c: int | None = None
    button_down: bool = False
    detections: int = 0
    # Hits and the best score in permille.
    camera: list[int] | None = None
    pong: int = 0
    unavailable: str | None = None
    # `data` is the port's path.
    on_choose: flet.ControlEventHandler["BoardPanel"] | None = None
    on_rescan: flet.ControlEventHandler["BoardPanel"] | None = None
    on_connect: flet.ControlEventHandler["BoardPanel"] | None = None
    on_disconnect: flet.ControlEventHandler["BoardPanel"] | None = None
    on_ping: flet.ControlEventHandler["BoardPanel"] | None = None
    # `data` is [red, green, blue, blink_ms].
    on_led: flet.ControlEventHandler["BoardPanel"] | None = None
