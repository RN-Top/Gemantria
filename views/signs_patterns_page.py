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


def _entry(w):
    return {
        "hebrew": w["he"],
        "say": english_name(w) if w["name"] else w["say"],
        "meaning": "a name" if w["name"] else gloss(w, 50),
        "times_in_bible": w["count"],
        "first_verse_ref": w["ref"],
        "first_verse_hebrew": w["verse"],
    }


def bible_for(value, method="hechrachi", limit=5,
              exclude=()):
    """Bible words carrying a number in a way
    of counting (other than the news words),
    words with a meaning first, each with its
    first verse; plus the first verses of the
    news words that are Bible words."""
    news = []
    for he in exclude:
        found = L.meaningful(L.find(he), names=True)
        if found:
            news.append(_entry(max(found, key=lambda w: w["count"])))
    pool = L.meaningful(
        L.by_value(method).get(value, []), names=True
    )
    pool = [w for w in pool if w["he"] not in set(exclude)]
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
        out.append(_entry(w))
    tradition = MEANINGS.get(value, "") if method == "hechrachi" else ""
    return {"words": out, "news_words": news,
            "tradition": tradition}


def _verse_words(bible, n=3):
    """Whose first verses to show: the news
    words that are Bible words, then the top
    other Bible words."""
    return (bible.get("news_words", []) + bible["words"])[:n]


def add_english(bible, n=3):
    """English of the first verses shown
    (from Sefaria, cached)."""
    from views.index_cache import english
    for b in _verse_words(bible, n):
        if b["first_verse_ref"] and "first_verse_english" not in b:
            b["first_verse_english"] = english(b["first_verse_ref"])
    return bible


def _strength(p):
    """Plain words for how strong a pattern is."""
    bc = p.get("beats_chance", 0)
    if bc >= 90:
        return "Rare: stronger than chance gives on"
    if bc >= 60:
        return "Notable: stronger than chance gives on"
    return "Common: stronger than chance gives on only"


def _verse_html(b):
    from api.sefaria import sefaria_link
    if not b.get("first_verse_ref"):
        return ""
    en = b.get("first_verse_english", "")
    return (
        '<div class="verse">'
        '<div class="verse-ref"><a href="'
        f'{escape(sefaria_link(b["first_verse_ref"]))}"'
        f' target="_blank">{escape(b["first_verse_ref"])}</a>'
        f' · first appearance of {escape(b["hebrew"])}</div>'
        f'<div class="verse-he he" dir="rtl">'
        f'{escape(b["first_verse_hebrew"])}</div>'
        + (f'<div class="verse-en">{escape(en)}</div>' if en else "")
        + "</div>"
    )


def _pattern_card(p, bible, reading):
    words = "".join(
        f'<li><b>{escape(w["word"])}</b> → <span class="he"'
        f' dir="rtl">{escape(w["hebrew"])}</span>'
        + (' <span class="w-how">(a Bible word)</span>'
           if w.get("bible_word") else "")
        + f'<span class="w-echo">in: <a href="{escape(w["url"])}"'
        f' target="_blank">{escape(w["headline"])}</a>'
        + (f' · {escape(w["region"])}' if w.get("region") else "")
        + "</span></li>"
        for w in p["words"]
    )
    scripture = "".join(
        f'<li><span class="he" dir="rtl">{escape(b["hebrew"])}</span>'
        f' ({escape(b["say"])}): {escape(b["meaning"])}</li>'
        for b in bible["words"]
    )
    verses = "".join(_verse_html(b) for b in _verse_words(bible))
    ways = " and ".join(p.get("ways", [p.get("method", "")]))
    parts = [
        '<div class="sign">',
        f'<div class="pattern-num">{p["value"]}</div>',
        f'<div class="pattern-way">{escape(ways)}</div>',
    ]
    if reading.get("title"):
        parts.append(
            f'<div class="sign-head">{escape(reading["title"])}</div>'
        )
    parts.append(
        f'<div class="sign-meta">{len(p["words"])} different'
        f' words from {p["stories"]} stories ·'
        f' odds about 1 in {p["odds"]}</div>'
    )
    if "beats_chance" in p:
        parts.append(
            f'<div class="pattern-chance">{_strength(p)}'
            f' {p["beats_chance"]}% of random news days</div>'
        )
    if len(p.get("ways", [])) > 1:
        parts.append('<div class="pattern-chance">Two independent'
                     " ways of counting agree.</div>")
    if p.get("temurah"):
        parts.append('<div class="pattern-chance">The same letters'
                     " rearranged (temurah).</div>")
    parts.append(f'<ul class="sign-words">{words}</ul>')
    if bible["tradition"]:
        parts.append(f'<p><b>Tradition:</b>'
                     f' {escape(bible["tradition"])}</p>')
    if p.get("classical"):
        parts.append("<p><b>A number the sages taught"
                     " on</b> (see Scripture Codes).</p>")
    if scripture:
        parts.append('<p><b>Other Bible words on this'
                     f' number:</b></p><ul class="sign-words">'
                     f"{scripture}</ul>")
    parts.append(verses)
    if reading.get("reading"):
        body = "".join(
            f"<p>{escape(x)}</p>"
            for x in reading["reading"].split("\n") if x.strip()
        )
        parts.append(f'<div class="sign-reflect">{body}</div>')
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
            evidence = {
                f'{p["method_key"]}:{p["value"]}': add_english(
                    bible_for(p["value"], p["method_key"],
                              exclude=[w["hebrew"]
                                       for w in p["words"]]))
                for p in patterns
            }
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
            p, r["evidence"][f'{p["method_key"]}:{p["value"]}'],
            r["readings"].get(p["value"], {}),
        ))
