"""Latin letter counting with Roman
numerals, as used in the old claim on
the papal title.

Only the numeral letters count:
I=1 V=5 X=10 L=50 C=100 D=500 M=1000.
U counts as V (Latin wrote them alike).
"""

ROMAN = {
    "I": 1, "V": 5, "U": 5, "X": 10,
    "L": 50, "C": 100, "D": 500, "M": 1000,
}


def roman_breakdown(text):
    """[(letter, value)] for numeral letters."""
    out = []
    for c in text.upper():
        if c in ROMAN:
            out.append((c, ROMAN[c]))
    return out


def roman_total(text):
    return sum(v for _, v in roman_breakdown(text))
