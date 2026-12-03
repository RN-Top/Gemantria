"""The four Pardes sections, written by
Claude from the evidence on the scroll.
"""

import streamlit as st

from api.interpret import DEFAULT_MODEL
from api.interpret import SECTIONS
from api.interpret import InterpretError
from api.interpret import pardes_reading
from styles import render as R
from styles import tables as T


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _secret(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return default


def show_pardes(evidence, key):
    show(R.section("Pardes · The Orchard"))
    api_key = _secret("ANTHROPIC_API_KEY")
    if not api_key:
        show(R.note(
            "To break the seal on the Pardes,"
            " add"
            " ANTHROPIC_API_KEY in your Streamlit"
            " app's Secrets settings."
        ))
        return

    store = st.session_state.setdefault(
        "pardes", {}
    )
    if key not in store:
        if st.button("Break the Seal"):
            model = _secret(
                "ANTHROPIC_MODEL", DEFAULT_MODEL
            )
            with st.spinner("Reading the four"
                            " levels…"):
                try:
                    store[key] = pardes_reading(
                        evidence, api_key, model
                    )
                except InterpretError as e:
                    st.error(f"Could not read: {e}")
                    return
        else:
            show(R.note(
                "Each reading uses your API key,"
                " so it waits for your tap."
            ))
            return

    reading = store[key]
    for name in SECTIONS:
        show(T.pardes_section(name, reading[name]))
    if reading.get("caution"):
        show(R.note(reading["caution"]))
