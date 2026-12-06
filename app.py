"""Gematria Oracle: the scroll page.

Six tabs: the personal reading, any name,
the number 666, signs in the news,
scripture codes, and how it works.
"""

import streamlit as st

from styles import render as R
from styles.loader import load_scroll
from views import about_page
from views import codes_page
from views import number_page
from views import reading_page
from views import search_page
from views import signs_page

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
    "Every Hebrew letter is also a number."
    " What does your name count to?",
))

(tab_read, tab_num, tab_666, tab_signs,
 tab_codes, tab_how) = st.tabs([
    "Your Reading", "Any Name", "666", "Signs",
    "Scripture Codes", "How It Works",
])

# The other tabs are drawn first: the
# reading tab may end early with "return".
with tab_num:
    search_page.run()

with tab_666:
    number_page.run()

with tab_signs:
    signs_page.run()

with tab_codes:
    codes_page.run()

with tab_how:
    about_page.run()

with tab_read:
    reading_page.run()
