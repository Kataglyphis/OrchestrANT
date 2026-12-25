"""Suite-wide guards: tests run offline, reaching only listeners they bind themselves (loopback included)."""

import os
import pathlib
import socket

import pytest


_HERE = pathlib.Path(__file__).resolve().parent

# The two modules that talk to a live server on purpose; both skip when nothing answers.
_LIVE_ENDPOINT_MODULES = {"test_harness_against_ollama.py", "test_v1_api.py"}

# Ports bound by this process: a stub server a test started itself.
_OWN_PORTS = set()
_REAL_BIND = socket.socket.bind


def _recording_bind(self, address):
    _REAL_BIND(self, address)
    try:
        _OWN_PORTS.add(self.getsockname()[1])
    except OSError:  # a non-IP socket has no port
        pass


socket.socket.bind = _recording_bind


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "inference: tests that require model inference (slow, needs model loaded)",
    )


class NetworkAccessInATest(RuntimeError):
    """A test tried to reach a server it did not start."""


@pytest.fixture(autouse=True)
def host_load(monkeypatch):
    """Record hostload.load_snapshot() calls (seconds, lane) instead of sleeping through a real window."""
    from orchestrant.benchmark import hostload

    taken = []

    def fake(seconds=3, lane=None):
        taken.append({"seconds": seconds, "lane": lane})
        return {
            "busy_cores": 0.2,
            "lane_cores": None,
            "other_cores": 0.2,
            "seconds": 0.0,
            "cpus": 8,
            "note": "stubbed by conftest",
        }

    monkeypatch.setattr(hostload, "load_snapshot", fake)
    return taken


@pytest.fixture(autouse=True)
def no_interop(monkeypatch):
    """Refuse powershell.exe through WSL interop unless a test stubs it itself."""
    from orchestrant.benchmark import winhost

    def refuse(argv, timeout):
        msg = f"a test ran {argv[0]} through WSL interop; stub winhost._run"
        raise RuntimeError(msg)

    monkeypatch.setattr(winhost, "_run", refuse)


@pytest.fixture(autouse=True)
def no_network(request, monkeypatch):
    if os.path.basename(str(request.node.fspath)) in _LIVE_ENDPOINT_MODULES:
        return
    if request.node.get_closest_marker("inference"):
        return
    real_connect = socket.socket.connect

    def guarded(self, address):
        port = address[1] if isinstance(address, tuple) and len(address) > 1 else None
        if port in _OWN_PORTS:
            return real_connect(self, address)
        # Not an OSError, so socket.create_connection would not close it either.
        self.close()
        raise NetworkAccessInATest(
            f"{request.node.nodeid} tried to connect to {address!r}, which no "
            f"test in this process is listening on. These tests run offline: "
            f"monkeypatch the request function (urlopen, or orchestrant.benchmark.client.post_json), "
            f"or bind your own stub server. If it genuinely needs a real "
            f"backend, mark it @pytest.mark.inference."
        )

    monkeypatch.setattr(socket.socket, "connect", guarded)


def pytest_collection_modifyitems(items):
    marker = pytest.mark.filterwarnings(
        "ignore::ResourceWarning",
        "ignore::pytest.PytestUnraisableExceptionWarning",
    )
    for item in items:
        # The hook gets the whole session's items; the other suites keep their ResourceWarning errors.
        if _HERE in item.path.parents:
            item.add_marker(marker)
