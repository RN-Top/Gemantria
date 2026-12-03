"""Core checks. Run from the repo root:

    python -m tests.test_core
"""

from ciphers.hebrew_letters import KATAN
from ciphers.hebrew_letters import ORDINAL
from ciphers.hebrew_letters import STANDARD
from ciphers import hippukh as HP
from ciphers.greek_letters import VALUES
from ciphers.sofit import apply_sofit
from ciphers.sofit import clean_hebrew
from ciphers.substitution_maps import ALBAM
from ciphers.substitution_maps import ATBASH
from transliteration.en_to_gr import prepare_greek
from transliteration.en_to_he import prepare_hebrew


def test_tables():
    assert len(STANDARD) == 22
    assert sum(STANDARD.values()) == 1495
    assert ORDINAL["ת"] == 22
    assert KATAN["ק"] == 1
    assert KATAN["ת"] == 4
    assert len(VALUES) == 27
    assert VALUES["ϡ"] == 900


def test_swaps():
    assert ATBASH["א"] == "ת"
    assert ATBASH["ת"] == "א"
    assert ALBAM["א"] == "ל"
    assert ALBAM["כ"] == "ת"


def test_sofit():
    assert apply_sofit("מלכ") == "מלך"
    assert apply_sofit("ךמ") == "כם"
    assert apply_sofit("רצ׳ל") == "רצ׳ל"
    text = "בְּרֵאשִׁ֖ית"
    assert clean_hebrew(text) == "בראשית"


def test_hebrew_names():
    cases = {
        "Joseph": "יוסף",
        "Rachel": "רחל",
        "Abraham": "אברהם",
        "Daniel": "דניאל",
        "Shalom": "שלום",
    }
    for en, he in cases.items():
        got, _ = prepare_hebrew(en)
        assert got == he, (en, got)


def test_greek():
    got, _ = prepare_greek("Ἰησοῦς")
    assert got == "ιησους"


def test_hippukh():
    rev = HP.reverse_hebrew("מלך שלום")
    assert rev == "מולש כלם", rev
    assert HP.is_palindrome("אבא")
    assert not HP.is_palindrome("אבג")
    heb, _ = prepare_hebrew("Hannah")
    assert heb == "הנה"
    assert HP.is_palindrome(heb)
    hits, axis = HP.mirror_positions("אבגבא")
    assert hits == {0, 1, 3, 4}
    assert axis == 2
    assert HP.reverse_greek("λογος") == "σογολ"
    found = HP.semordnilaps(
        "בר", lambda w: w == "רב"
    )
    assert found == [("בר", "רב")]


if __name__ == "__main__":
    test_tables()
    test_swaps()
    test_sofit()
    test_hebrew_names()
    test_greek()
    test_hippukh()
    print("All checks passed.")
