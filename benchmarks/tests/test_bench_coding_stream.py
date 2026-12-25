"""bench_coding reads its stream as the hub's shared cases say: a whole reply keeps its parts, a broken one is errored."""

import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bench_coding as bc  # noqa: E402

CASES = json.loads(
    (
        Path(__file__).resolve().parents[2]
        / "third_party/ANTfrastructure/shared/contracts/openai-stream-lines.json"
    ).read_text(encoding="utf-8")
)["cases"]


class _Body:
    """urlopen's answer, which iterates as raw lines."""

    def __init__(self, lines):
        self.lines = [f"{line}\n".encode() for line in lines]

    def __iter__(self):
        return iter(self.lines)

    def close(self):
        pass


def _serve(monkeypatch, lines):
    monkeypatch.setattr(bc.urllib.request, "urlopen", lambda *a, **k: _Body(lines))


def _named(name):
    return next(case for case in CASES if case["name"] == name)


@pytest.mark.parametrize("case", CASES, ids=[case["name"] for case in CASES])
def test_ask_reads_every_shared_stream_case(case, monkeypatch):
    expect = case["expect"]
    _serve(monkeypatch, case["lines"])
    if "error" in expect:
        with pytest.raises((RuntimeError, TypeError)) as caught:
            bc.ask("http://x", "m", "p", 16)
        assert expect["error"] in str(caught.value)
        return
    text, ttft, _wall, _chunks, prompt, think, finish, completion, _gave_up = bc.ask(
        "http://x", "m", "p", 16
    )
    assert (text, think, finish) == (
        expect["text"],
        expect["thinking"],
        expect["finish"],
    )
    counts = [prompt, completion]
    assert (None if None in counts else counts) == expect["usage"]
    # A reply without a word has no first one.
    assert (ttft is not None) == bool(text or think)
    assert ttft is None or ttft >= 0


def test_a_reply_with_a_broken_chunk_is_errored_not_graded_on_its_rest(monkeypatch):
    # Skipped, the chunk took its text along: the model failed a task it may have solved.
    _serve(monkeypatch, _named("a chunk that is no JSON fails the stream")["lines"])
    monkeypatch.setattr(bc, "TASKS", bc.TASKS[:1])
    report = bc.evaluate("http://x", "m", "lbl", 100, warmup=False)
    assert (report["errored"], report["total"], report["wrong"]) == (1, 0, 0)
    assert "unreadable stream chunk" in report["results"][0]["detail"]
