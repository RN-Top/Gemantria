"""English -> Greek phonetic engine.

Optional module for isopsephy.
Simple and editable, like the Hebrew one.
"""

import re

from ciphers.greek_letters import is_greek
from ciphers.greek_letters import normalize_greek

# Longest pieces are checked first
PAIRS = {
    "ch": "χ",
    "kh": "χ",
    "ph": "φ",
    "th": "θ",
    "ps": "ψ",
    "ks": "ξ",
    "rh": "ρ",
    "ou": "ου",
    "oo": "ου",
    "ee": "η",
    "au": "αυ",
    "eu": "ευ",
}

SINGLE = {
    "a": "α",
    "b": "β",
    "d": "δ",
    "e": "ε",
    "f": "φ",
    "g": "γ",
    "h": "",    # rough breathing: no value
    "i": "ι",
    "j": "ι",
    "k": "κ",
    "l": "λ",
    "m": "μ",
    "n": "ν",
    "o": "ο",
    "p": "π",
    "q": "κ",
    "r": "ρ",
    "s": "σ",
    "t": "τ",
    "u": "ου",
    "v": "β",
    "w": "ου",
    "x": "ξ",
    "y": "υ",
    "z": "ζ",
}


def word_segments(word):
    """English word -> (chunk, greek) list."""
    w = word.lower()
    # silent e after a consonant
    w = re.sub(r"(?<=[^aeiou])e$", "", w)
    out = []
    i = 0
    while i < len(w):
        two = w[i:i + 2]
        if len(two) == 2 and two in PAIRS:
            out.append((two, PAIRS[two]))
            i += 2
            continue
        ch = w[i]
        if ch == "c":
            soft = w[i + 1:i + 2] in ("e", "i", "y")
            out.append((ch, "σ" if soft else "κ"))
        else:
            out.append((ch, SINGLE.get(ch, "")))
        i += 1
    return out


def _final_sigma(text):
    return re.sub(r"σ\b", "ς", text)


def transliterate(text):
    """English -> (greek, segments)."""
    words = re.findall(r"[A-Za-z]+", text)
    segs_all = []
    out = []
    for word in words:
        segs = word_segments(word)
        segs_all.append(segs)
        out.append("".join(g for _, g in segs))
    greek = _final_sigma(" ".join(out))
    return greek, segs_all


def prepare_greek(text):
    """Greek input kept, English converted."""
    if is_greek(text):
        clean = normalize_greek(text)
        clean = " ".join(clean.split())
        return _final_sigma(clean), []
    return transliterate(text)
