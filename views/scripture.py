"""Witnesses in scripture: where the words
appear, what they mean, and which words
share their number.
"""

import streamlit as st

from api.sefaria import sefaria_link
from ciphers import methods as M
from styles import render as R
from styles import tables as T
from views import index_cache as C

SHOW_WORDS = 12
TELL_AI = 8
MAX_VERSES = 4


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def attested(fixed, words, verses):
    """Input words found in the scope."""
    out = {}
    for w in fixed.split():
        if w in words:
            count, refs = words[w]
            out[w] = {"count": count, "refs": refs}
    if out:
        items = [
            (w, d["count"], d["refs"][0])
            for w, d in out.items()
        ]
        show(R.note("Found in the text itself:"))
        show(T.word_list(items))
    else:
        show(R.note(
            "This exact spelling does not appear"
            " in the chosen books."
        ))
    return out


def lexicon_entries(fixed):
    out = {}
    for w in fixed.split()[:3]:
        entries = C.lexicon(w)
        if entries:
            out[w] = entries
            show(T.lexicon_block(w, entries))
    return out


def equals(scope, method, value, words):
    groups = C.value_groups(scope, method)
    found = groups.get(value, [])
    items = [
        (w, words[w][0], words[w][1][0])
        for w in found[:SHOW_WORDS]
    ]
    show(T.word_list(items))
    return [
        {"word": w, "count": c, "first_ref": r}
        for w, c, r in items[:TELL_AI]
    ]


def verses_for(refs, verses):
    out = []
    for ref in refs[:MAX_VERSES]:
        he = verses.get(ref, "")
        en = C.english(ref)
        show(T.verse_block(
            ref, he, en, sefaria_link(ref)
        ))
        out.append({"ref": ref, "hebrew": he,
                    "english": en})
    return out


def show_hebrew(fixed, fwd, scope, index):
    """Returns evidence for the Pardes."""
    words, verses, missing = index
    show(R.section("Witnesses in Scripture"))
    if missing:
        show(R.note(
            "Could not load: " + ", ".join(missing)
        ))
    found = attested(fixed, words, verses)
    lex = lexicon_entries(fixed)

    show(R.note("Words of equal value:"))
    labels = {
        M.METHOD_NAMES[k]: k
        for k in ("hechrachi", "gadol",
                  "siduri", "atbash")
    }
    pick = st.selectbox(
        "Measure for matching", list(labels)
    )
    key = labels[pick]
    eq = {}
    eq[pick] = equals(scope, key, fwd[key], words)
    if key != "hechrachi":
        name = M.METHOD_NAMES["hechrachi"]
        eq[name] = [
            {"word": w, "count": words[w][0],
             "first_ref": words[w][1][0]}
            for w in C.value_groups(
                scope, "hechrachi"
            ).get(fwd["hechrachi"], [])[:TELL_AI]
        ]

    refs = []
    for d in found.values():
        refs += d["refs"][:2]
    for item in eq[pick][:2]:
        refs.append(item["first_ref"])
    seen = []
    for r in refs:
        if r not in seen:
            seen.append(r)
    with st.expander("Verses where they appear"):
        sample = verses_for(seen, verses)

    return {
        "attested_in_scripture": found,
        "lexicon": lex,
        "equal_value_words": eq,
        "verses": sample,
    }


def show_greek(total, scope, index):
    """Hebrew words with the same value
    as the Greek isopsephy total.
    """
    words, verses, _ = index
    show(R.section("Witnesses in Scripture"))
    show(R.note(
        "Hebrew words of the Tanakh whose"
        " standard value equals this"
        " isopsephy total:"
    ))
    eq = equals(scope, "hechrachi", total, words)
    return {"hebrew_words_equal_value": eq}
