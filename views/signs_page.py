"""The Signs tab: a number in today's news,
read through scripture.
"""

from datetime import date
from html import escape

import streamlit as st

from api.interpret import DEFAULT_MODEL
from api.interpret import InterpretError
from api.signs import MAX_SEARCHES
from api.signs import find_signs
from search import lexicon as L
from search.name_index import gloss
from styles import render as R
from views.claims import claims

TAGS = {
    "common": "Common",
    "notable": "Notable",
    "striking": "Striking",
}


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return default


def _evidence(n):
    words = [
        {"hebrew": w["he"], "say": w["say"],
         "meaning": gloss(w, 70), "times_in_bible": w["count"]}
        for w in L.meaningful(
            L.by_value("hechrachi").get(n, []), names=True
        )[:10]
    ]
    return {
        "bible_words_counting_to_it": words,
        "history": [
            {"name": nm, "spelling": sp, "source": note}
            for nm, a, sp, v, note in claims() if v == n
        ],
    }


def _story(s):
    tag = TAGS.get(str(s.get("how_unusual", "")).lower(), "")
    url = escape(str(s.get("url", "")))
    return (
        '<div class="sign">'
        f'<div class="sign-tag">{escape(tag)}</div>'
        f'<div class="sign-head"><a href="{url}"'
        f' target="_blank">{escape(str(s.get("headline", "")))}'
        "</a></div>"
        f'<div class="sign-meta">{escape(str(s.get("source", "")))}'
        f' · {escape(str(s.get("date", "")))}</div>'
        f'<p><b>The number:</b>'
        f' {escape(str(s.get("where_the_number_appears", "")))}</p>'
        f'<p><b>In scripture:</b>'
        f' {escape(str(s.get("scripture", "")))}</p>'
        f'<p class="sign-reflect">'
        f'{escape(str(s.get("reflection", "")))}</p>'
        "</div>"
    )


def run():
    show(R.section("Signs in Today's News"))
    show(R.note(
        "Search current events for a number,"
        " and read each story through scripture."
        " These are hints to reflect on, not"
        " proof of prophecy: numbers fill the"
        " news every day."
    ))
    n = int(st.number_input(
        "Number to look for",
        min_value=1, max_value=99999,
        value=666, step=1, key="signs_number",
    ))
    topic = st.text_input(
        "Topic (optional)",
        placeholder="e.g. the economy, space,"
        " weather, Israel",
        key="signs_topic",
    ).strip()

    api_key = _secret("ANTHROPIC_API_KEY")
    if not api_key:
        show(R.note(
            "Searching needs the app's"
            " ANTHROPIC_API_KEY in Streamlit"
            " Secrets."
        ))
        return

    key = f"{n}|{topic}|{date.today()}"
    store = st.session_state.setdefault("signs", {})
    if key not in store:
        show(R.note(
            f"Each search runs up to {MAX_SEARCHES}"
            " web searches on your API key, a few"
            " cents in all."
        ))
        if not st.button("Search the Signs",
                         key="signs_go"):
            return
        model = _secret("ANTHROPIC_MODEL", DEFAULT_MODEL)
        with st.spinner("Searching today's news…"
                        " (up to a minute)"):
            try:
                store[key] = find_signs(
                    n, topic, _evidence(n),
                    api_key, model,
                )
            except InterpretError as e:
                st.error(f"The search failed: {e}")
                return

    found = store[key]
    if found["summary"]:
        show(f'<p class="about">{escape(found["summary"])}</p>')
    if not found["stories"]:
        show(R.note(
            "No clear stories with this number"
            " turned up. Try another number or"
            " topic."
        ))
    for s in found["stories"]:
        show(_story(s))
    show(R.note(
        "Stories come from live web search. Open"
        " each link to read the full report."
    ))
