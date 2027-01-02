"""scripts/web_fonts.py: the fonts a browser view gets from this computer."""

import re
import runpy
from pathlib import Path
from typing import Any

import pytest


ROOT = Path(__file__).resolve().parents[2]

pytestmark = pytest.mark.source_tree


@pytest.fixture
def script() -> dict[str, Any]:
    """The script's names, without running it."""
    return runpy.run_path(str(ROOT / "scripts/web_fonts.py"))


def test_the_lock_holds_the_files_flets_engine_asks_for(script: dict[str, Any]) -> None:
    """Another Flet may ask for other files; then the browser shows boxes again."""
    flet_web = pytest.importorskip("flet_web")
    engine = Path(flet_web.__file__).parent / "web/main.dart.js"
    asked = re.findall(
        r"(?:notocoloremoji|notosanssymbols2)/v\d+/[\w.-]+\.woff2",
        engine.read_text(encoding="utf-8"),
    )
    locked = script["locked_fonts"](script["hub_fetcher"]())
    assert asked
    assert set(locked) == set(asked)


def test_the_fonts_lie_where_flet_serves_them(script: dict[str, Any]) -> None:
    """Flet takes /assets/fonts/ from the assets folder the viewers pass it."""
    viewmodel = ROOT / "orchestrant/pipeline/ui/viewmodel.py"
    assert 'files("orchestrant.pipeline.ui") / "assets"' in viewmodel.read_text(
        encoding="utf-8"
    )
    assert script["FONTS"] == viewmodel.parent / "assets" / "assets/fonts"


def test_no_package_takes_the_fetched_fonts_along() -> None:
    """They would be in it without their licence text."""
    manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8").splitlines()
    graft = manifest.index("graft orchestrant")
    assert manifest.index("prune orchestrant/pipeline/ui/assets/assets") > graft
