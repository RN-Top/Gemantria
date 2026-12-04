"""Pardes interpretation through Claude.

Needs an Anthropic API key, kept in
Streamlit secrets, never in GitHub.
"""

import json

import requests

from api.prompt import SYSTEM
from api.prompt import VOICES
from api.prompt import build_evidence

URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = "claude-sonnet-5-5"
SECTIONS = ["peshat", "remez", "derash", "sod"]
EXTRAS = ["title", "opening", "counsel", "caution"]


class InterpretError(Exception):
    pass


def _s(desc):
    return {"type": "string", "description": desc}


# The reading is returned through this "form":
# the API fills its fields, so the result is
# always complete, valid data.
READING_TOOL = {
    "name": "write_reading",
    "description": "Write the finished reading.",
    "input_schema": {
        "type": "object",
        "properties": {
            "title": _s("a short name for this reading"),
            "key_word": {
                "type": "object",
                "properties": {
                    "hebrew": _s("the word in Hebrew letters"),
                    "say": _s("how to pronounce it"),
                    "meaning": _s("its meaning"),
                    "value": _s("its number"),
                    "method": _s("the way of counting"),
                    "why": _s("one or two sentences"),
                },
            },
            "key_verse": {
                "type": "object",
                "properties": {
                    "ref": _s("from the evidence"),
                    "hebrew": _s("from the evidence"),
                    "english": _s("plain English"),
                },
            },
            "opening": _s("2 to 3 sentences"),
            "peshat": _s("the plain meaning"),
            "remez": _s("the hint"),
            "derash": _s("the lesson"),
            "sod": _s("the secret"),
            "counsel": _s("2 to 4 sentences"),
            "caution": _s("one gentle sentence"),
        },
        "required": ["title", "opening", "peshat", "remez",
                     "derash", "sod", "counsel"],
    },
}


def loads(text):
    """Lenient JSON: allows line breaks inside
    strings, which models often write."""
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < start:
        raise InterpretError("No JSON in reply")
    try:
        return json.loads(text[start:end + 1], strict=False)
    except ValueError as e:
        raise InterpretError(
            "The reply was cut off or malformed."
            " Please try again."
        ) from e


def _clean(data):
    """Fill in any missing field."""
    for key in SECTIONS + EXTRAS:
        if not isinstance(data.get(key), str):
            data[key] = ""
    kv = data.get("key_verse")
    if not isinstance(kv, dict):
        kv = {}
    data["key_verse"] = {
        k: str(kv.get(k, ""))
        for k in ("ref", "hebrew", "english")
    }
    kw = data.get("key_word")
    if not isinstance(kw, dict):
        kw = {}
    data["key_word"] = {
        k: str(kw.get(k, ""))
        for k in ("hebrew", "say", "meaning",
                  "value", "method", "why")
    }
    return data


def _parse(text):
    return _clean(loads(text))


def pardes_reading(evidence, api_key,
                   model=DEFAULT_MODEL,
                   timeout=150,
                   voice="clear"):
    """Returns the reading as a dict:
    title, key_verse, opening, the four
    layers, counsel, caution.
    Raises InterpretError on failure.
    """
    body = {
        "model": model,
        "max_tokens": 8000,
        "system": SYSTEM + VOICES.get(voice, "")
        + "\n\nDeliver the reading by calling"
        " write_reading.",
        # Offered, not forced: some models refuse
        # a forced tool choice.
        "tools": [READING_TOOL],
        "tool_choice": {"type": "auto"},
        "messages": [{
            "role": "user",
            "content": build_evidence(evidence),
        }],
    }
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    try:
        r = requests.post(
            URL, json=body,
            headers=headers, timeout=timeout,
        )
        if r.status_code == 400 and "tool" in r.text:
            # The model will not take the form:
            # ask again for plain JSON instead.
            body.pop("tools", None)
            body.pop("tool_choice", None)
            body["system"] = body["system"].replace(
                "\n\nDeliver the reading by calling"
                " write_reading.", ""
            )
            r = requests.post(
                URL, json=body,
                headers=headers, timeout=timeout,
            )
    except requests.RequestException as e:
        raise InterpretError(str(e)) from e
    if r.status_code != 200:
        msg = r.text[:300]
        raise InterpretError(
            f"API error {r.status_code}: {msg}"
        )
    reply = r.json()
    blocks = reply.get("content", [])
    for b in blocks:
        if b.get("type") == "tool_use" and isinstance(
            b.get("input"), dict
        ):
            if reply.get("stop_reason") == "max_tokens":
                raise InterpretError(
                    "The reading ran too long and was"
                    " cut off. Please try again."
                )
            return _clean(b["input"])
    text = "".join(
        b.get("text", "")
        for b in blocks
        if b.get("type") == "text"
    )
    return _parse(text)
