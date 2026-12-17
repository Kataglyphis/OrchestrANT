"""Qwen's tool-call templates, coder and JSON, read from a reply's text into OpenAI `tool_calls`."""

import json
import re

# Non-greedy, so several calls in one message stay separate.
FUNCTION_RE = re.compile(r"<function=([A-Za-z0-9_.-]+)\s*>(.*?)</function>", re.DOTALL)
# <parameter=NAME> VALUE </parameter>
PARAMETER_RE = re.compile(
    r"<parameter=([A-Za-z0-9_.-]+)\s*>(.*?)</parameter>", re.DOTALL
)
# The wrapper, which may or may not be closed when the model runs out of room.
TOOL_CALL_BLOCK_RE = re.compile(r"<tool_call>.*?(?:</tool_call>|$)", re.DOTALL)
# Qwen3's JSON form: one {"name", "arguments"} object per closed block.
JSON_CALL_RE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.DOTALL)
# Reasoning models emit a think block; some emit only the closing tag.
THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)


def strip_thinking(text):
    """Remove <think> pairs, then a stray </think>: Qwen3.8 distills emit one with no opener."""
    text = THINK_RE.sub("", text)
    if "<think>" not in text:
        text = text.replace("</think>", "")
    return text


def _json_call(body):
    """(name, arguments) of one JSON-form block, or None when it names no function."""
    try:
        obj = json.loads(body)
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict):
        return None
    name, args = obj.get("name"), obj.get("arguments", {})
    if not isinstance(name, str) or not name or not isinstance(args, dict):
        return None
    return name, args


def _template_calls(text):
    """(name, arguments) of each call in order: the coder form where it appears, else Qwen3's JSON form."""
    if "<function=" not in text:
        found = (_json_call(body) for body in JSON_CALL_RE.findall(text))
        return [call for call in found if call]
    # Only the template's newline: indentation in handed code is meaningful.
    return [
        (name, {p: v.strip("\n") for p, v in PARAMETER_RE.findall(body)})
        for name, body in FUNCTION_RE.findall(text)
    ]


def parse_tool_calls(text):
    """(cleaned_text, tool_calls) in OpenAI shape; parameter values pass through verbatim."""
    if not text or ("<function=" not in text and "<tool_call>" not in text):
        return strip_thinking(text or ""), []

    calls = [
        {
            "id": "call_%d" % (i + 1),
            "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)},
        }
        for i, (name, args) in enumerate(_template_calls(text))
    ]

    if not calls:
        # A call cut off mid-template: nothing to run, and its markup must not reach the user.
        return strip_thinking(TOOL_CALL_BLOCK_RE.sub("", text)).strip(), []

    cleaned = TOOL_CALL_BLOCK_RE.sub("", text)
    # A bare <function=...> without the <tool_call> wrapper goes too.
    cleaned = FUNCTION_RE.sub("", cleaned)
    return strip_thinking(cleaned).strip(), calls
