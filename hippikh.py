"""Hippukh: reversal, palindromes, mirrors.

Works on letters only. Finals count as
their base letter when comparing, and are
re-set at word ends after reversing.
"""

import re

from ciphers.greek_letters import normalize_greek
from ciphers.greek_letters import letters_only as gr_letters
from ciphers.sofit import apply_sofit
from ciphers.sofit import letters_only as he_letters
from ciphers.sofit import to_base

# Geresh only marks a sound. It has no
# value, so it is dropped when reversing.
GERESH = re.compile("[\\u05F3']")


def reverse_hebrew(text):
    """Reverse every letter, then re-set
    final forms. Word order flips too.
    """
    clean = GERESH.sub("", to_base(text))
    flipped = " ".join(clean[::-1].split())
    return apply_sofit(flipped)


def reverse_greek(text):
    """Reverse Greek letters, fix final σ."""
    clean = normalize_greek(text)
    flipped = " ".join(clean[::-1].split())
    return re.sub("σ\\b", "ς", flipped)


def reverse_text(text, script="Hebrew"):
    if script == "Greek":
        return reverse_greek(text)
    return reverse_hebrew(text)


def base_sequence(text, script="Hebrew"):
    """Letters as compared: no spaces,
    no finals, no accents.
    """
    if script == "Greek":
        return gr_letters(text)
    return [to_base(c) for c in he_letters(text)]


def is_palindrome(text, script="Hebrew"):
    seq = base_sequence(text, script)
    return len(seq) > 1 and seq == seq[::-1]


def mirror_pairs(text, script="Hebrew"):
    """Letter pairs from the outside in.

    Each item: (i, j, left, right, match)
    where i and j are letter positions.
    """
    seq = base_sequence(text, script)
    n = len(seq)
    out = []
    for i in range(n // 2):
        j = n - 1 - i
        same = seq[i] == seq[j]
        out.append((i, j, seq[i], seq[j], same))
    return out


def mirror_positions(text, script="Hebrew"):
    """Positions in matching pairs, plus
    the middle letter (or None).
    """
    seq = base_sequence(text, script)
    hits = set()
    for i, j, _, _, same in mirror_pairs(
        text, script
    ):
        if same:
            hits.add(i)
            hits.add(j)
    axis = None
    if len(seq) % 2 == 1:
        axis = len(seq) // 2
    return hits, axis


def semordnilaps(text, lookup, script="Hebrew"):
    """Words whose reverse is a different
    real word.

    lookup(word) -> True/False. In the
    next step this will be a Sefaria
    lexicon check.
    """
    found = []
    for word in text.split():
        rev = reverse_text(word, script)
        a = base_sequence(word, script)
        b = base_sequence(rev, script)
        if a == b:
            continue
        if lookup(rev):
            found.append((word, rev))
    return found
