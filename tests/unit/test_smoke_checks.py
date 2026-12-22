"""Tests for the wheel smoke checks' contract and failure semantics."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING

from orchestrant.smoke import checks


if TYPE_CHECKING:
    import numpy as np
    import pytest


TEXT_FONT = Path("fonts", "ttf", "DejaVuSans.ttf")


def _uninstall(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    """Make `name` and its submodules fail to import, as an absent wheel does."""

    def find_spec(fullname: str, *_: object) -> None:
        if fullname == name or fullname.startswith(f"{name}."):
            msg = f"No module named {fullname!r}"
            raise ModuleNotFoundError(msg, name=fullname)

    # Not a None in sys.modules: Cython's compiled `import` hands that None back as the module.
    for loaded in [m for m in sys.modules if m == name or m.startswith(f"{name}.")]:
        monkeypatch.delitem(sys.modules, loaded)
    finder = SimpleNamespace(find_spec=find_spec)
    monkeypatch.setattr(sys, "meta_path", [finder, *sys.meta_path])


def _fake_freetype(
    monkeypatch: pytest.MonkeyPatch, data_path: Path, *fonts: str, draws: bool = True
) -> list[str]:
    """Stand in for cv2.freetype and a matplotlib that bundles `fonts`; return the paths it loads."""
    folder = data_path / TEXT_FONT.parent
    folder.mkdir(parents=True)
    for font in fonts:
        (folder / font).touch()
    loaded: list[str] = []

    def put_text(canvas: np.ndarray, *_: object) -> None:
        # The real module draws nothing with a symbol font, which has no glyph for the letters.
        if draws and loaded[-1].endswith(TEXT_FONT.name):
            canvas.fill(255)

    face = SimpleNamespace(
        loadFontData=lambda path, _index: loaded.append(path), putText=put_text
    )
    freetype = SimpleNamespace(createFreeType2=lambda: face)
    # Whole modules: a compiled `import` returns what sys.modules holds, and some lanes have no cv2.
    cv2 = SimpleNamespace(freetype=freetype, LINE_AA=16)
    matplotlib = SimpleNamespace(get_data_path=lambda: str(data_path))
    monkeypatch.setitem(sys.modules, "cv2", cv2)
    monkeypatch.setitem(sys.modules, "matplotlib", matplotlib)
    return loaded


class TestCheckContract:
    """Every check returns a CheckResult and never raises."""

    def test_run_all_returns_results_for_every_check(self) -> None:
        """The suite yields one well-formed result per registered check."""
        results = checks.run_all()
        assert len(results) == len(checks.ALL_CHECKS)
        for result in results:
            assert isinstance(result, checks.CheckResult)
            assert result.name
            assert isinstance(result.detail, str)


class TestLaneDependentWheels:
    """Wheels that only some images ship must WARN when absent, not gate-fail."""

    def test_missing_onnxruntime_genai_is_optional(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """An absent genai wheel reports an optional (warning) failure."""
        _uninstall(monkeypatch, "onnxruntime_genai")
        result = checks.check_onnxruntime_genai()
        assert not result.ok
        assert result.optional

    def test_missing_tvm_is_optional(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """An absent tvm wheel reports an optional (warning) failure."""
        _uninstall(monkeypatch, "tvm")
        result = checks.check_tvm()
        assert not result.ok
        assert result.optional

    def test_missing_pyav_is_optional(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """An absent PyAV wheel reports an optional (warning) failure."""
        _uninstall(monkeypatch, "av")
        result = checks.check_pyav()
        assert not result.ok
        assert result.optional

    def test_missing_iree_is_optional(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Absent IREE wheels report an optional (warning) failure."""
        _uninstall(monkeypatch, "iree.compiler.tools")
        result = checks.check_iree()
        assert not result.ok
        assert result.optional

    def test_missing_litert_is_optional(self) -> None:
        """The litert check never hard-fails on absence (existing contract)."""
        result = checks.check_litert()
        if not result.ok:
            assert result.optional


class TestFreetypeFont:
    """The freetype check draws with DejaVuSans.ttf, whatever else matplotlib bundles."""

    def test_symbol_font_listed_first_is_not_loaded(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """Neither the names nor the filesystem's order decide which font is loaded."""
        loaded = _fake_freetype(monkeypatch, tmp_path, "0-symbols.ttf", TEXT_FONT.name)
        listing = Path.glob
        # Sorted, so the symbol font is listed first on every filesystem.
        monkeypatch.setattr(Path, "glob", lambda *args: sorted(listing(*args)))
        result = checks.check_opencv_freetype()
        assert result.ok, result.detail
        assert loaded == [str(tmp_path / TEXT_FONT)]

    def test_text_without_pixels_is_a_failure(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """A putText that draws nothing never passes."""
        _fake_freetype(monkeypatch, tmp_path, TEXT_FONT.name, draws=False)
        result = checks.check_opencv_freetype()
        assert not result.ok
        assert result.optional
        assert "no pixels" in result.detail

    def test_missing_text_font_is_optional_and_named(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """An absent DejaVuSans.ttf is reported by its path, and no other font stands in."""
        loaded = _fake_freetype(monkeypatch, tmp_path, "0-symbols.ttf")
        result = checks.check_opencv_freetype()
        assert not result.ok
        assert result.optional
        assert str(tmp_path / TEXT_FONT) in result.detail
        assert not loaded

    def test_drawn_text_passes_and_names_the_font(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """The passing result says which font drew the text."""
        _fake_freetype(monkeypatch, tmp_path, TEXT_FONT.name)
        result = checks.check_opencv_freetype()
        assert result.ok, result.detail
        assert TEXT_FONT.name in result.detail
