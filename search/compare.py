"""Compare two names.

- Each name's number in all eleven ways
- Numbers they share: in the same way of
  counting (strong), or one name's count in
  one way equal to the other's in another
- Together: the two standard numbers added,
  an old way of reading a pair of names,
  and the Bible words that carry the total
- Letters they share
"""

from ciphers.methods import HEBREW_METHODS
from ciphers.methods import METHOD_NAMES
from ciphers.methods import all_totals
from ciphers.sofit import is_hebrew
from ciphers.sofit import letters_only
from ciphers.sofit import to_base
from data.number_meanings import MEANINGS
from search import lexicon as L
from search.name_index import english_name
from search.name_index import gloss
from transliteration.en_to_he import prepare_hebrew
from transliteration.variants import bible_spelling

KEYS = [m[0] for m in HEBREW_METHODS]


def spell(name):
    """(Hebrew, how it was spelled)."""
    if is_hebrew(name):
        he, _ = prepare_hebrew(name)
        return he, "typed in Hebrew"
    found = bible_spelling(name)
    if found:
        return found
    he, _ = prepare_hebrew(name, "modern")
    return he, "standard spelling"


def shared_numbers(a, b):
    """[(value, way A, way B)], same-way
    matches first."""
    ta, tb = all_totals(a), all_totals(b)
    same = [(ta[k], METHOD_NAMES[k], METHOD_NAMES[k])
            for k in KEYS if ta[k] == tb[k]]
    cross = []
    for ka in KEYS:
        for kb in KEYS:
            if ka != kb and ta[ka] == tb[kb]:
                cross.append((ta[ka], METHOD_NAMES[ka],
                              METHOD_NAMES[kb]))
    return same, cross[:8]


def words_for(value, limit=6):
    out = []
    pool = L.meaningful(
        L.by_value("hechrachi").get(value, []), names=True
    )
    # Words with a meaning first, names after
    pool = ([w for w in pool if not w["name"]]
            + [w for w in pool if w["name"]])
    for w in pool[:limit]:
        out.append({
            "hebrew": w["he"],
            "say": english_name(w) if w["name"] else w["say"],
            "meaning": "a name" if w["name"] else gloss(w, 50),
        })
    return out


def common_letters(a, b):
    la = {to_base(c) for c in letters_only(a)}
    lb = {to_base(c) for c in letters_only(b)}
    return sorted(la & lb)


def compare(name_a, he_a, name_b, he_b):
    ta, tb = all_totals(he_a), all_totals(he_b)
    together = ta["hechrachi"] + tb["hechrachi"]
    same, cross = shared_numbers(he_a, he_b)
    return {
        "a": {"name": name_a, "hebrew": he_a, "totals": ta},
        "b": {"name": name_b, "hebrew": he_b, "totals": tb},
        "same_way": same,
        "cross_way": cross,
        "together": together,
        "together_meaning": MEANINGS.get(together, ""),
        "together_words": words_for(together),
        "a_words": words_for(ta["hechrachi"], 3),
        "b_words": words_for(tb["hechrachi"], 3),
        "common_letters": common_letters(he_a, he_b),
    }
