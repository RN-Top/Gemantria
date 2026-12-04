"""Find names that count to a number.

Bible names use their real Hebrew
spelling. Other names try every usual
spelling, and report how many of them
reach the number.
"""

from ciphers.methods import greek_total
from ciphers.methods import total
from data.names import BIBLE
from data.names import FIRST
from data.names import HISTORY
from transliteration.en_to_gr import prepare_greek
from transliteration.variants import hebrew_spellings

# label shown -> method key
METHODS = {
    "Standard count": "hechrachi",
    "End letters count high": "gadol",
    "Greek count": "greek",
}


def bible_hits(target, method):
    """[(english, hebrew)] that reach it."""
    if method == "greek":
        return []
    return [
        (en, he) for en, he in BIBLE
        if total(he, method) == target
    ]


def name_hits(names, target, method):
    """[(english, [spellings that hit],
    spellings tried)]
    """
    out = []
    for name in names:
        if method == "greek":
            gr, _ = prepare_greek(name)
            tried = [gr]
            hits = [gr] if greek_total(gr) == target else []
        else:
            tried = [s for s, _ in hebrew_spellings(name)]
            hits = [
                s for s in tried
                if total(s, method) == target
            ]
        if hits:
            out.append((name, hits, len(tried)))
    return out


def search(target, method):
    """All three groups for one number."""
    return {
        "bible": bible_hits(target, method),
        "history": name_hits(HISTORY, target, method),
        "first": name_hits(FIRST, target, method),
    }
