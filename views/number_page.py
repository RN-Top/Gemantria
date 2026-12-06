"""The 666 tab: famous claims from
history, and a tester for any name.
"""

from html import escape

import streamlit as st

from ciphers.methods import greek_total
from ciphers.methods import total
from styles import render as R
from transliteration.en_to_gr import prepare_greek
from transliteration.variants import hebrew_spellings
from views.claims import claims
from views.search_page import _index
from views.search_page import _send
from views.search_page import show_finds
from views.pardes import show_reading
from search.remez import hints
from search.name_index import gloss
from search import lexicon as L


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _claim_card(name, alphabet, spelling, value, note):
    cls = "he" if alphabet == "Hebrew" else ""
    d = ' dir="rtl"' if alphabet == "Hebrew" else ""
    return (
        '<div class="claim">'
        f'<div class="claim-name">{escape(name)}</div>'
        f'<div class="claim-sp {cls}"{d}>'
        f"{escape(spelling)}</div>"
        f'<div class="claim-val">{value}'
        f"<span> · {escape(alphabet)}</span></div>"
        f'<p class="claim-note">{escape(note)}</p>'
        "</div>"
    )


def history():
    show(R.section("666 in History"))
    show(R.note(
        "“Let him that hath understanding"
        " count the number of the beast: for"
        " it is the number of a man; and his"
        " number is Six hundred threescore and"
        " six.” Revelation 13:18 (King James)"
    ))
    for c in claims():
        show(_claim_card(*c))


def _rows(name, target):
    """[(spelling, how, value, hit), ...]"""
    rows = []
    for sp, how in hebrew_spellings(name):
        v = total(sp, "hechrachi")
        rows.append((sp, "Hebrew, " + how, v))
        g = total(sp, "gadol")
        if g != v:
            rows.append((
                sp,
                "Hebrew, " + how
                + ", end letters count high",
                g,
            ))
    gr, _ = prepare_greek(name)
    if gr.strip():
        rows.append((gr, "Greek", greek_total(gr)))
    return [(s, h, v, v == target) for s, h, v in rows]


def _table(rows):
    out = ['<table class="cipher-table">',
           "<tr><th>Spelling</th>"
           "<th>How</th><th>Total</th></tr>"]
    for sp, how, v, hit in rows:
        mark = ' class="num hit"' if hit else ' class="num"'
        out.append(
            "<tr>"
            f'<td class="he" dir="auto">{escape(sp)}</td>'
            f'<td class="m-note">{escape(how)}</td>'
            f"<td{mark}>{v}</td>"
            "</tr>"
        )
    out.append("</table>")
    return "".join(out)


def _clear():
    st.session_state["test_name"] = ""
    st.session_state["test_target"] = 666


def pick_number():
    n = st.number_input(
        "Number to find (666, or any number"
        " you want)",
        min_value=1, max_value=99999,
        value=666, step=1,
        key="six_number",
    )
    return int(n)


def finds(n):
    show(R.section(f"The {n}s"))
    show(R.note(
        f"Everything that counts to {n}: words"
        " and names of the Bible, Jewish and"
        " Kabbalistic terms, and common first,"
        " last and full names. Each way of"
        " counting finds different ones."
    ))
    show_finds(n, "six", history=n != 666)


def tester():
    show(R.section("Test Any Name"))
    show(R.note(
        "English names can be spelled several"
        " ways in Hebrew, and each way counts"
        " differently. So this tries them all"
        " and shows how many reach the number."
    ))
    st.button(
        "Start over",
        on_click=_clear,
        key="test_clear",
    )
    name = st.text_input(
        "Name to test",
        placeholder="e.g. Nero, or any name",
        key="test_name",
    )
    target = st.number_input(
        "Number to look for",
        min_value=1, max_value=99999,
        value=666, step=1,
        key="test_target",
    )
    if not name.strip():
        return
    rows = _rows(name, int(target))
    if not rows:
        show(R.note(
            "No letters to count there. Type a"
            " name in English, Hebrew or Greek"
            " letters."
        ))
        return
    hits = sum(1 for r in rows if r[3])
    if hits:
        show(R.banner(
            f"{hits} of {len(rows)} spellings"
            f" reach {int(target)}"
        ))
    else:
        show(R.note(
            f"None of {len(rows)} spellings"
            f" reach {int(target)}."
        ))
    show(_table(rows))
    best = next((r for r in rows if r[3]), rows[0])
    st.button(
        f"Get a full reading for {name}",
        on_click=_send,
        args=(name, best[0]),
        key="test_send",
    )
    show(R.note("Then open the Your Reading tab."))


REV_13 = (
    "And he causeth all, both small and great,"
    " rich and poor, free and bond, to receive"
    " a mark in their right hand, or in their"
    " foreheads: And that no man might buy or"
    " sell, save he that had the mark, or the"
    " name of the beast, or the number of his"
    " name. Here is wisdom. Let him that hath"
    " understanding count the number of the"
    " beast: for it is the number of a man; and"
    " his number is Six hundred threescore and"
    " six. (Revelation 13:16-18, King James)"
)


def _words(n):
    return [
        {"hebrew": w["he"], "meaning": gloss(w, 80),
         "times_in_bible": w["count"],
         "name": w["name"]}
        for w in L.meaningful(
            L.by_value("hechrachi").get(n, []),
            names=True,
        )[:15]
    ]


def _evidence(n):
    """What the number's reading is built
    from. 666 gets its Revelation context."""
    found = _index("hechrachi").get(n, {})
    ws = _words(n)
    ev = {
        "number": n,
        "seeker_input": f"the number {n}",
        "seeker_question": (
            f"What does {n} mean, read the old"
            " way? What does it say to me today?"
        ),
        "note": (
            "This reading is about the number"
            " itself, for whoever asks. Build it"
            " from the words and names below that"
            " count to it."
        ),
        "alphabet": "Hebrew",
        "bible_words_counting_this": ws,
        "history_claims": [
            {"name": nm, "alphabet": a, "spelling": sp,
             "value": v, "source": note}
            for nm, a, sp, v, note in claims() if v == n
        ],
        "jewish_terms_counting_this": [
            {"hebrew": sp, "meaning": nm, "group": how}
            for nm, sp, how in found.get("terms", [])
        ],
        "common_names_counting_this": [
            r[0] for r in found.get("first", [])[:4]
        ] + [r[0] for r in found.get("last", [])[:4]],
    }
    top = next((w for w in ws if not w["name"]), None)
    if n == 666:
        ev["note"] += (
            " Ground it in Revelation 13, and give"
            " the 'Nero Caesar' reading its due as"
            " the one most scholars accept."
        )
        ev["spelling"] = "נרון קסר"
        ev["spelling_source"] = (
            "Nero Caesar in Hebrew letters, the"
            " classic solution of Revelation 13:18"
        )
        ev["scripture"] = REV_13
        ev["remez_hints"] = hints("נרון קסר")
    elif top:
        ev["spelling"] = top["hebrew"]
        ev["spelling_source"] = (
            f"the most common Bible word that"
            f" counts to {n}"
        )
        ev["remez_hints"] = hints(top["hebrew"])
    return ev


def reading_of(n):
    show(R.section(f"The Reading of {n}"))
    what = (
        "what John meant, " if n == 666 else ""
    )
    show(R.note(
        "A full reading of the number itself:"
        f" {what}what the old ways of counting"
        " find, and what it may say today."
    ))
    show_reading(_evidence(n), f"number|{n}", place="six")


def run():
    n = pick_number()
    finds(n)
    reading_of(n)
    tester()
    history()
