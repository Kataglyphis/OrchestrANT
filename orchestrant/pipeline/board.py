"""The ESP32-S3 companion board on a USB port: OxidANT's link behind one state that every window shows."""

from __future__ import annotations

import threading
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from orchestrant import oxidant
from orchestrant.pipeline.changes import Changes


if TYPE_CHECKING:
    from collections.abc import Callable

# How long the link's thread waits for an event before it looks whether it was closed, in seconds.
_EVENT_WAIT = 0.5


@dataclass(frozen=True)
class BoardState:
    """What the board said last; None and 0 are what it has not said yet."""

    connected: bool = False
    firmware: str | None = None
    mac: str | None = None
    uptime_ms: int | None = None
    free_heap: int | None = None
    temperature_centi_c: int | None = None
    button_down: bool = False
    detections: int = 0
    pong: int = 0
    # The board's own camera: hits and the best score in permille; None before its first report.
    camera: tuple[int, int] | None = None

    def after(self, event: dict[str, Any]) -> BoardState:
        """The state once `event` came."""
        changed: dict[str, Any] = {}
        match event["kind"]:
            case "hello":
                known = ("firmware", "mac", "uptime_ms")
                changed = {name: event.get(name) for name in known}
                changed["connected"] = True
            case "telemetry":
                known = ("uptime_ms", "free_heap", "temperature_centi_c")
                changed = {name: event.get(name) for name in known}
                changed["button_down"] = event.get("flag", False)
                changed["detections"] = event.get("detection_count", self.detections)
            case "pong":
                changed["pong"] = event.get("value", 0)
            case "camera":
                hits = event.get("value", 0), event.get("score_permille", 0)
                changed["camera"] = hits
            case "button":
                changed["button_down"] = event.get("flag", False)
            case "disconnected":
                changed["connected"] = False
        return replace(self, **changed)


class BoardLink:
    """The serial ports, the chosen one and the link over it; `changes` tells when any of it changed."""

    def __init__(self) -> None:
        """Nothing is asked before :meth:`refresh`."""
        self.changes = Changes()
        self.available = oxidant.available()
        self.ports: list[dict[str, Any]] = []
        self.chosen: str | None = None
        self.state = BoardState()
        self.error: str | None = None
        self.busy = False
        self._lock = threading.Lock()
        self._board: Any = None
        self._listener: threading.Thread | None = None

    @property
    def open(self) -> bool:
        """Whether a serial link is open, answered or not."""
        return self._board is not None

    def _work(self, task: Callable[[], None]) -> threading.Thread | None:
        """Run `task` on a thread, one at a time; what it raises is the error shown."""
        with self._lock:
            if self.busy:
                return None
            self.busy = True
            self.error = None

        def run() -> None:
            try:
                task()
            except (RuntimeError, ValueError, OSError) as exc:
                self.error = str(exc)
            finally:
                self.busy = False
                self.changes.tell()

        worker = threading.Thread(target=run, name="board", daemon=True)
        worker.start()
        self.changes.tell()
        return worker

    def refresh(self) -> threading.Thread | None:
        """List the serial ports again; an Espressif board is chosen before another adapter."""
        return self._work(self._list) if self.available else None

    def _list(self) -> None:
        self.ports = list(oxidant.load().esp32_ports())
        paths = [port["path"] for port in self.ports]
        if self.chosen not in paths:
            # The bridge lists Espressif's boards first.
            self.chosen = paths[0] if paths else None

    def choose(self, path: str) -> None:
        """Take another port for the next link."""
        self.chosen = path
        self.changes.tell()

    def connect(self) -> threading.Thread | None:
        """Open the chosen port; the board's `hello` makes it connected."""
        return self._work(self._connect) if self.chosen else None

    def _connect(self) -> None:
        self._close()
        board = oxidant.load().Esp32Board(self.chosen)
        self.state = BoardState()
        self._board = board
        self._listener = threading.Thread(
            target=self._listen, args=(board,), name="board-events", daemon=True
        )
        self._listener.start()

    def _listen(self, board: Any) -> None:  # noqa: ANN401 -- the bridge's Esp32Board
        while self._board is board:
            try:
                event = board.next_event(_EVENT_WAIT)
            except (RuntimeError, ValueError):
                # Closed under the wait.
                return
            if event is None or self._board is not board:
                continue
            self.state = self.state.after(event)
            if event["kind"] == "disconnected":
                self.error = event.get("text")
            self.changes.tell()

    def _close(self) -> None:
        board, self._board = self._board, None
        if board is None:
            return
        board.close()
        # The port is free once the last wait on it ended.
        if self._listener is not None:
            self._listener.join(2 * _EVENT_WAIT)

    def disconnect(self) -> threading.Thread | None:
        """Close the link."""

        def close() -> None:
            self._close()
            self.state = replace(self.state, connected=False)

        return self._work(close)

    def _tell_board(self, command: Callable[[Any], object]) -> None:
        board = self._board
        if board is None or not self.state.connected:
            return
        try:
            command(board)
        except (RuntimeError, ValueError) as exc:
            self.error = str(exc)
            self.changes.tell()

    def led(self, red: int, green: int, blue: int, blink_ms: int = 0) -> None:
        """Show a colour on the board's LED, blinking with a period unless that is 0."""
        self._tell_board(lambda board: board.set_led(red, green, blue, blink_ms))

    def ping(self) -> None:
        """Ask for a `pong`."""
        self._tell_board(lambda board: board.ping())

    def saw(self, count: int, score: float) -> None:
        """Flash the LED for a detection; OxidANT throttles what reaches the board."""
        self._tell_board(lambda board: board.notify_detection(count, score))

    def close(self) -> None:
        """Close the link as the program ends."""
        self._close()
