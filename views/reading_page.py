"""The reading tab.

Order on the page:
1. How it works (3 steps)
2. Name, optional question
3. The Hebrew spelling (fixable)
4. The seal and the reading
5. The numbers behind it (folded away)
"""

import streamlit as st

from api.tanakh_books import SCOPES
from ciphers import hippukh as HP
from ciphers.letter_lore import lore
from ciphers.sofit import clean_hebrew
from ciphers.sofit import is_hebrew
from transliteration.variants import bible_spelling
from styles import render as R
from transliteration.en_to_gr import prepare_greek
from transliteration.en_to_he import prepare_hebrew
from views import readings
from views import scripture
from views.index_cache import load_index
from views.pardes import show_reading


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _from_link():
    """A shared link (?name=...) fills the name
    box once, the first time the page opens."""
    try:
        name = st.query_params.get("name", "")
    except Exception:
        name = ""
    if name and "phrase" not in st.session_state:
        st.session_state["phrase"] = name


def run():
    _from_link()

    phrase = st.text_input(
        "1. Your name, or any word",
        placeholder="e.g. Sarah, David, hope",
        key="phrase",
    )
    question = st.text_input(
        "Your question (optional)",
        key="question",
        placeholder="e.g. What should I focus on"
        " this year?",
    )

    with st.expander("More options"):
        script = st.radio(
            "Alphabet",
            ["Hebrew", "Greek"],
            key="alphabet",
            horizontal=True,
            help="Greek counts the same way, used"
            " in early Christian texts.",
        )
        style = st.radio(
            "How to spell English names",
            ["modern", "hebraic"],
            key="style",
            horizontal=True,
            help="modern: the standard way"
            " Israelis spell English names"
            " (Taylor = טיילור). hebraic: Hebrew"
            " habits, for Hebrew names."
            " Bible names always use their"
            " Bible spelling.",
        )
        scope = st.selectbox(
            "Books to search",
            list(SCOPES),
            key="scope",
            help="More books find more matches but"
            " take longer the first time.",
        )

    bible = None
    if script == "Hebrew":
        auto, segs = prepare_hebrew(phrase, style)
        if not is_hebrew(phrase):
            bible = bible_spelling(phrase)
        if bible:
            auto = bible[0]
    else:
        auto, segs = prepare_greek(phrase)

    if not phrase:
        show(R.ornament())
        show(R.note(
            "Write a name above to unroll"
            " the scroll."
        ))
        return

    show(R.section("2. Your Name in " + script))
    spot = st.empty()
    with st.expander("Spelling looks wrong? Fix it"):
        st.caption(
            "English sounds can be spelled more"
            " than one way in Hebrew, and each"
            " spelling counts differently."
        )
        if bible:
            st.write(
                f"{phrase} has a real Hebrew form"
                f" ({bible[1]}), so it is spelled"
                f" {bible[0]}"
            )
        for word in segs:
            row = [f"{e} → {h or '∅'}" for e, h in word]
            st.write(" · ".join(row))
        ek = f"edit_{script}_{phrase}"
        # A spelling sent from the Any Name
        # tab is already in session state.
        if ek not in st.session_state:
            st.session_state[ek] = auto
        fixed = st.text_input(
            "Your spelling", key=ek,
        )

    if script == "Hebrew":
        fixed = clean_hebrew(fixed)
    else:
        fixed, _ = prepare_greek(fixed)

    if not fixed.strip():
        show(R.note("No letters to read yet."))
        return

    with spot.container():
        show(R.script_line(fixed, script))

    rev = HP.reverse_text(fixed, script)

    with st.spinner("Opening the books (the first"
                    " time takes about a minute)…"):
        index = load_index(scope)
    words = index[0]

    show(R.section("3. Your Reading"))
    reading_box = st.container()

    with st.expander("See the numbers behind"
                     " your reading"):
        readings.letters(fixed, rev, script)
        if script == "Hebrew":
            fwd, back = readings.hebrew_ciphers(
                fixed, rev
            )
            sym = readings.symmetry(
                fixed, script, lambda w: w in words
            )
            wit = scripture.show_hebrew(
                fixed, fwd, scope, index
            )
        else:
            fwd, back = readings.greek_ciphers(
                fixed, rev
            )
            sym = readings.symmetry(fixed, script)
            wit = scripture.show_greek(
                fwd["isopsephy"], scope, index
            )

    source = "typed in the original script"
    if bible:
        source = f"spelled {bible[1]}"
    elif segs:
        source = (
            f"an English name spelled in"
            f" {script} letters ({style} style)"
        )

    evidence = {
        "seeker_input": phrase,
        "seeker_question": question or None,
        "alphabet": script,
        "spelling": fixed,
        "spelling_source": source,
        "read_backward": rev,
        "totals_forward": fwd,
        "totals_backward": back,
        "mirror_patterns": sym,
        "books_searched": scope,
    }
    evidence.update(wit)
    if script == "Hebrew":
        evidence["letter_lore"] = lore(fixed)

    with reading_box:
        show_reading(
            evidence,
            f"{script}|{fixed}|{scope}|{question}",
        )

    show(R.ornament())
