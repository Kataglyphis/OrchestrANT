"""The hub's shared tool-call answers and streams, replayed through answers.py (ANTfrastructure CON308)."""

import json
from collections.abc import Callable
from pathlib import Path

import pytest

from orchestrant.benchmark.answers import (
    Reply,
    from_text,
    read_stream,
    stream_chunks,
    usage_counts,
)


CONTRACTS = (
    Path(__file__).resolve().parents[3] / "third_party/ANTfrastructure/shared/contracts"
)
DOC = json.loads((CONTRACTS / "openai-tool-calls.json").read_text(encoding="utf-8"))


def _done(lines: list[str]) -> bool:
    """Whether [DONE] arrived: stream_chunks ends there, so a line after it is left unread."""
    tail = iter([*lines, 'data: {"sentinel": true}'])
    return not any(chunk.get("sentinel") for chunk in stream_chunks(tail))


def _outcome(read: Callable[..., Reply], given: object, expect: dict) -> dict:
    """What `read` makes of `given` in the file's terms; an expected error is matched as a substring."""
    if "error" in expect:
        with pytest.raises((RuntimeError, TypeError)) as caught:
            read(given)
        assert expect["error"] in str(caught.value), caught.value
        return {"error": expect["error"]}
    reply = read(given)
    return {
        "text": reply.content,
        "thinking": reply.reasoning,
        "finish": reply.finish_reason,
        "usage": usage_counts(reply.usage),
        "tool_calls": reply.tool_calls,
    }


@pytest.mark.parametrize(
    "case", DOC["answers"], ids=[c["name"] for c in DOC["answers"]]
)
def test_every_shared_whole_answer_keeps_its_calls(case: dict) -> None:
    """from_text gives each shared answer's text, finish and every call in order, or the error."""
    assert _outcome(from_text, case["body"], case["expect"]) == case["expect"]


@pytest.mark.parametrize("case", DOC["stream"], ids=[c["name"] for c in DOC["stream"]])
def test_every_shared_stream_joins_its_calls(case: dict) -> None:
    """read_stream joins each shared stream's call deltas by index, or raises the file's error."""
    got = _outcome(read_stream, case["lines"], case["expect"])
    if "error" not in got:
        got["done"] = _done(case["lines"])
    assert got == case["expect"]


def test_the_file_still_holds_its_cases() -> None:
    """A shrunk hub file would pass the replays above with fewer cases."""
    assert len(DOC["answers"]) >= 6
    assert len(DOC["stream"]) >= 5
