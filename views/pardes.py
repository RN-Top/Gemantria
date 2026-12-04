"""The reading: opening, key verse, the
four layers, and counsel. Written by
Claude from the evidence on the scroll.
"""

import streamlit as st

from api.interpret import DEFAULT_MODEL
from api.interpret import SECTIONS
from api.interpret import InterpretError
from api.interpret import pardes_reading
from styles import render as R
from styles import tables as T
from views.save import save_buttons


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return default


def _draw(reading, evidence, key):
    show(T.reading_header(
        reading["title"] or "Your Reading",
        reading["opening"],
    ))
    show(T.key_word(reading["key_word"]))
    show(T.key_verse(reading["key_verse"]))
    for name in SECTIONS:
        show(T.pardes_section(name, reading[name]))
    show(T.counsel(reading["counsel"]))
    if reading["caution"]:
        show(R.note(reading["caution"]))
    save_buttons(reading, evidence, key)


def show_reading(evidence, key):
    """Seal button, then the reading."""
    api_key = _secret("ANTHROPIC_API_KEY")
    if not api_key:
        show(R.note(
            "The reading is not switched on yet:"
            " the app owner needs to add an"
            " ANTHROPIC_API_KEY in Streamlit"
            " Secrets."
        ))
        return

    store = st.session_state.setdefault(
        "readings", {}
    )
    if key in store:
        _draw(store[key], evidence, key)
        return

    show(R.note("Tap the seal for your reading."))
    if not st.button("Break the Seal"):
        return
    model = _secret("ANTHROPIC_MODEL", DEFAULT_MODEL)
    with st.spinner("The scroll is being read…"
                    " (about 30 seconds)"):
        try:
            store[key] = pardes_reading(
                evidence, api_key, model
            )
        except InterpretError as e:
            st.error(
                "The reading could not be made."
                f" Details: {e}"
            )
            return
    _draw(store[key], evidence, key)
