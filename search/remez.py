"""Remez: ranked hints for a reading.

Instead of loose same-number words, find
the connections a traditional reader
would weigh most, strongest first:

1. classical - a link the tradition itself
   taught (Talmud, Ba'al HaTurim, ...)
2. root      - words from the same Hebrew
   root: a real kinship of meaning
3. mirror    - the word read backward is
   itself a word of the Bible
4. temurah   - the same letters rearranged
   into another Bible word
5. agree     - a different Bible word that
   matches in two or more ways of counting
6. number    - a common Bible word with the
   same standard number

Each hint says how common its number is,
so a reader can tell a rare link from one
of hundreds.
"""

from ciphers.hippukh import reverse_hebrew
from ciphers.methods import METHOD_NAMES
from ciphers.methods import total
from ciphers.sofit import letters_only
from ciphers.sofit import to_base
from data.classical import CLASSICAL
from search import lexicon as L
from search.name_index import english_name
from search.name_index import gloss

# Ways of counting used to test agreement
AGREE_METHODS = [
    "hechrachi", "gadol", "siduri", "milui",
    "atbash", "albam", "hakadmi",
]


def _hint(kind, w, why, methods=None, value=None):
    is_term = "id" not in w
    return {
        "kind": kind,
        "hebrew": w["he"],
        "say": (english_name(w) if w.get("name")
                else w["say"]),
        "meaning": w["meaning"] if is_term else gloss(w, 80),
        "root": "" if is_term else _root_note(w),
        "times_in_bible": None if is_term else w["count"],
        "counting": methods or [],
        "value": value,
        "why": why,
    }


def _root_note(w):
    if not w["roots"]:
        return ""
    root = L.by_id().get(w["roots"][0])
    if not root:
        return ""
    return f"from {root['he']} ({gloss(root, 40)})"


def classical(spelling):
    out = []
    value = total(spelling, "hechrachi")
    words = set(spelling.split())
    for a, b, v, source in CLASSICAL:
        if v == value or a in words or b in words:
            out.append({
                "kind": "classical",
                "hebrew": f"{a} = {b}",
                "value": v,
                "why": source,
            })
    return out


def roots(spelling, limit=4):
    out = []
    for word in spelling.split():
        for w in L.root_family(word, limit):
            if w["particle"]:
                continue
            out.append(_hint(
                "root", w,
                f"shares a Hebrew root with {word}",
            ))
    return out[:limit]


def _term(he):
    """A Jewish term spelled he, as a hint
    word (terms come before Strong's)."""
    from data.terms import HEBREW_TERMS
    for t, say, meaning, group in HEBREW_TERMS:
        if t == he:
            return {"he": t, "say": say, "meaning": meaning,
                    "roots": [], "count": 0}
    return None


def mirror(spelling):
    out = []
    for word in spelling.split():
        back = reverse_hebrew(word)
        if back == word:
            continue
        term = _term(back)
        if term:
            out.append(_hint(
                "mirror", term,
                f"{word} read backward is {back}",
            ))
            continue
        for w in L.meaningful(L.find(back), names=True)[:1]:
            out.append(_hint(
                "mirror", w,
                f"{word} read backward is {back}",
            ))
    return out


def _letters(text):
    return sorted(to_base(c) for c in letters_only(text))


def temurah(spelling, limit=3):
    """Same letters, another order."""
    mine = _letters(spelling)
    out = []
    pool = L.by_value("hechrachi").get(
        total(spelling, "hechrachi"), []
    )
    for w in L.meaningful(pool, names=True):
        if w["he"] != spelling and _letters(w["he"]) == mine:
            out.append(_hint(
                "temurah", w,
                "the same letters in another order"
                " (temurah, the old art of"
                " rearranging letters)",
            ))
    return out[:limit]


def agree(spelling, limit=5):
    """Different words (not rearrangements)
    matching in 2+ ways of counting."""
    hits = {}
    mine = _letters(spelling)
    for m in AGREE_METHODS:
        v = total(spelling, m)
        for w in L.meaningful(L.by_value(m).get(v, [])):
            if w["he"] == spelling or _letters(w["he"]) == mine:
                continue
            hits.setdefault(w["id"], set()).add(m)
    ranked = [
        (len(ms), L.by_id()[i]["count"], i, ms)
        for i, ms in hits.items() if len(ms) >= 2
    ]
    ranked.sort(reverse=True)
    out = []
    for n, _, i, ms in ranked[:limit]:
        names = [METHOD_NAMES[m] for m in AGREE_METHODS if m in ms]
        out.append(_hint(
            "agree", L.by_id()[i],
            f"matches in {n} ways of counting",
            names,
        ))
    return out


def same_number(spelling, limit=5):
    v = total(spelling, "hechrachi")
    pool = L.meaningful(L.by_value("hechrachi").get(v, []))
    pool = [w for w in pool if w["he"] != spelling]
    out = []
    for w in pool[:limit]:
        h = _hint("number", w, f"same standard number, {v}",
                  ["Mispar Hechrachi"], v)
        h["words_with_this_number"] = len(pool)
        out.append(h)
    return out


def hints(spelling, limit=12):
    """All hints, strongest first."""
    ordered = (
        classical(spelling)
        + roots(spelling)
        + mirror(spelling)
        + temurah(spelling)
        + agree(spelling)
        + same_number(spelling)
    )
    seen = set()
    out = []
    for h in ordered:
        key = h["hebrew"]
        if key in seen:
            continue
        seen.add(key)
        out.append(h)
    return out[:limit]
