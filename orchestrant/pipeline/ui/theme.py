"""The kataglyphis-theme as a Flet theme."""

from __future__ import annotations

import json
from importlib.resources import files

import flet


# The kataglyphis-theme's roles; the benchmark viewer reads the same file.
COLORS = "kataglyphis-theme.json"


def theme(brightness: str) -> flet.Theme:
    """The theme's `light` or `dark` colours."""
    colors = json.loads(
        files("orchestrant.pipeline.ui").joinpath(COLORS).read_text(encoding="utf-8")
    )[brightness]
    return flet.Theme(
        font_family="Roboto",
        color_scheme=flet.ColorScheme(**colors),
        # Flet takes neither from the scheme.
        scaffold_bgcolor=colors["surface"],
        text_theme=flet.TextTheme(
            body_medium=flet.TextStyle(color=colors["on_surface"])
        ),
    )


def dress(page: flet.Page) -> None:
    """Both themes, following the system until the reader chooses."""
    page.theme, page.dark_theme = theme("light"), theme("dark")
    page.theme_mode = flet.ThemeMode.SYSTEM
