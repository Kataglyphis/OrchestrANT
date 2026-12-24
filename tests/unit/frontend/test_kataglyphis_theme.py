"""Both viewers wear the kataglyphis-theme: the hub's colours, and nothing round."""

from __future__ import annotations

import re
from pathlib import Path

import pytest


ft = pytest.importorskip("flet")

from frontend.frontend import benchmarks as page  # noqa: E402
from frontend.frontend import kataglyphis_theme, widgets  # noqa: E402
from tests.unit.frontend.test_view import speed_run, walk  # noqa: E402

BRAND = (
    Path(__file__).resolve().parents[3]
    / "third_party/ANTfrastructure/shared/web/css/brand.css"
)
MODES = ("light", "dark")
# What each colour role of Flet is in the hub's brand.css.
ROLES = {
    "error": "danger",
    "on_error": "on-accent",
    "on_primary": "on-accent",
    "on_primary_container": "text",
    "on_secondary": "on-accent",
    "on_secondary_container": "text",
    "on_surface": "text",
    "on_surface_variant": "text-muted",
    "on_tertiary": "on-accent",
    "on_tertiary_container": "text",
    "outline": "text-muted",
    "outline_variant": "line",
    "primary": "accent",
    "secondary": "warning",
    "secondary_container": "line",
    "surface": "page",
    "surface_bright": "panel",
    "surface_container": "panel",
    "surface_container_high": "tint",
    "surface_container_highest": "tint",
    "surface_container_low": "panel",
    "surface_container_lowest": "panel",
    "surface_dim": "page",
    "tertiary": "link",
}


def brand(role, mode):
    css = BRAND.read_text(encoding="utf-8")
    pair = re.search(rf"--kg-{role}: light-dark\((#\w{{6}}), (#\w{{6}})\)", css)
    assert pair is not None, role
    return pair.group(MODES.index(mode) + 1)


def contrast(one, other):
    def light(color):
        parts = (int(color[i : i + 2], 16) / 255 for i in (1, 3, 5))
        r, g, b = (
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts
        )
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    high, low = sorted((light(one), light(other)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("mode", MODES)
def test_the_colours_are_the_hubs(mode):
    theme = kataglyphis_theme.theme(mode)
    assert theme.scaffold_bgcolor == brand("page", mode)
    assert theme.text_theme.body_medium.color == brand("text", mode)
    assert theme.text_theme.title_small.color == brand("text", mode)
    scheme = theme.color_scheme
    assert {role: getattr(scheme, role) for role in ROLES} == {
        role: brand(name, mode) for role, name in ROLES.items()
    }
    other = MODES[1 - MODES.index(mode)]
    assert scheme.inverse_surface == brand("page", other)
    assert scheme.on_inverse_surface == brand("text", other)
    assert scheme.inverse_primary == brand("accent", other)


@pytest.mark.parametrize("mode", MODES)
def test_every_text_colour_reads_on_its_ground(mode):
    scheme = kataglyphis_theme.theme(mode).color_scheme
    grounds = ("surface", "surface_container_low", "surface_container_highest")
    for name in ("on_surface", "on_surface_variant", "primary", "secondary", "error"):
        for ground in grounds:
            seen = contrast(getattr(scheme, name), getattr(scheme, ground))
            assert seen >= 4.5, (name, ground)
    for name in ("primary", "secondary", "tertiary"):
        ground = getattr(scheme, f"{name}_container")
        text = getattr(scheme, f"on_{name}_container")
        assert contrast(text, ground) >= 4.5, name


def test_the_states_are_told_apart_by_the_themes_own_colours():
    assert len({widgets.GOOD, widgets.WARN, widgets.BAD, widgets.MUTED}) == 4
    scheme = kataglyphis_theme.theme("light").color_scheme
    assert len({scheme.primary, scheme.secondary, scheme.error}) == 3


def test_no_part_is_round():
    theme = kataglyphis_theme.theme("light")
    for part in ("filled", "icon", "outlined", "text"):
        style = getattr(theme, f"{part}_button_theme").style
        assert style.shape.radius == ft.BorderRadius.all(0), part
    assert widgets.card().border_radius == ft.BorderRadius.all(0)
    spec = ("Speed", "tokens_per_sec", "tok/s", 1)
    chart = page.chart_card([speed_run("a", 1.0)], spec)
    bars = [c for c in walk(chart) if isinstance(c, ft.ProgressBar)]
    assert bars
    assert all(bar.border_radius == ft.BorderRadius.all(0) for bar in bars)
