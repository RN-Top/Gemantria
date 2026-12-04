"""HTML for ciphers, scripture matches
and the Pardes sections.
"""

from html import escape

# key: (English title, Hebrew, said as)
PARDES = {
    "peshat": ("The Plain Meaning", "פשט",
               "Peshat"),
    "remez": ("The Hidden Hint", "רמז",
              "Remez"),
    "derash": ("The Lesson", "דרש",
               "Derash"),
    "sod": ("The Secret", "סוד", "Sod"),
}


def he(text):
    return (
        f'<span class="he" dir="rtl">'
        f"{escape(text)}</span>"
    )


def cipher_table(rows):
    """rows: [(name, he_name, note,
               forward, reversed), ...]
    """
    out = ['<table class="cipher-table">']
    out.append(
        "<tr><th>Way of counting</th>"
        "<th>Forward</th><th>Reversed</th></tr>"
    )
    for name, hname, note, fwd, rev in rows:
        mark = ""
        if fwd != rev:
            mark = ' class="differs"'
        out.append(
            "<tr>"
            f'<td><div class="m-name">{escape(name)}'
            f" {he(hname)}</div>"
            f'<div class="m-note">{escape(note)}</div>'
            "</td>"
            f'<td class="num">{fwd}</td>'
            f'<td class="num"{mark}>{rev}</td>'
            "</tr>"
        )
    out.append("</table>")
    return "".join(out)


def swap_line(label, text):
    return (
        f'<p class="swap"><span class="swap-label">'
        f"{escape(label)}</span> "
        f'<span class="he swap-he" dir="rtl">'
        f"{escape(text)}</span></p>"
    )


def word_list(items):
    """items: [(word, count, ref), ...]"""
    if not items:
        return '<p class="note">None found.</p>'
    out = ['<div class="word-list">']
    for word, count, ref in items:
        out.append(
            '<div class="word-chip">'
            f'<div class="chip-he">{he(word)}</div>'
            f'<div class="chip-meta">×{count}'
            f" · {escape(ref)}</div>"
            "</div>"
        )
    out.append("</div>")
    return "".join(out)


def lexicon_block(word, entries):
    if not entries:
        return ""
    out = ['<div class="lexicon">']
    out.append(f'<div class="lex-word">{he(word)}</div>')
    for e in entries:
        out.append(
            '<div class="lex-entry">'
            f'<span class="lex-head">{he(e["headword"])}'
            "</span> "
            f'<span class="lex-src">{escape(e["lexicon"])}'
            "</span>"
        )
        for d in e["definitions"]:
            out.append(f'<div class="lex-def">{escape(d)}</div>')
        out.append("</div>")
    out.append("</div>")
    return "".join(out)


def verse_block(ref, hebrew, english, link):
    out = ['<div class="verse">']
    out.append(
        f'<div class="verse-ref"><a href="{escape(link)}"'
        f' target="_blank">{escape(ref)}</a></div>'
    )
    out.append(
        f'<div class="verse-he he" dir="rtl">'
        f"{escape(hebrew)}</div>"
    )
    if english:
        out.append(
            f'<div class="verse-en">{escape(english)}</div>'
        )
    out.append("</div>")
    return "".join(out)


def pardes_section(key, body):
    name, hname, sub = PARDES[key]
    paras = [p for p in body.split("\n") if p.strip()]
    html = "".join(
        f"<p>{escape(p)}</p>" for p in paras
    )
    return (
        f'<div class="pardes pardes-{key}">'
        f'<div class="pardes-head">'
        f'<div class="pardes-word he" dir="rtl">'
        f'<span class="illum">{hname[0]}</span>'
        f'<span class="illum-rest">{hname[1:]}</span>'
        "</div>"
        f'<span class="pardes-name">{name}</span>'
        f'<span class="pardes-sub">{sub}</span>'
        "</div>"
        f'<div class="pardes-body">{html}</div>'
        "</div>"
    )


def reading_header(title, opening):
    return (
        '<div class="reading-head">'
        '<div class="reading-kicker">'
        "Your Reading</div>"
        f'<div class="reading-title">'
        f"{escape(title)}</div>"
        f'<p class="reading-opening">'
        f"{escape(opening)}</p>"
        "</div>"
    )


def key_verse(kv):
    if not (kv.get("hebrew") or kv.get("english")):
        return ""
    return (
        '<div class="key-verse">'
        f'<div class="kv-he he" dir="rtl">'
        f'{escape(kv.get("hebrew", ""))}</div>'
        f'<div class="kv-en">'
        f'“{escape(kv.get("english", ""))}”</div>'
        f'<div class="kv-ref">'
        f'{escape(kv.get("ref", ""))}</div>'
        "</div>"
    )


def counsel(text):
    if not text:
        return ""
    return (
        '<div class="counsel">'
        '<div class="counsel-head">'
        "Counsel for You</div>"
        f"<p>{escape(text)}</p>"
        "</div>"
    )


def how_to():
    """The three steps at the top."""
    steps = [
        ("Write a name",
         "Yours, someone you love, or a word"
         " or question on your mind."),
        ("Check the Hebrew",
         "We spell it in Hebrew letters. Each"
         " letter is also a number."),
        ("Break the seal",
         "Tap the red seal. Your reading is"
         " drawn from verses of the Hebrew"
         " Bible that share your numbers."),
    ]
    items = "".join(
        f'<li><span class="step-num">{i}</span>'
        f'<span><b>{escape(t)}.</b> {escape(d)}'
        "</span></li>"
        for i, (t, d) in enumerate(steps, 1)
    )
    return f'<ol class="how-to">{items}</ol>'


def key_word(kw):
    """The strongest word of the reading."""
    if not kw.get("hebrew"):
        return ""
    num = ""
    if kw.get("value"):
        num = (
            f'<div class="kw-num">{escape(kw["value"])}'
            f'<span> · {escape(kw.get("method", ""))}'
            "</span></div>"
        )
    return (
        '<div class="key-word">'
        '<div class="kw-label">'
        "The Word of Your Reading</div>"
        f'<div class="kw-he he" dir="rtl">'
        f'{escape(kw["hebrew"])}</div>'
        f'<div class="kw-say">'
        f'{escape(kw.get("say", ""))}</div>'
        f'<div class="kw-mean">'
        f'“{escape(kw.get("meaning", ""))}”</div>'
        f"{num}"
        f'<p class="kw-why">{escape(kw.get("why", ""))}</p>'
        "</div>"
    )


HINT_KINDS = {
    "classical": "Taught by the sages",
    "root": "Same Hebrew root",
    "mirror": "Read backward",
    "temurah": "Same letters rearranged",
    "agree": "Matches several ways of counting",
    "number": "Same number",
}


def hint_list(hints):
    """The ranked Remez hints."""
    if not hints:
        return ""
    out = ['<div class="hints">']
    for h in hints:
        kind = HINT_KINDS.get(h["kind"], h["kind"])
        meaning = h.get("meaning", "")
        root = h.get("root", "")
        extra = ""
        if h.get("counting"):
            extra = " · ".join(h["counting"])
        out.append(
            '<div class="hint">'
            f'<div class="hint-kind">{escape(kind)}</div>'
            f'<div class="hint-he he" dir="rtl">'
            f'{escape(h["hebrew"])}</div>'
        )
        if h.get("say"):
            out.append(
                f'<div class="hint-say">{escape(h["say"])}'
                f"{' · ' + escape(meaning) if meaning else ''}"
                "</div>"
            )
        out.append(
            f'<div class="hint-why">{escape(h["why"])}</div>'
        )
        if root:
            out.append(
                f'<div class="hint-root">{escape(root)}</div>'
            )
        if extra:
            out.append(
                f'<div class="hint-root">{escape(extra)}</div>'
            )
        out.append("</div>")
    out.append("</div>")
    return "".join(out)
