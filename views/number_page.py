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
from views.search_page import show_finds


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


def finds():
    show(R.section("The 666s"))
    show(R.note(
        "Everything that counts to 666: words"
        " of the Torah, Bible names, and"
        " common first, last and full names."
        " Each way of counting finds"
        " different ones."
    ))
    show_finds(666, "six", history=False)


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


def run():
    finds()
    tester()
    history()
