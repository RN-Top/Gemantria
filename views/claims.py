"""Famous 666 claims from history.

Every total is computed live by the app,
never typed in by hand.
"""

from ciphers.methods import greek_total
from ciphers.methods import total
from ciphers.roman import roman_total

# name, alphabet, spelling, source note
CLAIMS = [
    (
        "Nero Caesar",
        "Hebrew",
        "נרון קסר",
        "The best-known reading of Revelation"
        " 13:18. This spelling of the emperor's"
        " title is found in an Aramaic document"
        " from the Dead Sea region.",
    ),
    (
        "Nero Caesar (Latin form)",
        "Hebrew",
        "נרו קסר",
        "Without the final nun the total is"
        " 616, and some early manuscripts of"
        " Revelation read 616. Irenaeus knew of"
        " that reading around 180 AD.",
    ),
    (
        "Lateinos (\"the Latin\")",
        "Greek",
        "λατεινος",
        "Proposed by Irenaeus, Against Heresies"
        " 5.30, around 180 AD.",
    ),
    (
        "Teitan",
        "Greek",
        "τειταν",
        "Also proposed by Irenaeus, who"
        " thought it the most likely of the"
        " three.",
    ),
    (
        "Euanthas",
        "Greek",
        "ευανθας",
        "The third name Irenaeus lists, while"
        " warning readers not to guess.",
    ),
    (
        "Vicarius Filii Dei",
        "Latin",
        "VICARIUS FILII DEI",
        "A title claimed for the pope by"
        " Protestant writers from the 1600s on,"
        " counted with Roman numerals.",
    ),
]


def value(alphabet, spelling):
    if alphabet == "Hebrew":
        return total(spelling, "hechrachi")
    if alphabet == "Greek":
        return greek_total(spelling)
    return roman_total(spelling)


def claims():
    """[(name, alphabet, spelling, value,
    note), ...] with live totals.
    """
    return [
        (n, a, s, value(a, s), note)
        for n, a, s, note in CLAIMS
    ]
