"""ANThology's Flutter widgets as Flet controls, so a window looks like OmniAccelerANT.

Only a client built with ANThology's ``anthology_flet`` draws them: :func:`client_draws_anthology`
tells whether this one does. Any other client shows a red "Unknown control" in their place.
"""

import importlib.util
import os
from dataclasses import field
from pathlib import Path
from typing import Annotated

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
