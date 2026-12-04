"""Milui: the letters spelled out in full.

Each letter is written as its own name
(Aleph = אלף) and the name is counted.
Some names have more than one traditional
spelling; these are the common ones.
"""

from ciphers.hebrew_letters import ALEPH_BET
from ciphers.hebrew_letters import STANDARD
from ciphers.sofit import letters_only
from ciphers.sofit import to_base

SPELLED = {
    "א": "אלף", "ב": "בית", "ג": "גימל",
    "ד": "דלת", "ה": "הא", "ו": "ויו",
    "ז": "זין", "ח": "חית", "ט": "טית",
    "י": "יוד", "כ": "כף", "ל": "למד",
    "מ": "מם", "נ": "נון", "ס": "סמך",
    "ע": "עין", "פ": "פא", "צ": "צדי",
    "ק": "קוף", "ר": "ריש", "ש": "שין",
    "ת": "תו",
}


def _count(word):
    return sum(STANDARD[to_base(c)] for c in letters_only(word))


# Value of each letter's full name
MILUI = {k: _count(v) for k, v in SPELLED.items()}

# The hidden part: the name minus the letter
NEELAM = {k: MILUI[k] - STANDARD[k] for k in SPELLED}

# Hakadmi: each letter counts itself and
# every letter before it
HAKADMI = {}
running = 0
for letter in ALEPH_BET:
    running += STANDARD[letter]
    HAKADMI[letter] = running
