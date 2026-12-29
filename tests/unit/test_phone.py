"""OrchestrANT on Android: it starts without numpy, OpenCV and psutil, and its photo page asks OxidANT alone."""

from __future__ import annotations

import subprocess
import sys
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import pytest


pytest.importorskip("flet", reason="the frontend extra")

from orchestrant import oxidant, phone
from orchestrant.pipeline.ui import app_view
from orchestrant.yolo.memory import Memory


if TYPE_CHECKING:
    from collections.abc import Iterator

# What no wheel for Android has, and what the desktop's window needs beside them.
ABSENT = ("cv2", "matplotlib", "numpy", "onnxruntime", "psutil", "uvicorn")


def test_the_app_starts_without_what_a_phone_lacks() -> None:
    """One import at the top of a shared module would end the app before its first page."""
    code = (
        "import sys\n"
        f"sys.modules.update(dict.fromkeys({ABSENT!r}))\n"
        "import orchestrant.phone\n"
    )
    ran = subprocess.run(  # noqa: S603 -- this interpreter and the line above
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )
    assert ran.returncode == 0, ran.stderr


class _Bridge:
    """The bridge as a phone has it: no serial ports, and a reader for pictures."""

    __version__ = "3.0.0"

    def __init__(self) -> None:
        self.asked: list[Any] = []

    def read_picture(self, picture: bytes) -> tuple[bytes, int, int]:
        if picture != b"photo":
            message = "this file holds no picture that can be read here"
            raise ValueError(message)
        return bytes(8), 2, 1

    def Detector(self, model: str, device: str) -> SimpleNamespace:  # noqa: N802 -- the bridge's name
        self.asked.append((model, device))
        return SimpleNamespace(
            detect=self.detect,
            device=device,
            backend="tract",
            execution_provider="cpu",
            fallback_reason=None,
        )

    def detect(self, *told: object) -> list[tuple[float, ...]]:
        self.asked.append(told)
        return [(0.0, 0.0, 1.0, 1.0, 0.9, 15)]

    def DetectionHistory(self, *ran_on: str) -> SimpleNamespace:  # noqa: N802 -- the bridge's name
        return SimpleNamespace(ran_on=ran_on)


@pytest.fixture
def bridge(monkeypatch: pytest.MonkeyPatch) -> Iterator[_Bridge]:
    """The phone's bridge in place of this machine's."""
    native = _Bridge()
    monkeypatch.setattr(oxidant, "load", lambda: native)
    monkeypatch.setattr(oxidant, "available", lambda: True)
    phone.parts.cache_clear()
    yield native
    phone.parts.cache_clear()


def test_a_photo_goes_through_oxidant_alone(bridge: _Bridge) -> None:
    """The file itself is shown; its pixels and their size reach the detector as OxidANT read them."""
    photo = phone.parts().look(b"photo")
    assert (photo.jpeg, photo.size) == (b"photo", (2, 1))
    assert photo.boxes == [[0.0, 0.0, 1.0, 1.0, "cat", 0.9]]
    assert bridge.asked[1:] == [(bytes(8), 2, 1, phone.CONF)]


def test_a_file_that_is_no_picture_is_told_in_oxidants_words(bridge: _Bridge) -> None:
    """The page shows a ValueError's text."""
    with pytest.raises(ValueError, match="no picture"):
        phone.parts().look(b"text")
    assert len(bridge.asked) == 1


def test_the_agent_learns_that_a_phone_has_no_board(bridge: _Bridge) -> None:
    """The bridge is there, its serial ports are not."""
    del bridge
    tools = phone.parts().tools
    assert isinstance(tools, Memory)
    assert '"available": false' in tools.answer("esp32_status", "{}")


def test_the_phones_pages_need_no_running_camera(bridge: _Bridge) -> None:
    """The camera page is the photo page, also after a button asked for the camera."""
    del bridge
    view = app_view.AppView(
        app_view.flet.Container(), language="en", parts=phone.parts(), live=False
    )
    assert [place.name for place in view.places] == ["Camera", "Assistant", "About me"]
    view.show("Camera")
    assert view._shown is view.photo  # noqa: SLF001 -- which page is up is private
    assert view.photo.stage.on_camera is None
