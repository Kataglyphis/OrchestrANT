"""This folder's guard marks only its own tests and leaves no refused socket open."""

import socket
from pathlib import Path
from types import SimpleNamespace

import pytest

from . import conftest


def _item(path):
    marks = []
    return SimpleNamespace(path=path, marks=marks, add_marker=marks.append)


def test_only_the_tests_of_this_folder_may_leak():
    """The hook gets every item of the session; in the other suites a leak stays an error."""
    here = _item(Path(__file__))
    elsewhere = _item(Path(__file__).parents[1] / "test_paths.py")
    conftest.pytest_collection_modifyitems([here, elsewhere])
    assert len(here.marks) == 1
    assert elsewhere.marks == []


def test_a_refused_connection_leaves_no_open_socket():
    with socket.socket() as sock:
        with pytest.raises(conftest.NetworkAccessInATest):
            sock.connect(("127.0.0.1", 9))
        assert sock.fileno() == -1
