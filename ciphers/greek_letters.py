"""Greek isopsephy tables (Milesian).

Includes the archaic numeral letters
Stigma/Digamma (6), Koppa (90), Sampi (900).
"""

import unicodedata

# (letter, name, value)
LETTERS = [
    ("α", "Alpha", 1),
    ("β", "Beta", 2),
    ("γ", "Gamma", 3),
    ("δ", "Delta", 4),
    ("ε", "Epsilon", 5),
    ("ϛ", "Stigma", 6),
    ("ζ", "Zeta", 7),
    ("η", "Eta", 8),
    ("θ", "Theta", 9),
    ("ι", "Iota", 10),
    ("κ", "Kappa", 20),
    ("λ", "Lambda", 30),
    ("μ", "Mu", 40),
    ("ν", "Nu", 50),
    ("ξ", "Xi", 60),
    ("ο", "Omicron", 70),
    ("π", "Pi", 80),
    ("ϙ", "Koppa", 90),
    ("ρ", "Rho", 100),
    ("σ", "Sigma", 200),
    ("τ", "Tau", 300),
    ("υ", "Upsilon", 400),
    ("φ", "Phi", 500),
    ("χ", "Chi", 600),
    ("ψ", "Psi", 700),
    ("ω", "Omega", 800),
    ("ϡ", "Sampi", 900),
]

NAMES = {row[0]: row[1] for row in LETTERS}

VALUES = {row[0]: row[2] for row in LETTERS}

# Other shapes of the same letters
VARIANTS = {
    "ς": "σ",  # final sigma
    "ϲ": "σ",  # lunate sigma
    "ϝ": "ϛ",  # digamma = 6
    "ϟ": "ϙ",  # alternate koppa
    "ϵ": "ε",
    "ϑ": "θ",
    "ϐ": "β",
    "ϕ": "φ",
    "ϰ": "κ",
    "ϱ": "ρ",
    "ϖ": "π",
}


def normalize_greek(text):
    """Lowercase, drop accents and breathings.

    Note: iota subscript is a combining
    mark, so it is dropped (not counted).
    """
    text = unicodedata.normalize("NFD", text)
    out = []
    for c in text:
        if unicodedata.category(c) == "Mn":
            continue
        c = c.lower()
        out.append(VARIANTS.get(c, c))
    return "".join(out)


def is_greek(text):
    """True if text has any Greek letter."""
    clean = normalize_greek(text)
    return any(c in VALUES for c in clean)


def letters_only(text):
    """Greek letters only, normalized."""
    clean = normalize_greek(text)
    return [c for c in clean if c in VALUES]
