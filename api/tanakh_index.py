"""Tanakh word index for number lookups.

Sefaria's API cannot search by number,
so the app downloads the plain Hebrew
text once (from Sefaria's public export),
values every word, and caches the result.
"""

import re
from urllib.parse import quote

import requests

from ciphers.sofit import apply_sofit
from ciphers.sofit import strip_niqqud

BASE = (
    "https://storage.googleapis.com/"
    "sefaria-export/json/Tanakh"
)
VERSION = "Tanach with Text Only"

BRACES = re.compile(r"\{[^}]*\}")
TAGS = re.compile(r"<[^>]+>")
ENTITY = re.compile(r"&[a-z]+;")
NOT_HEBREW = re.compile("[^א-ת ]")


def book_url(section, book):
    parts = [section, book, "Hebrew"]
    path = "/".join(quote(p) for p in parts)
    name = quote(VERSION + ".json")
    return f"{BASE}/{path}/{name}"


def clean_verse(text):
    """Plain consonantal Hebrew words."""
    text = BRACES.sub(" ", text)
    text = TAGS.sub(" ", text)
    text = ENTITY.sub(" ", text)
    text = strip_niqqud(text)
    text = NOT_HEBREW.sub(" ", text)
    return " ".join(text.split())


def _walk(node, book, path, out):
    if isinstance(node, str):
        if node.strip():
            nums = ":".join(str(n) for n in path)
            out.append((f"{book} {nums}", node))
        return
    if isinstance(node, list):
        for i, child in enumerate(node):
            _walk(child, book, path + [i + 1], out)


def fetch_book(section, book, timeout=60):
    """[(ref, clean_verse), ...]"""
    r = requests.get(
        book_url(section, book), timeout=timeout
    )
    r.raise_for_status()
    data = r.json()
    raw = []
    _walk(data.get("text", []), book, [], raw)
    return [(ref, clean_verse(v)) for ref, v in raw]


def build_index(books, max_refs=3):
    """books: [(section, book), ...]

    Returns (words, verses, missing)
    words:  {word: [count, [refs]]}
    verses: {ref: clean verse}
    missing: books that failed to load
    """
    words = {}
    verses = {}
    missing = []
    for section, book in books:
        try:
            rows = fetch_book(section, book)
        except Exception:
            missing.append(book)
            continue
        for ref, verse in rows:
            verses[ref] = verse
            for w in verse.split():
                if len(w) < 2:
                    continue
                w = apply_sofit(w)
                entry = words.setdefault(w, [0, []])
                entry[0] += 1
                if len(entry[1]) < max_refs:
                    entry[1].append(ref)
    return words, verses, missing


def by_value(words, value_fn):
    """{value: [word, ...]} most common first."""
    groups = {}
    for w in words:
        groups.setdefault(value_fn(w), []).append(w)
    for v in groups:
        groups[v].sort(key=lambda w: -words[w][0])
    return groups
