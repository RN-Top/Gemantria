"""Gematria cipher suite.

Hebrew: Hechrachi, Gadol, Katan, Siduri,
Atbash, Albam, Avgad, Milui, Ne'elam,
Hakadmi, Kolel. Greek: Milesian isopsephy.
"""

from ciphers import greek_letters as GR
from ciphers import hebrew_letters as HE
from ciphers.sofit import apply_sofit
from ciphers.sofit import letters_only
from ciphers.sofit import to_base
from ciphers.substitution_maps import ALBAM
from ciphers.substitution_maps import ATBASH
from ciphers.substitution_maps import AVGAD
from ciphers.milui import HAKADMI
from ciphers.milui import MILUI
from ciphers.milui import NEELAM

# (key, name, Hebrew name, short note)
HEBREW_METHODS = [
    ("hechrachi", "Mispar Hechrachi",
     "מספר הכרחי", "Each letter's usual number"),
    ("gadol", "Mispar Gadol",
     "מספר גדול", "End-of-word letters count higher"),
    ("katan", "Mispar Katan",
     "מספר קטן", "Zeros dropped: 400 counts as 4"),
    ("siduri", "Mispar Siduri",
     "מספר סידורי", "Place in the alphabet, 1 to 22"),
    ("atbash", "Atbash",
     "את״בש", "Alphabet flipped end to end"),
    ("albam", "Albam",
     "אל״בם", "Alphabet folded in half"),
    ("avgad", "Avgad",
     "אב״גד", "Each letter moved one place on"),
    ("milui", "Mispar Milui",
     "מספר מילוי",
     "Each letter's name spelled out, then"
     " counted: Aleph counts as 111"),
    ("neelam", "Mispar Ne'elam",
     "מספר נעלם",
     "The hidden part: the spelled-out name"
     " minus the letter itself"),
    ("hakadmi", "Mispar Hakadmi",
     "מספר הקדמי",
     "Each letter also counts every letter"
     " before it"),
    ("kolel", "Im HaKolel",
     "עם הכולל",
     "The usual count plus 1 for the word"
     " as a whole"),
]

METHOD_NAMES = {m[0]: m[1] for m in HEBREW_METHODS}

SWAPS = {
    "atbash": ATBASH,
    "albam": ALBAM,
    "avgad": AVGAD,
}


def swapped_letter(c, method):
    """Letter after Atbash/Albam swap.
    Other methods return the letter as is.
    """
    if method not in SWAPS:
        return c
    return SWAPS[method][to_base(c)]


def letter_value(c, method):
    base = to_base(c)
    if method == "hechrachi":
        return HE.STANDARD[base]
    if method == "gadol":
        if c in HE.FINAL_GADOL:
            return HE.FINAL_GADOL[c]
        return HE.STANDARD[base]
    if method == "katan":
        return HE.KATAN[base]
    if method == "siduri":
        return HE.ORDINAL[base]
    if method in SWAPS:
        return HE.STANDARD[SWAPS[method][base]]
    if method == "milui":
        return MILUI[base]
    if method == "neelam":
        return NEELAM[base]
    if method == "hakadmi":
        return HAKADMI[base]
    if method == "kolel":
        # +1 is added once, in total()
        return HE.STANDARD[base]
    raise ValueError("unknown method")


def breakdown(text, method):
    """List of (letter, shown_letter, value)."""
    out = []
    for c in letters_only(text):
        shown = swapped_letter(c, method)
        out.append((c, shown, letter_value(c, method)))
    return out


def total(text, method):
    parts = breakdown(text, method)
    value = sum(v for _, _, v in parts)
    if method == "kolel" and parts:
        value += 1
    return value


def all_totals(text):
    """{method_key: total} for Hebrew."""
    return {
        key: total(text, key)
        for key, _, _, _ in HEBREW_METHODS
    }


def swapped_text(text, method):
    """Whole phrase after Atbash/Albam,
    with final forms re-set.
    """
    out = []
    for c in to_base(text):
        if c in HE.STANDARD:
            out.append(swapped_letter(c, method))
        else:
            out.append(c)
    return apply_sofit("".join(out))


def digital_root(n):
    """Repeated digit sum: 466 -> 7."""
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n


def greek_breakdown(text):
    """List of (letter, value) for Greek."""
    out = []
    for c in GR.letters_only(text):
        out.append((c, GR.VALUES[c]))
    return out


def greek_total(text):
    return sum(v for _, v in greek_breakdown(text))
