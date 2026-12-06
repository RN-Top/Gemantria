"""Signs, pattern mode: the numbers that
repeat across today's headlines.
"""

from datetime import date
from html import escape

import streamlit as st

from api.interpret import DEFAULT_MODEL
from api.interpret import InterpretError
from api.signs import MAX_SEARCHES
from api.signs_patterns import read_patterns
from data.number_meanings import MEANINGS
from search import lexicon as L
from search.name_index import english_name
from search.name_index import gloss
from search.patterns import by_chance
from search.patterns import count_words
from search.patterns import find_patterns
from styles import render as R


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return default


def bible_for(value, limit=5):
    """Bible words carrying a number, words
    with a meaning first."""
    pool = L.meaningful(
        L.by_value("hechrachi").get(value, []), names=True
    )
    pool = ([w for w in pool if not w["name"]]
            + [w for w in pool if w["name"]])
    out = []
    seen = set()
    for w in pool:
        if w["he"] in seen:
            continue
        seen.add(w["he"])
        if len(out) >= limit:
            break
        out.append({
            "hebrew": w["he"],
            "say": english_name(w) if w["name"] else w["say"],
            "meaning": "a name" if w["name"] else gloss(w, 50),
        })
    return {"words": out, "tradition": MEANINGS.get(value, "")}


def _pattern_card(p, bible, reading):
    words = "".join(
        f'<li><b>{escape(w["word"])}</b> → <span class="he"'
        f' dir="rtl">{escape(w["hebrew"])}</span>'
        f'<span class="w-echo">in: <a href="{escape(w["url"])}"'
        f' target="_blank">{escape(w["headline"])}</a></span></li>'
        for w in p["words"]
    )
    scripture = "".join(
        f'<li><span class="he" dir="rtl">{escape(b["hebrew"])}</span>'
        f' ({escape(b["say"])}): {escape(b["meaning"])}</li>'
        for b in bible["words"]
    )
    parts = [
        '<div class="sign">',
        f'<div class="pattern-num">{p["value"]}</div>',
    ]
    if reading.get("title"):
        parts.append(
            f'<div class="sign-head">{escape(reading["title"])}</div>'
        )
    parts.append(
        f'<div class="sign-meta">{len(p["words"])} different'
        f' words from {p["stories"]} stories</div>'
        f'<ul class="sign-words">{words}</ul>'
    )
    if bible["tradition"]:
        parts.append(f'<p><b>Tradition:</b>'
                     f' {escape(bible["tradition"])}</p>')
    if scripture:
        parts.append('<p><b>In the Bible, this number'
                     f' carries:</b></p><ul class="sign-words">'
                     f"{scripture}</ul>")
    if reading.get("reading"):
        parts.append(f'<p class="sign-reflect">'
                     f'{escape(reading["reading"])}</p>')
    parts.append("</div>")
    return "".join(parts)


def run(api_key):
    show(R.note(
        "No number needed. The app reads today's"
        " headlines, counts every key word in"
        " Hebrew, and shows the numbers where"
        " different words from different stories"
        " meet."
    ))
    topic = st.text_input(
        "Topic (optional)",
        placeholder="e.g. the economy, space,"
        " weather, Israel",
        key="pattern_topic",
        help="Leave empty to read the whole"
        " world's news.",
    ).strip()
    if not api_key:
        return

    key = f"{topic}|{date.today()}"
    store = st.session_state.setdefault("patterns", {})
    if key not in store:
        show(R.note(
            "It searches the news of every region"
            f" of the world (up to {MAX_SEARCHES} web"
            " searches, 25 to 30 stories), then"
            " writes one reading: well under a"
            " dollar on your API key."
        ))
        if not st.button("Read Today's Patterns",
                         key="patterns_go"):
            return
        from views.signs_page import news
        try:
            stories = news(topic, api_key)
            patterns = find_patterns(stories)
            n_words = count_words(stories)
            chance = by_chance(n_words)
            evidence = {p["value"]: bible_for(p["value"])
                        for p in patterns}
            regions = sorted({
                str(x.get("region", "")).strip()
                for x in stories if x.get("region")
            })
            result = {"stories": len(stories),
                      "regions": regions,
                      "words": n_words, "chance": chance,
                      "patterns": patterns,
                      "evidence": evidence,
                      "summary": "", "readings": {}}
            if patterns:
                model = _secret("ANTHROPIC_MODEL", DEFAULT_MODEL)
                with st.spinner("Reading the patterns…"):
                    result.update(read_patterns(
                        patterns, evidence, len(patterns),
                        chance, api_key, model,
                    ))
            store[key] = result
        except InterpretError as e:
            st.error(f"The search failed: {e}")
            return

    r = store[key]
    n = len(r["patterns"])
    repeats = "1 number repeats" if n == 1 else f"{n} numbers repeat"
    chance = (
        "less than one would"
        if r["chance"] < 1 else f"about {r['chance']:g} would"
    )
    show(R.note(
        f"{r['stories']} stories, {r['words']} different"
        f" Hebrew words counted. {repeats} across"
        f" stories; by chance alone, {chance}."
    ))
    if r.get("regions"):
        show(R.note("Regions read: "
                    + ", ".join(r["regions"]) + "."))
    if r["summary"]:
        show(f'<p class="about">{escape(r["summary"])}</p>')
    if not r["patterns"]:
        show(R.note(
            "No number joins different stories"
            " today. Try a topic, or come back"
            " tomorrow."
        ))
    for p in r["patterns"]:
        show(_pattern_card(
            p, r["evidence"][p["value"]],
            r["readings"].get(p["value"], {}),
        ))
