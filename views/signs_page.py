"""The Signs tab: the words of today's news,
counted in Hebrew and read through
scripture.

1. Claude searches the news and lists each
   story's key words (no people's names).
2. The app counts every word itself.
3. Stories whose words reach the number
   get a reading.
"""

from datetime import date
from html import escape

import streamlit as st

from api.interpret import DEFAULT_MODEL
from api.interpret import InterpretError
from api.signs import MAX_SEARCHES
from api.signs import find_news
from api.signs_read import read_hits
from search import lexicon as L
from search.name_index import english_name
from search.name_index import gloss
from search.news_terms import score_all
from styles import render as R
from data.number_meanings import MEANINGS
from views.claims import claims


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
         "meaning": gloss(w, 70),
         "times_in_bible": w["count"]}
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


def _echo(value, spelling):
    """The main Bible word sharing a number,
    as plain words: 'like שלום (peace)'."""
    pool = L.meaningful(L.by_value("hechrachi").get(value, []))
    pool = [x for x in pool if x["he"] != spelling]
    if not pool:
        return ""
    w = pool[0]
    return (
        f' <span class="w-echo">· same number as'
        f' <span class="he" dir="rtl">{escape(w["he"])}</span>'
        f' ({escape(gloss(w, 32))})</span>'
    )


def about_number(n):
    """What the number means, before any search."""
    show(R.section(f"About {n}"))
    if n in MEANINGS:
        show(f'<p class="about">{escape(MEANINGS[n])}</p>')
    pool = L.meaningful(
        L.by_value("hechrachi").get(n, []), names=True
    )[:6]

    def line(w):
        he = f'<span class="he" dir="rtl">{escape(w["he"])}</span>'
        if w["name"]:
            return f"<li>{he} {escape(english_name(w))} (a name)</li>"
        return (f"<li>{he} ({escape(w['say'])}):"
                f" {escape(gloss(w, 50))}</li>")

    if pool:
        items = "".join(line(w) for w in pool)
        show(
            f'<p class="about">Words of the Bible that'
            f" count to {n}:</p>"
            f'<ul class="sign-words">{items}</ul>'
        )
    elif n not in MEANINGS:
        show(R.note(
            f"No common Bible word counts to {n}."
        ))


def _word_line(w, n):
    if w["hit"]:
        h = w["hit"]
        return (
            f'<li class="w-hit"><b>{escape(w["word"])}</b>'
            f' → <span class="he" dir="rtl">'
            f'{escape(h["spelling"])}</span> = {n}'
            f' <span class="w-how">({escape(h["how"])},'
            f' {escape(h["method"])})</span>'
            f'{_echo(n, h["spelling"])}</li>'
        )
    return (
        f'<li>{escape(w["word"])} → <span class="he"'
        f' dir="rtl">{escape(w["spelling"])}</span>'
        f' = {w["value"]}'
        f'{_echo(w["value"], w["spelling"])}</li>'
    )


def _card(s, n, reading=None):
    url = escape(str(s.get("url", "")))
    words = "".join(_word_line(w, n) for w in s["counted"])
    parts = [
        '<div class="sign">',
        f'<div class="sign-head"><a href="{url}"'
        f' target="_blank">{escape(str(s.get("headline", "")))}'
        "</a></div>",
        f'<div class="sign-meta">{escape(str(s.get("source", "")))}'
        f' · {escape(str(s.get("date", "")))}</div>',
        f'<p>{escape(str(s.get("summary", "")))}</p>',
    ]
    if s["number_hit"]:
        parts.append(f"<p><b>The number {n} appears in"
                     " the story itself.</b></p>")
    parts.append(f'<ul class="sign-words">{words}</ul>')
    if reading:
        parts.append(
            f'<p><b>In scripture:</b>'
            f' {escape(reading["connection"])}</p>'
            f'<p class="sign-reflect">'
            f'{escape(reading["reflection"])}</p>'
        )
    parts.append("</div>")
    return "".join(parts)


def _search(n, topic, api_key):
    model = _secret("ANTHROPIC_MODEL", DEFAULT_MODEL)
    with st.spinner("Searching today's news…"
                    " (up to a minute)"):
        stories = score_all(find_news(topic, api_key, model), n)
    hits = [s for s in stories if s["score"] >= 0]
    result = {"stories": stories, "summary": "",
              "readings": {}}
    if hits:
        with st.spinner("Reading the stories that"
                        " reach your number…"):
            r = read_hits(n, hits, _evidence(n),
                          api_key, model)
        result.update(r)
    return result


def run():
    show(R.section("Signs in Today's News"))
    show(R.note(
        "The app searches the news, spells the"
        " key words of each story in Hebrew,"
        " counts them, and reads the stories"
        " whose words reach your number. These"
        " are hints to reflect on, not proof of"
        " prophecy."
    ))
    n = int(st.number_input(
        "Number to look for",
        min_value=1, max_value=99999,
        value=666, step=1, key="signs_number",
    ))
    about_number(n)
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
        try:
            store[key] = _search(n, topic, api_key)
        except InterpretError as e:
            st.error(f"The search failed: {e}")
            return

    found = store[key]
    hits = [s for s in found["stories"] if s["score"] >= 0]
    rest = [s for s in found["stories"] if s["score"] < 0]
    if found["summary"]:
        show(f'<p class="about">{escape(found["summary"])}</p>')
    if hits:
        show(R.section(f"Stories That Reach {n}"))
        for s in hits:
            show(_card(s, n, found["readings"].get(s["url"])))
    else:
        show(R.note(
            f"None of today's stories reached {n}."
            " Try another topic or number."
        ))
    if rest:
        with st.expander(
            f"Other stories searched ({len(rest)}),"
            " with their numbers"
        ):
            for s in rest:
                show(_card(s, n))
