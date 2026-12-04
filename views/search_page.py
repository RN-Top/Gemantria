"""The Any Name tab.

Type any name, today's names included.
Pick the right Hebrew spelling, see its
number, and see what in scripture
shares that number.
"""

from html import escape

import streamlit as st

from api.sefaria import sefaria_link
from ciphers.methods import greek_total
from ciphers.methods import total
from data.names import BIBLE
from styles import render as R
from styles import tables as T
from transliteration.en_to_gr import prepare_greek
from transliteration.variants import hebrew_spellings
from views import index_cache as C
from views.claims import claims

SCOPE = "Torah (fast)"
SHOW_WORDS = 12
SHOW_VERSES = 3


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _chips(items):
    """items: [(top, Hebrew, bottom)]"""
    out = ['<div class="word-list">']
    for top, he, bottom in items:
        out.append(
            '<div class="word-chip">'
            f'<div class="chip-meta">{escape(top)}</div>'
            f'<div class="chip-he he" dir="rtl">'
            f"{escape(he)}</div>"
            f'<div class="chip-meta">{escape(bottom)}</div>'
            "</div>"
        )
    out.append("</div>")
    return "".join(out)


def _send(name, spelling):
    """Fill the Your Reading tab."""
    st.session_state["phrase"] = name
    st.session_state[f"edit_Hebrew_{name}"] = spelling


def _pick_spelling(name):
    options = hebrew_spellings(name)
    labels = [
        f"{sp}  =  {total(sp, 'hechrachi')}"
        f"   ({how})"
        for sp, how in options
    ]
    show(R.note(
        "English names can be written more"
        " than one way in Hebrew, and each way"
        " has its own number. Pick the one"
        " that looks right, or type your own."
    ))
    i = st.radio(
        "Hebrew spelling",
        list(range(len(labels))),
        format_func=lambda k: labels[k],
        key=f"any_pick_{name}",
    )
    own = st.text_input(
        "Or type the Hebrew yourself",
        key=f"any_own_{name}",
    )
    if own.strip():
        cleaned, _ = hebrew_spellings(own)[0]
        return cleaned
    return options[i][0]


def _numbers(name, spelling):
    std = total(spelling, "hechrachi")
    high = total(spelling, "gadol")
    gr, _ = prepare_greek(name)
    rows = [("Standard count", std)]
    if high != std:
        rows.append(("End letters count high", high))
    if gr.strip():
        rows.append(
            (f"Greek count ({gr})", greek_total(gr))
        )
    show(R.script_line(spelling, "Hebrew"))
    show(R.total("Standard count", std))
    others = " · ".join(
        f"{label}: {v}" for label, v in rows[1:]
    )
    if others:
        show(R.note(others))
    return std


def _shares(std):
    show(R.section(f"What Else Counts to {std}"))
    found = False

    names = [
        (en, he, "Bible name")
        for en, he in BIBLE
        if total(he, "hechrachi") == std
    ]
    if names:
        found = True
        show(_chips(names))

    for name, alpha, sp, v, note in claims():
        if v == std:
            found = True
            show(R.banner(f"{name}: {sp} = {v}"))
            show(R.note(note))

    with st.spinner("Searching the Torah (the"
                    " first time takes a"
                    " minute)…"):
        words, verses, _ = C.load_index(SCOPE)
        groups = C.value_groups(SCOPE, "hechrachi")
    hits = groups.get(std, [])[:SHOW_WORDS]
    if hits:
        found = True
        show(R.note("Words of the Torah with"
                    " the same number:"))
        show(_chips([
            ("", w, f"×{words[w][0]} · {words[w][1][0]}")
            for w in hits
        ]))
        for w in hits[:SHOW_VERSES]:
            ref = words[w][1][0]
            show(T.verse_block(
                ref, verses.get(ref, ""),
                C.english(ref), sefaria_link(ref),
            ))

    if not found:
        show(R.note(
            "Nothing in the Torah counts to"
            " exactly this number. Try another"
            " spelling above, or get a full"
            " reading: it also reads the letters"
            " themselves."
        ))


def run():
    show(R.section("Look Up Any Name"))
    name = st.text_input(
        "Any name: yours, a friend's,"
        " anyone's",
        placeholder="e.g. Sarah Johnson, Elvis",
        key="any_name",
    ).strip()
    if not name:
        return
    spelling = _pick_spelling(name)
    if not spelling.strip():
        return
    std = _numbers(name, spelling)
    _shares(std)

    st.button(
        "Get a full reading for this name",
        on_click=_send,
        args=(name, spelling),
        key="search_send",
    )
    show(R.note(
        "Then open the Your Reading tab"
        " at the top."
    ))
