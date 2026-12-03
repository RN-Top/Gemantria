"""Sefaria API calls (free, no key).

Every call fails quietly and returns an
empty result, so the scroll never breaks
if Sefaria is slow or down.
"""

import re
from urllib.parse import quote

import requests

API = "https://www.sefaria.org/api"
TAGS = re.compile(r"<[^>]+>")


def _clean(text, limit=300):
    text = TAGS.sub("", str(text))
    text = " ".join(text.split())
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0]
        text += "…"
    return text


def _senses(node, out, limit):
    """Collect definitions from nested
    lexicon senses.
    """
    if len(out) >= limit:
        return
    if isinstance(node, dict):
        d = node.get("definition")
        if d:
            out.append(_clean(d))
        for s in node.get("senses", []):
            _senses(s, out, limit)
    elif isinstance(node, list):
        for s in node:
            _senses(s, out, limit)


def lexicon(word, limit=3, timeout=15):
    """Dictionary entries for a Hebrew word.

    Returns [{"headword", "lexicon",
              "definitions": [...]}, ...]
    """
    url = f"{API}/words/{quote(word)}"
    try:
        r = requests.get(
            url,
            params={"never_split": 1},
            timeout=timeout,
        )
        r.raise_for_status()
        data = r.json()
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    out = []
    for entry in data[:limit]:
        defs = []
        _senses(entry.get("content", {}), defs, 3)
        out.append({
            "headword": entry.get("headword", word),
            "lexicon": entry.get("parent_lexicon", ""),
            "definitions": defs,
        })
    return out


def english_verse(ref, timeout=15):
    """English translation of one verse,
    e.g. ref = "Genesis 1:1".
    """
    url = f"{API}/v3/texts/{quote(ref)}"
    try:
        r = requests.get(
            url,
            params={"version": "english"},
            timeout=timeout,
        )
        r.raise_for_status()
        versions = r.json().get("versions", [])
    except Exception:
        return ""
    if not versions:
        return ""
    text = versions[0].get("text", "")
    if isinstance(text, list):
        text = " ".join(str(t) for t in text)
    return _clean(text, limit=400)


def sefaria_link(ref):
    """Web link to read a verse on Sefaria."""
    return "https://www.sefaria.org/" + quote(
        ref.replace(" ", "_").replace(":", ".")
    )
