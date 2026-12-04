"""The Number Search tab."""

from html import escape

import streamlit as st

from search.number_search import METHODS
from search.number_search import search
from styles import render as R
from views import index_cache as C

BIBLE_WORDS = 20


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _chips(items):
    """items: [(top line, Hebrew, bottom)]"""
    if not items:
        return '<p class="note">None.</p>'
    out = ['<div class="word-list">']
    for top, he, bottom in items:
        out.append(
            '<div class="word-chip">'
            f'<div class="chip-meta">{escape(top)}</div>'
            f'<div class="chip-he he" dir="auto">'
            f"{escape(he)}</div>"
            f'<div class="chip-meta">{escape(bottom)}</div>'
            "</div>"
        )
    out.append("</div>")
    return "".join(out)


def _send_to_reading(name):
    st.session_state["phrase"] = name


def _named(rows):
    """Chips for names with spellings."""
    items = []
    for name, hits, tried in rows:
        bottom = f"{len(hits)} of {tried} spellings"
        items.append((name, hits[0], bottom))
    return _chips(items)


def run():
    show(R.section("Search by Number"))
    show(R.note(
        "Type a number to see which names and"
        " Bible words count to it."
    ))
    target = st.number_input(
        "Number",
        min_value=1, max_value=99999,
        value=26, step=1,
        key="search_number",
    )
    label = st.radio(
        "Way of counting",
        list(METHODS),
        horizontal=True,
        key="search_method",
    )
    method = METHODS[label]
    target = int(target)
    found = search(target, method)

    show(R.section("Names from the Bible"))
    show(_chips([
        (en, he, "as written in scripture")
        for en, he in found["bible"]
    ]))

    show(R.section("Figures from History"))
    show(_named(found["history"]))

    show(R.section("Common First Names"))
    show(_named(found["first"]))
    show(R.note(
        "English names have several Hebrew"
        " spellings; the small line shows how"
        " many of them reach this number."
    ))

    if method != "greek":
        show(R.section("Words of the Torah"))
        if st.checkbox(
            "Search the words of the Torah too",
            key="search_torah",
            help="The first time takes about"
            " a minute.",
        ):
            with st.spinner("Opening the books…"):
                words, _, _ = C.load_index(
                    "Torah (fast)"
                )
                groups = C.value_groups(
                    "Torah (fast)", method
                )
            hits = groups.get(target, [])
            show(_chips([
                ("", w, f"×{words[w][0]} · "
                 + words[w][1][0])
                for w in hits[:BIBLE_WORDS]
            ]))

    names = [en for en, _ in found["bible"]]
    names += [n for n, _, _ in found["history"]]
    names += [n for n, _, _ in found["first"]]
    if names:
        show(R.section("Read One of These"))
        pick = st.selectbox(
            "Choose a name", names,
            key="search_pick",
        )
        value = pick
        for en, he in found["bible"]:
            if en == pick:
                value = he
        st.button(
            "Put this name in Your Reading",
            on_click=_send_to_reading,
            args=(value,),
            key="search_send",
        )
        show(R.note(
            "Then open the Your Reading tab"
            " at the top."
        ))
