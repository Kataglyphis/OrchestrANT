"""Unit tests for where an installed OrchestrANT finds its model and writes its logs."""

from __future__ import annotations

import json
import sys
from importlib.resources import files
from pathlib import Path

import pytest

from orchestrant import paths


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "ORCHESTRANT_DATA_DIR",
        "ORCHESTRANT_MODEL",
        "ORCHESTRANT_LOG_DIR",
        "ORCHESTRANT_LANGUAGE_MODELS",
    ):
        monkeypatch.delenv(var, raising=False)


class TestBundleDataDir:
    """A packaged install is recognised by its data dir, never by guesswork."""

    def test_env_wins(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        """ORCHESTRANT_DATA_DIR names the data dir even when it does not exist yet."""
        monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path / "data"))
        assert paths.bundle_data_dir() == tmp_path / "data"

    def test_bundle_layout_beside_the_interpreter(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """<root>/runtime holds the interpreter and <root>/share/orchestrant the data."""
        (tmp_path / "share" / "orchestrant").mkdir(parents=True)
        monkeypatch.setattr(sys, "prefix", str(tmp_path / "runtime"))
        assert paths.bundle_data_dir() == tmp_path / "share" / "orchestrant"

    def test_plain_venv_is_not_a_bundle(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """A venv has no share/orchestrant beside it."""
        monkeypatch.setattr(sys, "prefix", str(tmp_path / ".venv"))
        assert paths.bundle_data_dir() is None

    def test_a_named_data_dir_makes_no_package(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """A checkout may set ORCHESTRANT_DATA_DIR and is still a checkout."""
        monkeypatch.setattr(sys, "prefix", str(tmp_path / ".venv"))
        monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path))
        assert paths.packaged_data_dir() is None


class TestModelPath:
    """The default model is searched in a fixed order."""

    def test_env_first_then_bundle_then_checkout(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """ORCHESTRANT_MODEL, the bundle's models dir, then resources/models."""
        monkeypatch.setenv("ORCHESTRANT_MODEL", str(tmp_path / "custom.onnx"))
        monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path / "data"))
        found = paths.model_search_paths()
        assert found[0] == tmp_path / "custom.onnx"
        assert found[1] == tmp_path / "data" / "models" / paths.default_model_name()
        assert found[2].as_posix() == f"resources/models/{paths.default_model_name()}"

    def test_first_existing_candidate_wins(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """A missing ORCHESTRANT_MODEL falls through to the bundle's model."""
        model = tmp_path / "data" / "models" / paths.default_model_name()
        model.parent.mkdir(parents=True)
        model.write_bytes(b"onnx")
        monkeypatch.setenv("ORCHESTRANT_MODEL", str(tmp_path / "missing.onnx"))
        monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path / "data"))
        assert paths.default_model_path() == model

    def test_nothing_found_names_the_first_candidate(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """The error then points at the place the user most likely meant."""
        monkeypatch.setenv("ORCHESTRANT_MODEL", str(tmp_path / "missing.onnx"))
        monkeypatch.setattr(
            paths, "model_search_paths", lambda _name=None: [tmp_path / "missing.onnx"]
        )
        assert paths.default_model_path() == tmp_path / "missing.onnx"

    def test_missing_model_names_the_fetch_command(self, tmp_path: Path) -> None:
        """A checkout has no model until it is fetched, so the error says how."""
        message = paths.missing_model_message(tmp_path / "missing.onnx")
        assert str(tmp_path / "missing.onnx") in message
        assert paths.FETCH_COMMAND in message


class TestCocoClasses:
    """The class list is the hub's synced copy, read as package data."""

    def test_the_package_loads_the_eighty_classes_by_id(self) -> None:
        """Class ids index the list, so the golden tests' cat stays at 15."""
        classes = (
            files("orchestrant.yolo.core")
            .joinpath("coco-classes.txt")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        assert len(classes) == 80
        assert (classes[0], classes[15], classes[79]) == ("person", "cat", "toothbrush")


class TestLogDir:
    """A packaged install must not log into its possibly read-only install dir."""

    def test_checkout_keeps_relative_logs(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """Outside a bundle nothing changes: logs/ in the working directory."""
        monkeypatch.setattr(sys, "prefix", str(tmp_path / ".venv"))
        assert paths.default_log_dir().as_posix() == "logs"

    def test_env_wins(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        """ORCHESTRANT_LOG_DIR overrides every default."""
        monkeypatch.setenv("ORCHESTRANT_LOG_DIR", str(tmp_path / "logs"))
        assert paths.default_log_dir() == tmp_path / "logs"

    def test_bundle_logs_to_the_user_state_dir(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """LOCALAPPDATA on Windows, XDG_STATE_HOME elsewhere."""
        monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path / "data"))
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
        monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
        expected = (
            tmp_path / "local" / "OrchestrANT" / "logs"
            if sys.platform == "win32"
            else tmp_path / "state" / "orchestrant" / "logs"
        )
        assert paths.default_log_dir() == expected


class TestUserData:
    """Downloads and settings go to the user, never into the install."""

    def test_the_users_data_dir(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """LOCALAPPDATA on Windows, XDG_DATA_HOME elsewhere; the models lie below it."""
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
        monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
        expected = (
            tmp_path / "local" / "OrchestrANT"
            if sys.platform == "win32"
            else tmp_path / "data" / "orchestrant"
        )
        assert paths.user_data_dir() == expected
        assert paths.language_models_dir() == expected / "language-models"

    def test_without_the_variables_it_is_below_home(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A service may run without either variable."""
        monkeypatch.delenv("LOCALAPPDATA", raising=False)
        monkeypatch.delenv("XDG_DATA_HOME", raising=False)
        assert paths.user_data_dir().is_relative_to(Path.home())

    def test_the_env_names_the_models_folder(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """Models are large, so a user may keep them on another disk."""
        monkeypatch.setenv("ORCHESTRANT_LANGUAGE_MODELS", str(tmp_path / "models"))
        assert paths.language_models_dir() == tmp_path / "models"


class TestProfileDir:
    """The about page's profile: the package's own files, else the checkout's submodule."""

    def test_the_packages_own_comes_first(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """packaging/app.json puts it into share/orchestrant/profile."""
        profile = tmp_path / "profile"
        profile.mkdir()
        (profile / "profile.json").write_text("{}", encoding="utf-8")
        monkeypatch.setenv("ORCHESTRANT_DATA_DIR", str(tmp_path))
        assert paths.profile_dir() == profile

    def test_a_wheel_has_none(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """Installed from a wheel there is no submodule beside the package."""
        # The arm64 lane runs this suite beside the shipped bundle, which has a profile.
        monkeypatch.setattr(paths, "bundle_data_dir", lambda: None)
        monkeypatch.setattr(paths, "__file__", str(tmp_path / "pkg" / "paths.py"))
        assert paths.profile_dir() is None

    def test_the_package_carries_every_file_the_page_reads(self) -> None:
        """A missing row would leave an installed app without its owner's page."""
        root = Path(__file__).resolve().parents[2]
        rows = json.loads((root / "packaging/app.json").read_text(encoding="utf-8"))
        shipped = {row["to"] for row in rows["data"]}
        folder = "share/orchestrant/profile"
        for name in (
            "profile.json",
            "photo.jpg",
            "skills/de.json",
            "skills/en.json",
            "skills/fr.json",
        ):
            assert f"{folder}/{name}" in shipped


def test_the_shared_sentences_come_from_the_package_else_the_checkout(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A package that lost a catalogue would speak English in the middle of a German page."""
    monkeypatch.setattr(paths, "bundle_data_dir", lambda: tmp_path)
    checkout = paths.l10n_dir()
    assert checkout is None or checkout.parts[-3:] == ("ANThology", "lib", "l10n")
    (tmp_path / "l10n").mkdir()
    (tmp_path / "l10n" / "anthology_en.arb").write_text("{}", encoding="utf-8")
    assert paths.l10n_dir() == tmp_path / "l10n"


def test_the_package_carries_the_shared_sentences_of_every_language() -> None:
    """The window offers the three languages in an installed app too."""
    root = Path(__file__).resolve().parents[2]
    rows = json.loads((root / "packaging/app.json").read_text(encoding="utf-8"))
    shipped = {row["to"] for row in rows["data"]}
    for language in ("de", "en", "fr"):
        assert f"share/orchestrant/l10n/anthology_{language}.arb" in shipped
