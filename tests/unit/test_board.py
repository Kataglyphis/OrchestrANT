"""The companion board's link over a fake port: what its events change, and when a command reaches it."""

from __future__ import annotations

import queue
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import pytest

from orchestrant import oxidant
from orchestrant.pipeline import board as board_module
from orchestrant.pipeline.board import BoardLink, BoardState


if TYPE_CHECKING:
    import threading

HELLO = {
    "kind": "hello",
    "text": "ESP32-S3-EYE",
    "firmware": "1.4.0",
    "mac": "34:85:18:9a:bc:de",
    "uptime_ms": 900,
}


class _Board:
    """The bridge's Esp32Board: a queue of events, and the commands it was sent."""

    def __init__(self, path: str) -> None:
        if path == "/dev/broken":
            msg = "cannot open /dev/broken"
            raise RuntimeError(msg)
        self.path = path
        self.events: queue.Queue[dict[str, Any]] = queue.Queue()
        self.sent: list[tuple[Any, ...]] = []
        self.closed = False

    def next_event(self, timeout: float) -> dict[str, Any] | None:
        if self.closed:
            msg = "the ESP32 link is closed"
            raise ValueError(msg)
        try:
            return self.events.get(timeout=timeout)
        except queue.Empty:
            return None

    def set_led(self, *colour: int) -> None:
        self.sent.append(("led", *colour))

    def ping(self) -> None:
        self.sent.append(("ping",))

    def notify_detection(self, count: int, score: float) -> None:
        self.sent.append(("saw", count, score))

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def ports(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """The serial ports the fake bridge lists; the test changes them."""
    listed = [{"path": "/dev/ttyACM0"}, {"path": "/dev/ttyUSB0"}]
    bridge = SimpleNamespace(esp32_ports=lambda: listed, Esp32Board=_Board)
    monkeypatch.setattr(oxidant, "available", lambda: True)
    monkeypatch.setattr(oxidant, "load", lambda: bridge)
    monkeypatch.setattr(board_module, "_EVENT_WAIT", 0.05)
    return listed


def finished(worker: threading.Thread | None) -> None:
    """Wait for the link's worker."""
    assert worker is not None
    worker.join(5)
    assert not worker.is_alive()


def told(link: BoardLink, event: dict[str, Any]) -> None:
    """Let the board say `event` and wait until the link has read it."""
    changed: queue.Queue[None] = queue.Queue()
    leave = link.changes.listen(lambda: changed.put(None))
    link._board.events.put(event)  # noqa: SLF001 -- the fake port
    changed.get(timeout=5)
    leave()


def test_a_link_is_connected_once_the_board_says_hello(
    ports: list[dict[str, Any]],
) -> None:
    """An open port may belong to anything; only a board answers the handshake, and only then takes commands."""
    link = BoardLink()
    assert link.connect() is None
    finished(link.refresh())
    assert link.chosen == ports[0]["path"]
    finished(link.connect())
    port = link._board  # noqa: SLF001
    link.led(1, 2, 3)
    assert (link.open, link.state.connected, port.sent) == (True, False, [])
    told(link, HELLO)
    assert link.state == BoardState(True, "1.4.0", "34:85:18:9a:bc:de", 900)  # noqa: FBT003
    link.led(1, 2, 3, 500)
    link.ping()
    link.saw(2, 0.9)
    assert port.sent == [("led", 1, 2, 3, 500), ("ping",), ("saw", 2, 0.9)]
    finished(link.disconnect())
    assert port.closed
    assert (link.open, link.state.connected) == (False, False)
    assert link.state.firmware == "1.4.0"


@pytest.mark.usefixtures("ports")
def test_a_port_that_does_not_open_says_why() -> None:
    """The error stays until the next try, and the link can be tried again."""
    link = BoardLink()
    link.choose("/dev/broken")
    finished(link.connect())
    assert link.error == "cannot open /dev/broken"
    assert (link.open, link.busy) == (False, False)
    link.choose("/dev/ttyACM0")
    finished(link.connect())
    assert (link.open, link.error) == (True, None)
    link.close()


@pytest.mark.usefixtures("ports")
def test_a_board_pulled_out_is_disconnected_with_its_reason() -> None:
    """The reader thread's last event says it."""
    link = BoardLink()
    finished(link.refresh())
    finished(link.connect())
    told(link, HELLO)
    told(link, {"kind": "disconnected", "text": "device not configured"})
    assert (link.state.connected, link.error) == (False, "device not configured")
    link.close()


def test_a_rescan_keeps_the_choice_while_its_port_is_there(
    ports: list[dict[str, Any]],
) -> None:
    """A port that went away is no choice any more."""
    link = BoardLink()
    finished(link.refresh())
    link.choose("/dev/ttyUSB0")
    finished(link.refresh())
    assert link.chosen == "/dev/ttyUSB0"
    ports.pop()
    finished(link.refresh())
    assert link.chosen == "/dev/ttyACM0"
    ports.clear()
    finished(link.refresh())
    assert link.chosen is None


def test_each_event_changes_only_what_it_says() -> None:
    """The names are the bridge's own: one `flag` and one `value` for every kind."""
    state = BoardState().after(HELLO)
    reading = {
        "kind": "telemetry",
        "uptime_ms": 5000,
        "free_heap": 2048,
        "temperature_centi_c": 4130,
        "flag": True,
        "detection_count": 3,
    }
    state = state.after(reading)
    assert (state.uptime_ms, state.free_heap, state.detections) == (5000, 2048, 3)
    assert (state.temperature_centi_c, state.button_down) == (4130, True)
    assert not state.after({"kind": "button", "flag": False}).button_down
    assert state.after({"kind": "pong", "value": 7}).pong == 7
    seen = state.after({"kind": "camera", "value": 1, "score_permille": 873})
    assert seen.camera == (1, 873)
    assert state.after({"kind": "log", "text": "hello"}) == state


def test_without_the_bridge_nothing_is_asked(monkeypatch: pytest.MonkeyPatch) -> None:
    """The page then says that this install has no link."""
    monkeypatch.setattr(oxidant, "available", lambda: False)
    link = BoardLink()
    assert (link.available, link.refresh(), link.connect()) == (False, None, None)
    link.ping()
    link.close()
