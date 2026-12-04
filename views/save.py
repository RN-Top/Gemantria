"""Save a reading: a scroll page to keep
or print, and plain text to copy.
"""

import re
from datetime import date
from html import escape

import streamlit as st

from api.interpret import SECTIONS
from styles import tables as T
from styles.loader import CSS_FILE
from styles.card import make_card
from styles.loader import FONTS

# Extra rules for the saved page only
SAVED_CSS = """
body { margin: 0; }
.stApp {
  min-height: 100vh;
  padding: 1px 0;
}
.saved-meta {
  text-align: center;
  color: var(--ink-soft);
  font-size: 1rem;
  margin: 0.2rem 0 1rem;
}
@media print {
  .stApp { background: none !important; }
  .stApp::after { display: none; }
  .block-container {
    box-shadow: none;
    margin: 0 auto;
    animation: none;
  }
  .block-container::before,
  .block-container::after { display: none; }
  .pardes, .key-word { animation: none; }
}
"""


def _file_name(phrase, ext):
    clean = re.sub(r"[^A-Za-z0-9 ]", "", phrase)
    clean = " ".join(clean.split())[:40]
    return f"Gematria reading - {clean or 'Hebrew'}.{ext}"


def _meta(ev):
    parts = [f"For: {ev.get('seeker_input', '')}"]
    if ev.get("seeker_question"):
        parts.append(f"Question: {ev['seeker_question']}")
    parts.append(f"Spelled: {ev.get('spelling', '')}")
    parts.append(date.today().strftime("%B %d, %Y"))
    return parts


def build_html(reading, ev):
    css = CSS_FILE.read_text(encoding="utf-8")
    body = [
        '<p class="scroll-title">Gematria Oracle</p>',
        '<p class="saved-meta">'
        + "<br>".join(escape(m) for m in _meta(ev))
        + "</p>",
        T.reading_header(
            reading["title"] or "Your Reading",
            reading["opening"],
        ),
        T.key_word(reading["key_word"]),
        T.key_verse(reading["key_verse"]),
    ]
    for name in SECTIONS:
        body.append(T.pardes_section(name, reading[name]))
    body.append(T.counsel(reading["counsel"]))
    if reading["caution"]:
        body.append(
            f'<p class="note">{escape(reading["caution"])}</p>'
        )
    title = escape(reading["title"] or "Your Reading")
    return (
        "<!DOCTYPE html><html><head>"
        '<meta charset="utf-8">'
        '<meta name="viewport" content='
        '"width=device-width, initial-scale=1">'
        f"<title>{title}</title>"
        f"<style>@import url('{FONTS}');"
        f"{css}{SAVED_CSS}</style>"
        '</head><body><div class="stApp">'
        '<div class="block-container">'
        + "".join(body)
        + "</div></div></body></html>"
    )


def build_text(reading, ev):
    kw = reading["key_word"]
    kv = reading["key_verse"]
    lines = ["GEMATRIA ORACLE", ""]
    lines += _meta(ev)
    lines += ["", (reading["title"] or "Your Reading").upper()]
    lines += ["", reading["opening"], ""]
    if kw.get("hebrew"):
        lines.append(
            f"The Word of Your Reading: {kw['hebrew']}"
            f" ({kw.get('say', '')}),"
            f" \"{kw.get('meaning', '')}\""
        )
        if kw.get("value"):
            lines.append(
                f"Number: {kw['value']}"
                f" ({kw.get('method', '')})"
            )
        lines += [kw.get("why", ""), ""]
    if kv.get("hebrew") or kv.get("english"):
        lines += [kv.get("hebrew", ""),
                  f"\"{kv.get('english', '')}\"",
                  kv.get("ref", ""), ""]
    for name in SECTIONS:
        title, hname, said = T.PARDES[name]
        lines += [f"{title.upper()} ({said}, {hname})",
                  reading[name], ""]
    lines += ["COUNSEL FOR YOU", reading["counsel"], ""]
    if reading["caution"]:
        lines.append(reading["caution"])
    return "\n".join(lines)


@st.cache_data(show_spinner=False, max_entries=64)
def card_png(name, hebrew, number, word_he, word_say,
             word_meaning, label="THE WORD OF YOUR READING"):
    """The picture, made once per name."""
    word = {"he": word_he, "say": word_say,
            "meaning": word_meaning}
    return make_card(name, hebrew, number, word, label=label)


def _card_number(ev):
    if ev.get("number"):
        return ev["number"]
    totals = ev.get("totals_forward", {})
    return totals.get("hechrachi") or totals.get("isopsephy") or 0


def share_link(name):
    """A link that opens the app on this name."""
    from urllib.parse import quote
    try:
        host = st.context.headers.get("Host", "")
    except Exception:
        host = ""
    host = host or "gemantria.streamlit.app"
    return f"https://{host}/?name={quote(name)}"


def save_buttons(reading, ev, key):
    phrase = ev.get("seeker_input", "")
    kw = reading.get("key_word", {})
    st.download_button(
        "Save as picture",
        data=card_png(
            phrase.replace("the number ", ""),
            ev.get("spelling", ""),
            _card_number(ev),
            kw.get("hebrew", ""), kw.get("say", ""),
            kw.get("meaning", ""),
        ),
        file_name=_file_name(phrase, "jpg"),
        mime="image/jpeg",
        key=f"save_png_{key}",
        help="A parchment card with the name,"
        " its Hebrew, its number and the word"
        " of the reading.",
    )
    st.download_button(
        "Save this reading (scroll page)",
        data=build_html(reading, ev),
        file_name=_file_name(phrase, "html"),
        mime="text/html",
        key=f"save_html_{key}",
        help="Opens in any browser. To make a"
        " PDF, open it and choose Print, then"
        " Save as PDF.",
    )
    st.download_button(
        "Save as plain text",
        data=build_text(reading, ev),
        file_name=_file_name(phrase, "txt"),
        mime="text/plain",
        key=f"save_txt_{key}",
    )
    if not phrase.startswith("the number "):
        st.caption("Share this name (tap to copy):")
        st.code(share_link(phrase), language=None)
