"""Gematria Oracle: the scroll page.

Spelling, six measures, Hippukh,
scripture witnesses, and the Pardes.
"""

import streamlit as st

from api.tanakh_books import SCOPES
from ciphers import hippukh as HP
from ciphers.sofit import clean_hebrew
from styles import render as R
from styles.loader import load_scroll
from transliteration.en_to_gr import prepare_greek
from transliteration.en_to_he import prepare_hebrew
from views import readings
from views import scripture
from views.index_cache import load_index
from views.pardes import show_pardes

st.set_page_config(
    page_title="Gematria Oracle",
    page_icon="📜",
    layout="centered",
)
load_scroll()


def show(html):
    st.markdown(html, unsafe_allow_html=True)


show(R.title(
    "Gematria Oracle",
    "Letters, numbers and the four"
    " gates of Pardes",
))
show(R.ornament())

script = st.radio(
    "Script", ["Hebrew", "Greek"],
    horizontal=True,
)
phrase = st.text_input(
    "Name or phrase (English or the"
    " original script)",
)

style = "hebraic"
if script == "Hebrew":
    style = st.radio(
        "Spelling style",
        ["hebraic", "modern"],
        horizontal=True,
    )
    auto, segs = prepare_hebrew(phrase, style)
else:
    auto, segs = prepare_greek(phrase)

scope = st.selectbox(
    "Books to search", list(SCOPES)
)

if not phrase:
    show(R.note("Write a name to unroll"
                " the scroll."))
    st.stop()

with st.expander("How it was spelled"):
    for word in segs:
        row = [f"{e} → {h or '∅'}" for e, h in word]
        st.write(" · ".join(row))
    if not segs:
        st.write("Typed in the original script.")

fixed = st.text_input(
    "Correct the spelling on the scroll",
    value=auto,
    key=f"edit_{script}_{phrase}",
)

if script == "Hebrew":
    fixed = clean_hebrew(fixed)
else:
    fixed, _ = prepare_greek(fixed)

if not fixed.strip():
    show(R.note("No letters to read yet."))
    st.stop()

rev = HP.reverse_text(fixed, script)

with st.spinner("Gathering the scrolls"
                " (first time takes a minute)…"):
    index = load_index(scope)
words = index[0]

readings.letters(fixed, rev, script)

if script == "Hebrew":
    fwd, back = readings.hebrew_ciphers(fixed, rev)
    sym = readings.symmetry(
        fixed, script, lambda w: w in words
    )
    wit = scripture.show_hebrew(
        fixed, fwd, scope, index
    )
else:
    fwd, back = readings.greek_ciphers(fixed, rev)
    sym = readings.symmetry(fixed, script)
    wit = scripture.show_greek(
        fwd["isopsephy"], scope, index
    )

source = "typed in the original script"
if segs:
    source = (
        f"transliterated from English"
        f" ({style} style), checked by the user"
    )

evidence = {
    "input": phrase,
    "script": script,
    "spelling": fixed,
    "spelling_source": source,
    "reversed": rev,
    "totals_forward": fwd,
    "totals_reversed": back,
    "symmetry": sym,
    "books_searched": scope,
}
evidence.update(wit)

show_pardes(evidence, f"{script}|{fixed}|{scope}")
show(R.ornament())
