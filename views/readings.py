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
    show(R.section("Forward Reading"))
    show(R.script_line(fixed, script))
    show(R.interlinear(fixed, script, hits, axis))
    show(R.section("Hippukh · Reversed Reading"))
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
    show(R.section("The Six Measures"))
    show(T.cipher_table(rows))
    show(T.swap_line(
        "Atbash spelling",
        M.swapped_text(fixed, "atbash"),
    ))
    show(T.swap_line(
        "Albam spelling",
        M.swapped_text(fixed, "albam"),
    ))
    root = M.digital_root(fwd["hechrachi"])
    show(R.note(
        f"Digital root of the standard value:"
        f" {root}. A double line marks a total"
        " that changes when reversed (only"
        " final forms can change it)."
    ))
    return fwd, back


def greek_ciphers(fixed, rev):
    fwd = M.greek_total(fixed)
    back = M.greek_total(rev)
    show(R.section("Isopsephy"))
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
    show(R.section("Mirror Symmetry"))
    pal = HP.is_palindrome(fixed, script)
    if pal:
        show(R.banner(
            "Palindrome: it reads the same"
            " in both directions"
        ))
    pairs = HP.mirror_pairs(fixed, script)
    same = sum(1 for p in pairs if p[4])
    if pairs:
        show(R.note(
            f"{same} of {len(pairs)} letter pairs"
            " mirror each other (shaded in gold)."
        ))
    found = []
    if lookup is not None:
        found = HP.semordnilaps(fixed, lookup, script)
        for word, back in found:
            show(R.banner(
                f"Semordnilap: {word} reversed is"
                f" {back}, a word of scripture"
            ))
    return {
        "palindrome": pal,
        "mirror_pairs": f"{same} of {len(pairs)}",
        "semordnilaps": [
            {"word": w, "reversed": b}
            for w, b in found
        ],
    }
