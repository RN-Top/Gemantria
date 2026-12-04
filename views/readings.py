"""Forward, reversed, ciphers, symmetry."""

import streamlit as st

from ciphers import hippukh as HP
from ciphers import methods as M
from styles import render as R
from styles import tables as T


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def letters(fixed, rev, script):
    """Interlinear forward and reversed."""
    hits, axis = HP.mirror_positions(fixed, script)
    show(R.section("Letter by Letter"))
    show(R.script_line(fixed, script))
    show(R.interlinear(fixed, script, hits, axis))
    show(R.section("Read Backward"))
    show(R.script_line(rev, script))
    show(R.interlinear(rev, script, hits, axis))


def hebrew_ciphers(fixed, rev):
    """Six methods, both directions.
    Returns (forward, reversed) totals.
    """
    fwd = M.all_totals(fixed)
    back = M.all_totals(rev)
    rows = []
    for key, name, hname, note in M.HEBREW_METHODS:
        rows.append(
            (name, hname, note, fwd[key], back[key])
        )
    show(R.section("Old Ways of Counting"))
    show(T.cipher_table(rows))
    show(T.swap_line(
        "Alphabet flipped (Atbash)",
        M.swapped_text(fixed, "atbash"),
    ))
    show(T.swap_line(
        "Alphabet folded (Albam)",
        M.swapped_text(fixed, "albam"),
    ))
    show(T.swap_line(
        "Each letter moved on (Avgad)",
        M.swapped_text(fixed, "avgad"),
    ))
    root = M.digital_root(fwd["hechrachi"])
    show(R.note(
        f"Add the digits until one is left:"
        f" {root}. Underlined totals change"
        " when the name is read backward."
    ))
    return fwd, back


def greek_ciphers(fixed, rev):
    fwd = M.greek_total(fixed)
    back = M.greek_total(rev)
    show(R.section("Greek Count"))
    show(T.cipher_table([(
        "Milesian isopsephy", "",
        "Standard Greek numerals",
        fwd, back,
    )]))
    show(R.note(
        f"Digital root: {M.digital_root(fwd)}"
    ))
    return {"isopsephy": fwd}, {"isopsephy": back}


def symmetry(fixed, script, lookup=None):
    """Palindrome, mirror pairs and
    semordnilaps. Returns a summary dict.
    """
    show(R.section("Mirror Patterns"))
    pal = HP.is_palindrome(fixed, script)
    if pal:
        show(R.banner(
            "It reads the same forward"
            " and backward"
        ))
    pairs = HP.mirror_pairs(fixed, script)
    same = sum(1 for p in pairs if p[4])
    if pairs:
        show(R.note(
            f"{same} of {len(pairs)} letters match"
            " their mirror partner (gold)."
            " Touch a letter to see its partner."
        ))
    found = []
    if lookup is not None:
        found = HP.semordnilaps(fixed, lookup, script)
        for word, back in found:
            show(R.banner(
                f"Read backward, {word} becomes"
                f" {back}, a word in the Bible"
            ))
    return {
        "palindrome": pal,
        "mirror_pairs": f"{same} of {len(pairs)}",
        "semordnilaps": [
            {"word": w, "reversed": b}
            for w, b in found
        ],
    }
