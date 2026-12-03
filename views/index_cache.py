"""Cached Tanakh index and Sefaria calls.

The first load of a scope downloads the
books; after that Streamlit keeps it.
"""

import streamlit as st

from api import sefaria
from api.tanakh_books import books_for
from api.tanakh_index import build_index
from api.tanakh_index import by_value
from ciphers import methods as M


@st.cache_resource(show_spinner=False)
def load_index(scope):
    return build_index(books_for(scope))


@st.cache_resource(show_spinner=False)
def value_groups(scope, method):
    words, _, _ = load_index(scope)
    return by_value(
        words, lambda w: M.total(w, method)
    )


@st.cache_data(show_spinner=False, ttl=86400)
def lexicon(word):
    return sefaria.lexicon(word)


@st.cache_data(show_spinner=False, ttl=86400)
def english(ref):
    return sefaria.english_verse(ref)
