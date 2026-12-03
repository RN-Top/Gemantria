"""HTML for ciphers, scripture matches
and the Pardes sections.
"""

from html import escape

PARDES = {
    "peshat": ("Peshat", "פשט", "The plain sense"),
    "remez": ("Remez", "רמז", "The hint"),
    "derash": ("Derash", "דרש", "The seeking"),
    "sod": ("Sod", "סוד", "The secret"),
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
        "<tr><th>Method</th>"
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
