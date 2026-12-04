"""Every reasonable spelling of a name.

English names have no single Hebrew
spelling. This lists the usual ways, so
a tester can show how many spellings
reach a number, not just the one that
happens to fit.
"""

from ciphers.sofit import apply_sofit
from ciphers.sofit import is_hebrew
from ciphers.sofit import to_base
from transliteration.en_to_he import prepare_hebrew

# Vowel letters that may be left out
# inside a word ("defective" spelling)
MATRES = "וי"


def defective(word):
    """Drop inner vav/yod vowel letters."""
    base = to_base(word)
    if len(base) < 3:
        return word
    inner = [c for c in base[1:-1] if c not in MATRES]
    return apply_sofit(base[0] + "".join(inner) + base[-1])


def _phrase_defective(text):
    return " ".join(defective(w) for w in text.split())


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
        add(_phrase_defective(sp), "fewer vowel letters")
        return found

    for style in ("hebraic", "modern"):
        sp, _ = prepare_hebrew(name, style)
        add(sp, f"{style} style")
        add(
            _phrase_defective(sp),
            f"{style} style, fewer vowel letters",
        )
    return found
