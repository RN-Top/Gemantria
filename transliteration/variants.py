"""Every reasonable spelling of a name.

English names have no single Hebrew
spelling. This lists the usual ways, so
the user can pick the right one:
1. The Bible's own spelling, if the
   name is a Bible name.
2. The engine's spelling, both styles.
3. Shorter forms with fewer vowel
   letters (vav, yod), as older Hebrew
   often wrote them.
"""

from ciphers.sofit import apply_sofit
from ciphers.sofit import is_hebrew
from ciphers.sofit import to_base
from data.names import BIBLE
from transliteration.en_to_he import prepare_hebrew

# "Michael (angel)" is found as "michael"
BIBLE_BY_NAME = {
    en.split(" (")[0].lower(): he
    for en, he in BIBLE
}


def _drop_inner(word, letters):
    """Drop given letters inside a word
    (never the first or last letter).
    """
    base = to_base(word)
    if len(base) < 3:
        return word
    inner = [c for c in base[1:-1] if c not in letters]
    return apply_sofit(base[0] + "".join(inner) + base[-1])


def defective(word):
    """Drop both inner vav and yod."""
    return _drop_inner(word, "וי")


def _shorter(text):
    """(spelling, how) shorter forms."""
    out = []
    for letters, how in (
        ("י", "without inner yod"),
        ("ו", "without inner vav"),
        ("וי", "without inner vav or yod"),
    ):
        sp = " ".join(
            _drop_inner(w, letters) for w in text.split()
        )
        out.append((sp, how))
    return out


def hebrew_spellings(name):
    """[(spelling, how), ...] without repeats."""
    found = []

    def add(sp, how):
        sp = " ".join(sp.split())
        if sp and sp not in [f[0] for f in found]:
            found.append((sp, how))

    if is_hebrew(name):
        sp, _ = prepare_hebrew(name)
        add(sp, "as typed")
        for s, how in _shorter(sp):
            add(s, how)
        return found

    words = name.lower().split()
    if all(w in BIBLE_BY_NAME for w in words):
        add(" ".join(BIBLE_BY_NAME[w] for w in words),
            "as written in the Bible")

    for style in ("hebraic", "modern"):
        sp, _ = prepare_hebrew(name, style)
        add(sp, f"{style} style")
        for s, how in _shorter(sp):
            add(s, f"{style} style, {how}")
    return found
