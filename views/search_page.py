"""The Any Name tab. Two directions:

- Name to number: type any name, pick
  the spelling, see its number and what
  in scripture shares it.
- Number to names: type a number, see
  Bible words and names (with meanings),
  Jewish and Kabbalistic terms, and
  first, last and full names that reach it.
"""

from html import escape

import streamlit as st

from ciphers.methods import greek_total
from ciphers.methods import total
from styles import render as R
from transliteration.en_to_gr import prepare_greek
from transliteration.variants import hebrew_spellings
from search.name_index import METHODS
from search.name_index import build
from views.claims import claims
from views.save import card_png

# group key, heading, how many to show
GROUPS = [
    ("words", "Words of the Bible", 24),
    ("bible", "Names in the Bible", 24),
    ("terms", "Jewish and Kabbalistic Terms", 24),
    ("first", "First Names", 40),
    ("last", "Last Names", 40),
]


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def _chips(items):
    """items: [(top, Hebrew, bottom)]"""
    out = ['<div class="word-list">']
    for top, he, bottom in items:
        out.append(
            '<div class="word-chip">'
            f'<div class="chip-meta">{escape(top)}</div>'
            f'<div class="chip-he he" dir="rtl">'
            f"{escape(he)}</div>"
            f'<div class="chip-meta">{escape(bottom)}</div>'
            "</div>"
        )
    out.append("</div>")
    return "".join(out)


def _send(name, spelling):
    """Fill the Your Reading tab."""
    st.session_state["phrase"] = name
    st.session_state[f"edit_Hebrew_{name}"] = spelling


def _file_name(name):
    clean = "".join(
        c for c in name if c.isalnum() or c == " "
    )[:40].strip() or "name"
    return f"Gematria - {clean}.jpg"


def _pick_spelling(name):
    options = hebrew_spellings(name)
    if not options:
        show(R.note(
            "No letters to count there. Type a"
            " name in English, Hebrew or Greek"
            " letters."
        ))
        return ""
    labels = [
        f"{sp}  =  {total(sp, 'hechrachi')}"
        f"   ({how})"
        for sp, how in options
    ]
    show(R.note(
        "English names can be written more"
        " than one way in Hebrew, and each way"
        " has its own number. Pick the one"
        " that looks right, or type your own."
    ))
    i = st.radio(
        "Hebrew spelling",
        list(range(len(labels))),
        format_func=lambda k: labels[k],
        key=f"any_pick_{name}",
    )
    own = st.text_input(
        "Or type the Hebrew yourself",
        key=f"any_own_{name}",
    )
    own_opts = hebrew_spellings(own) if own.strip() else []
    if own_opts:
        return own_opts[0][0]
    return options[i or 0][0]


def _numbers(name, spelling):
    std = total(spelling, "hechrachi")
    high = total(spelling, "gadol")
    gr, _ = prepare_greek(name)
    rows = [("Standard count", std)]
    if high != std:
        rows.append(("End letters count high", high))
    if gr.strip():
        rows.append(
            (f"Greek count ({gr})", greek_total(gr))
        )
    show(R.script_line(spelling, "Hebrew"))
    show(R.total("Standard count", std))
    others = " · ".join(
        f"{label}: {v}" for label, v in rows[1:]
    )
    if others:
        show(R.note(others))
    return std


def render_groups(target, method, history=True):
    """Everything that counts to target,
    group by group. Returns True if any.
    """
    with st.spinner("Counting…"):
        index = _index(method)
    groups = index.get(target, {})
    found = False

    if history:
        for name, alpha, sp, v, note in claims():
            if v == target:
                found = True
                show(R.banner(f"{name}: {sp} = {v}"))

    for key, title, limit in GROUPS:
        rows = groups.get(key, [])
        if key == "terms" and method == "greek":
            title = "Greek Terms"
        if rows:
            found = True
            show(R.section(title))
            show(_name_chips(rows, limit))

    full = _full_names(index, target, limit=200)
    if full:
        found = True
        show(R.section("Full Names"))
        show(_name_chips(full[:30]))
        if len(full) > 30:
            with st.expander(
                f"Show more full names"
                f" ({len(full) - 30} more)"
            ):
                show(_name_chips(full[30:], limit=200))

    if found:
        show(R.note(
            "Under each English name is the"
            " Hebrew spelling that reaches the"
            " number; under each Bible word, how"
            " often it appears in the Bible."
        ))
    else:
        show(R.note("Nothing reaches this number"
                    " exactly. Try a nearby one."))
    return found


def _shares(std):
    show(R.section(f"What Else Counts to {std}"))
    render_groups(std, "hechrachi")


def _picture(name, spelling, std):
    """Parchment card: name, Hebrew, number,
    and the Bible word that shares it."""
    from search import lexicon as L
    from search.name_index import gloss
    pool = [w for w in L.meaningful(
        L.by_value("hechrachi").get(std, []))
        if w["he"] != spelling]
    he = say = meaning = ""
    if pool:
        w = pool[0]
        he, say, meaning = w["he"], w["say"], gloss(w, 40)
    st.download_button(
        "Save as picture",
        data=card_png(name, spelling, std, he, say, meaning,
                      label="SHARES ITS NUMBER WITH"),
        file_name=_file_name(name),
        mime="image/jpeg",
        key=f"any_png_{name}_{spelling}",
    )


def name_mode():
    name = st.text_input(
        "Any name: yours, a friend's,"
        " anyone's",
        placeholder="e.g. Sarah Johnson, Elvis",
        key="any_name",
    ).strip()
    if not name:
        return
    spelling = _pick_spelling(name)
    if not spelling.strip():
        return
    std = _numbers(name, spelling)
    _picture(name, spelling, std)
    _shares(std)

    st.button(
        "Get a full reading for this name",
        on_click=_send,
        args=(name, spelling),
        key="search_send",
    )
    show(R.note(
        "Then open the Your Reading tab"
        " at the top."
    ))


@st.cache_resource(show_spinner=False)
def _index(method):
    return build(method)


def _name_chips(rows, limit=40):
    return _chips([
        (name, sp, how) for name, sp, how in rows[:limit]
    ])


def _full_names(index, target, limit=30):
    """First + last pairs that reach it."""
    firsts = {}
    lasts = {}
    for v, groups in index.items():
        for name, sp, _ in groups.get("first", []):
            firsts.setdefault(name, []).append((v, sp))
        for name, sp, _ in groups.get("last", []):
            lasts.setdefault(name, []).append((v, sp))
    by_value = {}
    for name, opts in lasts.items():
        for v, sp in opts:
            by_value.setdefault(v, []).append((name, sp))
    out = []
    used_last = set()
    # One full name per first name, and
    # each last name used once, for variety
    for first, opts in firsts.items():
        pick = None
        for v, sp in opts:
            for last, lsp in by_value.get(target - v, []):
                if last not in used_last:
                    pick = (last, sp, lsp)
                    break
            if pick:
                break
        if pick:
            last, sp, lsp = pick
            used_last.add(last)
            out.append((
                f"{first} {last}",
                f"{sp} {lsp}",
                "first + last name",
            ))
            if len(out) >= limit:
                break
    return out


def show_finds(target, prefix, history=True):
    """Counting switch, then all matches.
    prefix keeps widget keys apart when
    used on two tabs.
    """
    label = st.radio(
        "Way of counting",
        list(METHODS),
        horizontal=True,
        key=f"{prefix}_method",
    )
    render_groups(target, METHODS[label], history)


def number_mode():
    target = int(st.number_input(
        "Number",
        min_value=1, max_value=99999,
        value=666, step=1,
        key="search_number",
    ))
    show_finds(target, "search")


def run():
    show(R.section("Look Up Any Name"))
    mode = st.radio(
        "What do you want to find?",
        ["Name to number", "Number to names",
         "Compare two names"],
        horizontal=True,
        key="any_mode",
    )
    if mode == "Name to number":
        name_mode()
    elif mode == "Number to names":
        number_mode()
    else:
        from views import compare_page
        compare_page.run()
