"""The family's kataglyphis-theme for the page: the brand's colours, square flat parts."""

from __future__ import annotations

import json
from pathlib import Path

import flet as ft


# The camera viewer reads the same file; the package itself cannot be imported here.
COLORS = (
    Path(__file__).resolve().parents[2]
    / "orchestrant/pipeline/ui/kataglyphis-theme.json"
)
SQUARE = ft.BorderRadius.all(0)


def theme(brightness: str) -> ft.Theme:
    """The theme for "light" or "dark"."""
    colors = json.loads(COLORS.read_text(encoding="utf-8"))[brightness]
    style = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=SQUARE))
    text = ft.TextStyle(color=colors["on_surface"])
    return ft.Theme(
        font_family="Roboto",
        color_scheme=ft.ColorScheme(**colors),
        # Flet takes neither from the scheme.
        scaffold_bgcolor=colors["surface"],
        text_theme=ft.TextTheme(body_medium=text, title_small=text),
        filled_button_theme=ft.FilledButtonTheme(style=style),
        icon_button_theme=ft.IconButtonTheme(style=style),
        outlined_button_theme=ft.OutlinedButtonTheme(style=style),
        text_button_theme=ft.TextButtonTheme(style=style),
    )
