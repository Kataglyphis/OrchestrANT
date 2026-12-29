"""Who wants to know that something changed: a page listens, a worker thread tells."""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from collections.abc import Callable


class Changes:
    """The listeners of one thing; every method is safe from any thread."""

    def __init__(self) -> None:
        """Nobody listens yet."""
        self._lock = threading.Lock()
        self._listeners: list[Callable[[], None]] = []

    def listen(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Call `listener` on every change until the returned function is called."""
        with self._lock:
            self._listeners.append(listener)

        def leave() -> None:
            with self._lock:
                if listener in self._listeners:
                    self._listeners.remove(listener)

        return leave

    def tell(self) -> None:
        """Call every listener, on this thread."""
        with self._lock:
            listeners = tuple(self._listeners)
        for listener in listeners:
            listener()
