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
        ("It is counted eleven old ways",
         "The usual values; end-of-word"
         " letters counted high; zeros"
         " dropped; each letter's place in the"
         " alphabet; three alphabet codes"
         " (Atbash, Albam, Avgad); each letter"
         " spelled out as its name (Milui) and"
         " the hidden part of that name"
         " (Ne'elam); a running count"
         " (Hakadmi); and plus one for the"
         " word as a whole (Kolel). Some"
         " letters can be spelled out more"
         " than one way (ה as הא or הי); the"
         " app uses one common spelling, so"
         " Milui is one tradition among"
         " several."),
        ("It is read backward",
         "Reading letters in reverse is old:"
         " Sefer Yetzirah notes that ענג"
         " (delight) reversed is נגע"
         " (plague)."),
        ("It searches the Hebrew Bible",
         "All 8,674 words and names of the"
         " Hebrew Bible are counted, with their"
         " meanings and roots, so the app finds"
         " every word that shares your"
         " numbers, and the verses where they"
         " appear."),
        ("It ranks the hints",
         "Links the sages taught come first,"
         " then words from the same Hebrew"
         " root, words read backward or"
         " rearranged, words that match in"
         " several ways of counting, and last,"
         " plain number matches."),
        ("The reading is written",
         "Claude, an AI, writes the reading in"
         " four levels, using only the verses"
         " and numbers the app found, plus a"
         " short list of checked classical"
         " teachings."),
    ])

    show(R.section("How English Names Are Spelled"))
    para(
        "Bible names keep their Bible spelling:"
        " David is דוד, as in scripture. Other"
        " names follow the way Israelis write"
        " foreign names, the practice of the"
        " Academy of the Hebrew Language:"
    )
    steps([
        ("I, O and U are written",
         "with yod (י) and vav (ו); A and E"
         " inside a word are usually left"
         " unwritten, as in Hebrew."),
        ("V and W inside a name are וו",
         "Kevin is קווין. At the end, V is ב:"
         " Steve is סטיב."),
        ("The \"ay\" sound is יי",
         "Taylor is טיילור, Ray is ריי."),
        ("A silent final E makes a long vowel",
         "Kate is קייט, Grace is גרייס."),
        ("CH, J and TH get their Israeli forms",
         "צ׳ for church, ג׳ for John, ת for"
         " Thomas; a final A is ה (Lisa is"
         " ליסה)."),
    ])
    para(
        "You can always see and change the"
        " spelling, because a different"
        " spelling is a different number."
    )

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
    show(R.section("Sources"))
    para(
        "Hebrew Bible words, meanings and roots:"
        " Strong's Hebrew Dictionary (public"
        " domain). Word counts: original work of"
        " the Open Scriptures Hebrew Bible,"
        " available at"
        " https://github.com/openscriptures/morphhb"
        " (CC BY 4.0), based on the Westminster"
        " Leningrad Codex. Verses and"
        " dictionary entries: Sefaria."
        " English verses quoted on the cards:"
        " King James Version."
    )
    para(
        "A reading is a teaching, the way the"
        " old commentators read a word, not a"
        " prediction. For an English name, the"
        " links to scripture are hints, not"
        " history."
    )
    show(R.ornament())
