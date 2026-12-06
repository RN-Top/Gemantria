"""The Hebrew Bible word list (Strong's,
with counts from the Westminster
Leningrad Codex) and the extra terms.

Loaded once, then kept in memory.
"""

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from ciphers.methods import greek_total
from ciphers.methods import total
from data.terms import GREEK_TERMS
from data.terms import HEBREW_TERMS

FILE = Path(__file__).parent.parent / "data" / "lexicon.json"

# Little words that carry no meaning alone
PARTICLES = {
    "או", "הוא", "היא", "זה", "זאת", "דא", "דך",
    "הלז", "הא", "אם", "כי", "לא", "על", "אל",
    "את", "גם", "אשר", "כה", "הנה", "ו", "ה",
}


@lru_cache(maxsize=1)
def words():
    """List of dicts, one per Strong's entry."""
    rows = json.loads(FILE.read_text(encoding="utf-8"))
    out = []
    for r in rows:
        out.append({
            "id": r[0], "he": r[1], "say": r[2],
            "meaning": r[3], "kjv": r[4],
            "roots": r[5], "count": r[6],
            "name": r[7],
            "particle": r[1] in PARTICLES,
            "ref": r[8] if len(r) > 8 else "",
            "verse": r[9] if len(r) > 9 else "",
        })
    return out


@lru_cache(maxsize=1)
def by_id():
    return {w["id"]: w for w in words()}


@lru_cache(maxsize=16)
def by_value(method):
    """{value: [word, ...]} most used first."""
    groups = {}
    for w in words():
        v = total(w["he"], method)
        groups.setdefault(v, []).append(w)
    for v in groups:
        groups[v].sort(key=lambda w: -w["count"])
    return groups


def meaningful(ws, names=False):
    """Drop particles (and names, unless
    asked) from a word list."""
    return [
        w for w in ws
        if not w["particle"] and (names or not w["name"])
    ]


def find(he):
    """Entries spelled exactly like he."""
    return [w for w in words() if w["he"] == he]


def root_family(he, limit=8):
    """Words from the same Hebrew root.

    Strong's says which root each word comes
    from ("from H6"). Words that share a root
    with he, or come from it, are family.
    """
    mine = find(he)
    if not mine:
        return []
    # Follow the main word with this spelling
    # (Moses, not a rare word spelled alike)
    mine = [max(mine, key=lambda w: w["count"])]
    ids = {w["id"] for w in mine}
    roots = set(ids)
    for w in mine:
        roots.update(w["roots"])
    fam = [
        w for w in words()
        if w["id"] not in ids and (
            w["id"] in roots or set(w["roots"]) & roots
        )
    ]
    fam.sort(key=lambda w: -w["count"])
    return fam[:limit]


def fold(text):
    """Strong's transliteration to plain
    English letters: "Rûwth" -> "ruth".
    """
    t = unicodedata.normalize("NFD", text)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.lower()
    t = re.sub(r"[ʼʻ'`ᵉ]", "", t)
    t = t.replace("ow", "o").replace("uw", "u")
    t = t.replace("iy", "i").replace("ay", "ai")
    return t


@lru_cache(maxsize=1)
def names_by_english():
    """{plain english: Hebrew} for Bible
    names, most used spelling first."""
    out = {}
    for w in sorted(words(), key=lambda w: -w["count"]):
        if w["name"]:
            out.setdefault(fold(w["say"]), w["he"])
    return out


def hebrew_terms_by_value(method):
    groups = {}
    for he, say, meaning, group in HEBREW_TERMS:
        v = total(he, method)
        groups.setdefault(v, []).append(
            {"he": he, "say": say,
             "meaning": meaning, "group": group}
        )
    return groups


def greek_terms_by_value():
    groups = {}
    for gr, say, meaning, note in GREEK_TERMS:
        groups.setdefault(greek_total(gr), []).append(
            {"gr": gr, "say": say,
             "meaning": meaning, "note": note}
        )
    return groups
