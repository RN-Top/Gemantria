"""Small HTML pieces for the scroll page."""

from html import escape

from ciphers import greek_letters as GR
from ciphers import hebrew_letters as HE
from ciphers.sofit import to_base


def _key(c, script):
    if script == "Greek":
        return GR.VARIANTS.get(c, c)
    return to_base(c)


def is_letter(c, script):
    if script == "Greek":
        return _key(c, script) in GR.VALUES
    return c in HE.HEBREW_CHARS


def value_of(c, script):
    """Standard value (Hechrachi or
    Milesian) for one letter.
    """
    k = _key(c, script)
    if script == "Greek":
        return GR.VALUES.get(k, 0)
    return HE.STANDARD.get(k, 0)


def name_of(c, script):
    if script == "Greek":
        return GR.NAMES.get(_key(c, script), "?")
    return HE.letter_name(c)


def total_of(text, script):
    return sum(
        value_of(c, script)
        for c in text
        if is_letter(c, script)
    )


def title(main, sub):
    return (
        f'<p class="scroll-title">{escape(main)}</p>'
        f'<p class="scroll-sub">{escape(sub)}</p>'
    )


def ornament():
    return '<div class="ornament">❦ ✦ ❦</div>'


def section(name):
    return (
        f'<div class="section-head">'
        f"{escape(name)}</div>"
    )


def script_line(text, script):
    if script == "Greek":
        return (
            '<div class="script-line gr">'
            f"{escape(text)}</div>"
        )
    return (
        '<div class="script-line he" dir="rtl">'
        f"{escape(text)}</div>"
    )


def _cell(c, script, extra):
    return (
        f'<div class="cell{extra}">'
        f'<div class="glyph">{escape(c)}</div>'
        f'<div class="lname">'
        f"{escape(name_of(c, script))}</div>"
        f'<div class="val">'
        f"{value_of(c, script)}</div>"
        "</div>"
    )


def interlinear(text, script, hits=(), axis=None):
    """Letter / name / value columns.
    hits: letter positions to mark as
    mirrored. axis: the middle letter.
    """
    d = "ltr" if script == "Greek" else "rtl"
    n = sum(1 for c in text if is_letter(c, script))
    parts = [f'<div class="interlinear" dir="{d}">']
    k = 0
    for c in text:
        if c == " ":
            parts.append('<div class="gap"></div>')
            continue
        if not is_letter(c, script):
            continue
        # p3 = the 4th pair from the outside.
        # Both partners share the class, so
        # touching one lights the other.
        extra = f" p{min(k, n - 1 - k)}"
        if k in hits:
            extra += " mirror"
        if k == axis:
            extra += " axis"
        parts.append(_cell(c, script, extra))
        k += 1
    parts.append("</div>")
    return "".join(parts)


def total(label, number):
    return (
        '<div class="total">'
        f'<div class="total-label">{escape(label)}</div>'
        f'<div class="total-num">{number}</div>'
        "</div>"
    )


def banner(text):
    return f'<div class="banner">{escape(text)}</div>'


def note(text):
    return f'<p class="note">{escape(text)}</p>'
