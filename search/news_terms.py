"""Signs, step 2: count the words of the
news, here in the app (never by the AI).

Every key word is spelled in Hebrew (Bible
spelling first, then the standard rules,
then shorter forms) and counted two ways.
A word "hits" when a spelling reaches the
seeker's number.
"""

from ciphers.methods import total
from ciphers.sofit import clean_hebrew
from ciphers.sofit import is_hebrew
from transliteration.variants import hebrew_spellings

# Ways of counting used for news words
METHODS = {
    "hechrachi": "standard count",
    "gadol": "end letters counted high",
}

# How much to trust each kind of spelling
STRENGTH = {
    "the Hebrew word": 3,
    "the Hebrew name": 3,
    "as written in the Bible": 3,
    "a Bible name (Strong's)": 3,
    "modern style": 2,
    "hebraic style": 1,
}


def _strength(how):
    """Bible spelling 3, standard 2, Hebraic
    1; a shortened spelling counts 1 less."""
    base = 0
    for key, s in STRENGTH.items():
        if how.startswith(key):
            base = s
    if "fewer vowel letters" in how:
        base -= 1
    return base


def _spellings(word, hebrew):
    """The real Hebrew word first (when the
    search gave one), then name spellings."""
    out = []
    he = clean_hebrew(hebrew or "")
    if he and is_hebrew(he):
        out.append((he, "the Hebrew word"))
    for sp, how in hebrew_spellings(word):
        if sp not in [o[0] for o in out]:
            out.append((sp, how))
    return out


def count_word(word, number, hebrew=None):
    """All spellings of one word, with values.
    Returns (rows, best_hit or None).
    """
    rows = []
    best = None
    for sp, how in _spellings(word, hebrew):
        for m, label in METHODS.items():
            v = total(sp, m)
            if m != "hechrachi" and v == total(sp, "hechrachi"):
                continue
            row = {"spelling": sp, "how": how,
                   "method": label, "value": v,
                   "hit": v == number}
            rows.append(row)
            if row["hit"]:
                s = _strength(how) - (m != "hechrachi")
                if best is None or s > best["strength"]:
                    best = dict(row, strength=s)
    return rows, best


def score_story(story, number):
    """Adds counted words and hits to a story."""
    words = []
    for kw in story.get("key_words", [])[:10]:
        if isinstance(kw, dict):
            w = str(kw.get("word", "")).strip()
            he = str(kw.get("hebrew", "")).strip()
        else:
            w, he = str(kw).strip(), ""
        if not w:
            continue
        rows, best = count_word(w, number, he)
        first = rows[0] if rows else None
        words.append({
            "word": w,
            "spelling": first["spelling"] if first else "",
            "value": first["value"] if first else 0,
            "hit": best,
        })
    nums = []
    for n in story.get("numbers", []):
        try:
            nums.append(float(n))
        except (TypeError, ValueError):
            pass
    out = dict(story)
    out["counted"] = words
    out["word_hits"] = [w for w in words if w["hit"]]
    out["number_hit"] = float(number) in nums
    best = max([w["hit"]["strength"] for w in out["word_hits"]],
               default=-1)
    out["score"] = best + (2 if out["number_hit"] else 0)
    return out


def score_all(stories, number):
    scored = [score_story(s, number) for s in stories]
    scored.sort(key=lambda s: -s["score"])
    return scored
