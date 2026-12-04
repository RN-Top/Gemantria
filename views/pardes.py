"""The reading: opening, key verse, the
four layers, and counsel. Written by
Claude from the evidence on the scroll.
"""

import streamlit as st

from api.interpret import DEFAULT_MODEL
from api.interpret import SECTIONS
from api.interpret import InterpretError
from api.interpret import pardes_reading
from api.prompt import VOICE_LABELS
from api.prompt import VOICE_NOTES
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


def _old(html, voice):
    """Mark a block for the manuscript look."""
    if voice == "clear" or not html:
        return html
    return html.replace(
        '<div class="', '<div class="old-voice ', 1
    )


def _draw(reading, evidence, key, voice="clear"):
    def show_v(html):
        show(_old(html, voice))

    show_v(T.reading_header(
        reading["title"] or "Your Reading",
        reading["opening"],
    ))
    show_v(T.key_word(reading["key_word"]))
    show_v(T.key_verse(reading["key_verse"]))
    for name in SECTIONS:
        show_v(T.pardes_section(name, reading[name]))
    show_v(T.counsel(reading["counsel"]))
    if voice in VOICE_NOTES:
        show(R.note(VOICE_NOTES[voice]))
    if reading["caution"]:
        show(R.note(reading["caution"]))
    save_buttons(reading, evidence, key)


def show_reading(evidence, key, place="read", auto=False):
    """Seal button, then the reading.
    place keeps widget keys apart when the
    seal appears on more than one tab.
    """
    api_key = _secret("ANTHROPIC_API_KEY")
    if not api_key:
        show(R.note(
            "The reading is not switched on yet:"
            " the app owner needs to add an"
            " ANTHROPIC_API_KEY in Streamlit"
            " Secrets."
        ))
        return

    label = st.radio(
        "Voice of the reading",
        list(VOICE_LABELS),
        key=f"{place}_voice",
    )
    voice = VOICE_LABELS[label]
    key = f"{key}|{voice}"

    store = st.session_state.setdefault(
        "readings", {}
    )
    if key in store:
        _draw(store[key], evidence, key, voice)
        return

    if not auto:
        show(R.note("Tap the seal for your reading."))
        if not st.button("Break the Seal",
                         key=f"{place}_seal"):
            return
    model = _secret("ANTHROPIC_MODEL", DEFAULT_MODEL)
    with st.spinner("The scroll is being read…"
                    " (about 30 seconds)"):
        try:
            store[key] = pardes_reading(
                evidence, api_key, model,
                voice=voice,
            )
        except InterpretError as e:
            st.error(
                "The reading could not be made."
                f" Details: {e}"
            )
            return
    _draw(store[key], evidence, key, voice)
