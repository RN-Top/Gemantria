"""The How It Works tab: what the app
does, and where the method comes from.
"""

from html import escape

import streamlit as st

from styles import render as R


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def para(text):
    show(f'<p class="about">{escape(text)}</p>')


def steps(items):
    """Numbered steps, same look as before."""
    rows = "".join(
        f'<li><span class="step-num">{i}</span>'
        f"<span><b>{escape(t)}.</b> {escape(d)}"
        "</span></li>"
        for i, (t, d) in enumerate(items, 1)
    )
    show(f'<ol class="how-to">{rows}</ol>')


def letters_table():
    rows = [
        ("א Aleph", 1), ("ב Bet", 2), ("ג Gimel", 3),
        ("ד Dalet", 4), ("ה He", 5), ("ו Vav", 6),
        ("ז Zayin", 7), ("ח Het", 8), ("ט Tet", 9),
        ("י Yod", 10), ("כ Kaf", 20), ("ל Lamed", 30),
        ("מ Mem", 40), ("נ Nun", 50), ("ס Samekh", 60),
        ("ע Ayin", 70), ("פ Pe", 80), ("צ Tsadi", 90),
        ("ק Qof", 100), ("ר Resh", 200),
        ("ש Shin", 300), ("ת Tav", 400),
    ]
    cells = "".join(
        f'<div class="lt-cell"><span class="he">'
        f"{escape(n.split()[0])}</span>"
        f"<span>{escape(n.split()[1])}</span>"
        f"<b>{v}</b></div>"
        for n, v in rows
    )
    show(f'<div class="letter-grid" dir="rtl">{cells}</div>')


def run():
    show(R.section("What This App Does"))
    para(
        "In Hebrew, every letter is also a"
        " number. Before there were separate"
        " number signs, the alphabet itself was"
        " used to count, so every word and name"
        " adds up to a number. Gematria is the"
        " old Jewish practice of reading"
        " meaning in those numbers: when two"
        " words share a number, the teachers"
        " took it as a hint that their meanings"
        " are joined."
    )
    letters_table()

    show(R.section("How Your Reading Is Made"))
    steps([
        ("Your name becomes Hebrew letters",
         "English has no single Hebrew"
         " spelling, so the app makes a first"
         " guess and you can correct it."),
        ("It is counted six old ways",
         "The usual values; end-of-word"
         " letters counted high; zeros"
         " dropped; each letter's place in the"
         " alphabet; and two alphabet codes,"
         " Atbash (flipped end to end) and"
         " Albam (folded in half)."),
        ("It is read backward",
         "Reading letters in reverse is old:"
         " Sefer Yetzirah notes that ענג"
         " (delight) reversed is נגע"
         " (plague)."),
        ("It searches the Hebrew Bible",
         "The app reads every word of the"
         " Hebrew Bible, counts it, and finds"
         " the words and verses that share your"
         " numbers. The text comes from"
         " Sefaria, a free library of Jewish"
         " texts."),
        ("The reading is written",
         "Claude, an AI, writes the reading in"
         " four levels, using only the verses"
         " and numbers the app found, plus a"
         " short list of checked classical"
         " teachings."),
    ])

    show(R.section("The Four Levels"))
    para(
        "Jewish teachers read scripture on four"
        " levels, called Pardes, which means"
        " \"orchard.\" Peshat is the plain"
        " meaning. Remez is the hint, often a"
        " number. Derash is the lesson drawn"
        " out, as in the Midrash. Sod is the"
        " secret, the mystical layer of the"
        " Kabbalah. The name Pardes for this"
        " fourfold way was given by Kabbalists"
        " in 13th-century Spain."
    )

    show(R.section("A Short History"))
    para(
        "Greeks and Jews both used their"
        " alphabets as numbers in the centuries"
        " around the time of Jesus. On a wall"
        " in Pompeii, buried in 79 AD, someone"
        " wrote: \"I love her whose number is"
        " 545.\" The Book of Revelation asks its"
        " readers to \"count the number\" 666."
    )
    para(
        "The rabbis counted gematria among the"
        " 32 rules for interpreting scripture"
        " attributed to Rabbi Eliezer son of"
        " Rabbi Yose the Galilean. The Talmud"
        " notes that Eliezer, Abraham's servant,"
        " counts to 318, the number of men"
        " Abraham led to war in Genesis 14. In"
        " the Middle Ages the Ba'al HaTurim"
        " wrote a whole Torah commentary full of"
        " number hints, and the Kabbalists"
        " made the letters themselves a path to"
        " the hidden meaning of the world."
    )

    show(R.section("What It Is, and What It Is Not"))
    para(
        "This app uses only the traditional"
        " Hebrew methods and the Greek numbers"
        " of the early Christian era. It does"
        " not use the modern \"English"
        " gematria\" where A is 1 and B is 2,"
        " which has no ancient roots."
    )
    para(
        "A reading is a teaching, the way the"
        " old commentators read a word, not a"
        " prediction. For an English name, the"
        " links to scripture are hints, not"
        " history."
    )
    show(R.ornament())
