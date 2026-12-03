"""Traditional lore of the letters.

Two old layers only:
- Sefer Yetzirah's three groups of
  letters (mothers, doubles, simples).
- The meaning of each letter's name
  (Aleph = ox, Bet = house, ...).
"""

from ciphers.hebrew_letters import NAMES
from ciphers.sofit import letters_only
from ciphers.sofit import to_base

# Sefer Yetzirah ch. 1-3
MOTHERS = "אמש"      # air, water, fire
DOUBLES = "בגדכפרת"  # two sounds each
MOTHER_ELEMENT = {
    "א": "air",
    "מ": "water",
    "ש": "fire",
}

# What each letter's name means
NAME_MEANING = {
    "א": "ox",
    "ב": "house",
    "ג": "camel",
    "ד": "door",
    "ה": "window, or 'behold'",
    "ו": "hook, nail",
    "ז": "weapon",
    "ח": "fence",
    "ט": "coil, or 'good'",
    "י": "hand",
    "כ": "palm of the hand",
    "ל": "ox-goad, or 'to learn'",
    "מ": "water",
    "נ": "fish",
    "ס": "support",
    "ע": "eye",
    "פ": "mouth",
    "צ": "fishhook",
    "ק": "back of the head",
    "ר": "head",
    "ש": "tooth",
    "ת": "mark, sign",
}


def letter_group(c):
    b = to_base(c)
    if b in MOTHERS:
        return "mother letter (" + MOTHER_ELEMENT[b] + ")"
    if b in DOUBLES:
        return "double letter"
    return "simple letter"


def lore(text):
    """One entry per letter, in order."""
    out = []
    for c in letters_only(text):
        b = to_base(c)
        out.append({
            "letter": c,
            "name": NAMES[b],
            "name_means": NAME_MEANING[b],
            "sefer_yetzirah": letter_group(c),
        })
    return out
