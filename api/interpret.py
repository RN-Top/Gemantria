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


def _parse(text):
    """Pull the JSON object out of a reply."""
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < start:
        raise InterpretError("No JSON in reply")
    try:
        data = json.loads(text[start:end + 1])
    except ValueError as e:
        raise InterpretError("Bad JSON") from e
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
        "max_tokens": 4000,
        "system": SYSTEM + VOICES.get(voice, ""),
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
    except requests.RequestException as e:
        raise InterpretError(str(e)) from e
    if r.status_code != 200:
        msg = r.text[:300]
        raise InterpretError(
            f"API error {r.status_code}: {msg}"
        )
    blocks = r.json().get("content", [])
    text = "".join(
        b.get("text", "")
        for b in blocks
        if b.get("type") == "text"
    )
    return _parse(text)
