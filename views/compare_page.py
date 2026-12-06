"""Compare two names (a mode of Any Name)."""

from html import escape

import streamlit as st

from search.compare import compare
from search.compare import spell
from styles import render as R
from views.pardes import show_reading
from views.save import card_png


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _name_box(label, key):
    """Name, then its Hebrew (fixable)."""
    name = st.text_input(label, key=key).strip()
    if not name:
        return "", ""
    he, how = spell(name)
    sk = f"{key}_sp_{name}"
    if sk not in st.session_state:
        st.session_state[sk] = he
    fixed = st.text_input(
        f"Hebrew for {name} ({how})", key=sk,
    ).strip()
    return name, fixed or he


def _chips(words):
    if not words:
        return '<p class="note">No common Bible word.</p>'
    items = "".join(
        '<div class="word-chip">'
        f'<div class="chip-he he" dir="rtl">{escape(w["hebrew"])}</div>'
        f'<div class="chip-meta">{escape(w["say"])}:'
        f' {escape(w["meaning"])}</div></div>'
        for w in words
    )
    return f'<div class="word-list">{items}</div>'


def _pair_card(c):
    a, b = c["a"], c["b"]
    return (
        '<div class="pair">'
        '<div class="pair-side">'
        f'<div class="pair-name">{escape(a["name"])}</div>'
        f'<div class="pair-he he" dir="rtl">{escape(a["hebrew"])}</div>'
        f'<div class="pair-num">{a["totals"]["hechrachi"]}</div></div>'
        '<div class="pair-plus">+</div>'
        '<div class="pair-side">'
        f'<div class="pair-name">{escape(b["name"])}</div>'
        f'<div class="pair-he he" dir="rtl">{escape(b["hebrew"])}</div>'
        f'<div class="pair-num">{b["totals"]["hechrachi"]}</div></div>'
        "</div>"
        f'<div class="total"><div class="total-label">Together</div>'
        f'<div class="total-num">{c["together"]}</div></div>'
    )


def run():
    show(R.note(
        "Two names side by side: what numbers"
        " they share, and what they count to"
        " together."
    ))
    name_a, he_a = _name_box("First name", "cmp_a")
    name_b, he_b = _name_box("Second name", "cmp_b")
    if not (he_a and he_b):
        return
    c = compare(name_a, he_a, name_b, he_b)

    show(_pair_card(c))

    show(R.section("A Reading of the Two Names"))
    evidence = {
        "seeker_input": f"{name_a} and {name_b}",
        "seeker_question": (
            "What do these two names share, and"
            " what do they say together?"
        ),
        "note": (
            "A reading of two names side by side."
            " Read what each name means, what"
            " numbers they share, and what their"
            " combined number holds. Speak of the"
            " bond kindly; never predict the"
            " future of the relationship."
        ),
        "alphabet": "Hebrew",
        "spelling": f"{he_a} + {he_b}",
        "number": c["together"],
        "comparison": c,
    }
    show_reading(evidence, f"pair|{he_a}|{he_b}",
                 place="pair", auto=True)


    show(R.section("Numbers They Share"))
    if c["same_way"]:
        for v, m, _ in c["same_way"]:
            show(R.banner(f"Both count to {v} in {m}"))
    if c["cross_way"]:
        lines = "".join(
            f"<li>{v}: {escape(name_a)} in {escape(ma)},"
            f" {escape(name_b)} in {escape(mb)}</li>"
            for v, ma, mb in c["cross_way"]
        )
        show(f'<ul class="sign-words">{lines}</ul>')
    if not (c["same_way"] or c["cross_way"]):
        show(R.note("No shared number in the eleven"
                    " ways of counting."))
    if c["common_letters"]:
        show(R.note(
            "Letters both names hold: "
            + " ".join(c["common_letters"])
        ))

    show(R.section(f"Together: {c['together']}"))
    if c["together_meaning"]:
        show(f'<p class="about">{escape(c["together_meaning"])}</p>')
    show(_chips(c["together_words"]))

    top = (c["together_words"] or [{}])[0]
    st.download_button(
        "Save as picture",
        data=card_png(
            f"{name_a} & {name_b}", f"{he_a} · {he_b}",
            c["together"], top.get("hebrew", ""),
            top.get("say", ""), top.get("meaning", ""),
            label="TOGETHER THEY SHARE A NUMBER WITH",
        ),
        file_name="Gematria - two names.jpg",
        mime="image/jpeg",
        key=f"cmp_png_{he_a}_{he_b}",
    )

