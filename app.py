"""Gematria Oracle: the scroll page.

This step: spelling, letter table,
standard totals, Hippukh reversal and
palindrome check. Full cipher suite and
Sefaria come next.
"""

import streamlit as st

from ciphers import hippukh as HP
from ciphers.sofit import clean_hebrew
from styles import render as R
from styles.loader import load_scroll
from transliteration.en_to_gr import prepare_greek
from transliteration.en_to_he import prepare_hebrew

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

if script == "Hebrew":
    style = st.radio(
        "Spelling style",
        ["hebraic", "modern"],
        horizontal=True,
    )
    auto, segs = prepare_hebrew(phrase, style)
else:
    auto, segs = prepare_greek(phrase)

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

rev = HP.reverse_text(fixed, script)
hits, axis = HP.mirror_positions(fixed, script)

# ----- Forward reading -----
show(R.section("Forward Reading"))
show(R.script_line(fixed, script))
show(R.interlinear(fixed, script, hits, axis))
show(R.total(
    "Standard value",
    R.total_of(fixed, script),
))

# ----- Hippukh: reversed reading -----
show(R.section("Hippukh · Reversed Reading"))
show(R.script_line(rev, script))
show(R.interlinear(rev, script, hits, axis))
show(R.total(
    "Standard value",
    R.total_of(rev, script),
))

# ----- Symmetry -----
show(R.section("Mirror Symmetry"))
if HP.is_palindrome(fixed, script):
    show(R.banner(
        "Palindrome: it reads the same"
        " in both directions"
    ))
pairs = HP.mirror_pairs(fixed, script)
same = sum(1 for p in pairs if p[4])
if pairs:
    show(R.note(
        f"{same} of {len(pairs)} letter pairs"
        " mirror each other (shaded in gold)."
    ))
show(R.note(
    "Semordnilap check (reversed words"
    " found in the lexicon) arrives with"
    " the Sefaria step."
))
show(R.ornament())
