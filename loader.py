"""Injects the scroll stylesheet."""

from pathlib import Path

import streamlit as st

CSS_FILE = Path(__file__).with_name("scroll.css")

FONTS = (
    "https://fonts.googleapis.com/css2"
    "?family=Cinzel:wght@500;700"
    "&family=EB+Garamond:ital,wght@"
    "0,400;0,600;1,400"
    "&family=Frank+Ruhl+Libre:wght@"
    "400;500;700"
    "&display=swap"
)


def load_scroll():
    """Call once, right after
    st.set_page_config().
    """
    css = CSS_FILE.read_text(encoding="utf-8")
    html = (
        "<style>"
        f"@import url('{FONTS}');"
        f"{css}"
        "</style>"
    )
    st.markdown(html, unsafe_allow_html=True)
