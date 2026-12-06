"""Core checks. Run from the repo root:

    python -m tests.test_core
"""

from ciphers.hebrew_letters import KATAN
from ciphers.hebrew_letters import ORDINAL
from ciphers.hebrew_letters import STANDARD
from api.interpret import _parse
from api.tanakh_index import book_url
from api.tanakh_index import clean_verse
from ciphers import hippukh as HP
from ciphers import methods as M
from ciphers.letter_lore import lore
from ciphers.roman import roman_total
from data.names import BIBLE
from api.prompt import VOICES
from api.signs import _collect
from search.news_terms import score_story
from search.name_index import build
from search.name_index import gloss
from search import lexicon as L
from search.remez import hints
from data.classical import CLASSICAL
from data.terms import GREEK_TERMS
from transliteration.variants import defective
from transliteration.variants import hebrew_spellings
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


def test_methods():
    t = M.all_totals("שלום")
    assert t["hechrachi"] == 376
    assert t["gadol"] == 936
    assert t["katan"] == 16
    assert t["siduri"] == 52
    # Atbash: ש->ב ל->כ ו->פ ם->י
    assert M.swapped_text("שלום", "atbash") == "בכפי"
    assert t["atbash"] == 2 + 20 + 80 + 10
    assert M.digital_root(376) == 7
    assert M.greek_total("ιησους") == 888


def test_index_helpers():
    v = "בְּרֵאשִׁ֖ית בָּרָ֣א {פ}<br>"
    assert clean_verse(v) == "בראשית ברא"
    url = book_url("Prophets", "I Samuel")
    assert url.endswith(
        "Prophets/I%20Samuel/Hebrew/"
        "Tanach%20with%20Text%20Only.json"
    )


def test_parse():
    d = _parse('x {"peshat": "a", "sod": "b"} y')
    assert d["peshat"] == "a"
    assert d["remez"] == ""


def test_lore_and_classics():
    L = lore("שלום")
    assert L[0]["sefer_yetzirah"].startswith("mother")
    assert L[3]["name"] == "Mem"
    assert L[2]["name_means"] == "hook, nail"
    pairs = [("יין", "סוד"), ("משיח", "נחש"),
             ("אחד", "אהבה"), ("אלהים", "הטבע")]
    for a, b in pairs:
        assert M.total(a, "hechrachi") == M.total(
            b, "hechrachi")
    assert M.total("אליעזר", "hechrachi") == 318
    assert M.total("השטן", "hechrachi") == 364
    assert M.swapped_text("בבל", "atbash") == "ששך"
    d = _parse('{"key_word": {"hebrew": "א",'
               ' "value": 1}}')
    assert d["key_word"]["value"] == "1"


def test_666():
    assert M.total("נרון קסר", "hechrachi") == 666
    assert M.total("נרו קסר", "hechrachi") == 616
    for w in ("λατεινος", "τειταν", "ευανθας"):
        assert M.greek_total(w) == 666
    assert roman_total("VICARIUS FILII DEI") == 666
    assert defective("דויד") == "דד"
    assert defective("שלום") == "שלם"
    dav = hebrew_spellings("David")
    assert dav[0] == ("דוד", "as written in the Bible")
    assert hebrew_spellings("Michael")[0][0] == "מיכאל"
    kev = [x[0] for x in hebrew_spellings("Kevin")]
    assert "קין" not in kev, kev
    assert "דוד" in [x[0] for x in hebrew_spellings("Dovid")]
    assert "דוד" in [x[0] for x in hebrew_spellings("דויד")]
    sp = hebrew_spellings("נרון קסר")
    assert sp[0][0] == "נרון קסר"


def test_bible_names():
    vals = {en: M.total(he, "hechrachi")
            for en, he in BIBLE}
    assert vals["Moses"] == 345
    assert vals["David"] == 14
    assert vals["Esau"] == 376
    assert set(VOICES) == {"clear", "talmud", "kabbalah"}
    idx = build("hechrachi")
    assert ("David", "דוד") in [
        (a, b) for a, b, c in idx[14]["bible"]
    ]
    assert ("Sethur", "סתור") in [
        (a, b) for a, b, c in idx[666]["bible"]
    ]
    assert len(idx) > 300


def test_codes():
    t = lambda w: M.total(w, "hechrachi")
    assert t("עגלים") == 153 and t("גדי") == 17
    assert sum(range(1, 18)) == 153
    assert t("דוד") == 14
    assert M.swapped_text("כשדים", "atbash") == "לבקמי"
    assert t("יבא שילה") == t("משיח") == 358


def test_new_ciphers():
    assert M.total("א", "milui") == 111
    assert M.total("ת", "milui") == 406
    assert M.total("א", "neelam") == 110
    assert M.total("ת", "hakadmi") == 1495
    assert M.total("ב", "hakadmi") == 3
    assert M.total("שלום", "kolel") == 377
    assert M.swapped_text("אבג", "avgad") == "בגד"
    assert M.swapped_text("ת", "avgad") == "א"
    assert len(M.all_totals("שלום")) == 11


def test_name_rules():
    """Modern spellings as Israelis write
    these names."""
    expect = {
        "Kevin": "קווין", "Taylor": "טיילור",
        "Steve": "סטיב", "Grace": "גרייס",
        "Kate": "קייט", "Kayla": "קיילה",
        "Wayne": "ויין", "Ray": "ריי",
        "Andrew": "אנדרו", "Lisa": "ליסה",
        "Jennifer": "ג׳ניפר", "Maya": "מיה",
        "Rebecca": "רבקה", "Pete": "פיט",
        "Victoria": "ויקטוריה",
    }
    for en, he in expect.items():
        got, _ = prepare_hebrew(en, "modern")
        assert got == he, (en, got, he)
    got, _ = prepare_hebrew("Rae", "modern")
    assert got == "ריי", got
    # Hebrew names keep Hebrew habits
    assert prepare_hebrew("Rivka")[0] == "ריבקה"


def test_lexicon_and_remez():
    assert len(L.words()) == 8674
    peace = L.find("שלום")[0]
    assert "well" in gloss(peace)
    fam = [w["he"] for w in L.root_family("אבד")]
    assert "אבדון" in fam          # Abaddon
    assert "נשא" not in fam
    moses = [w["meaning"] for w in L.root_family("משה")]
    assert any("pull out" in m for m in moses)
    for a, b, v, _ in CLASSICAL:
        assert M.total(a, "hechrachi") == v
        if not b.isdigit():
            assert M.total(b, "hechrachi") == v
    h = hints("יין")
    assert h[0]["kind"] == "classical"
    kinds = [x["kind"] for x in hints("משה")]
    assert "mirror" in kinds and "temurah" in kinds
    g = {gr: M.greek_total(gr) for gr, *_ in GREEK_TERMS}
    assert g["θεος"] == g["αγιος"] == g["αγαθος"] == 284
    assert g["κυριος"] == g["πιστις"] == 800
    assert g["περιστερα"] == g["αω"] == 801


def test_signs_collect():
    blocks = [
        {"type": "text", "text": "searching"},
        {"type": "web_search_tool_result", "content": [
            {"type": "web_search_result",
             "url": "https://a.org/x", "title": "A"}]},
        {"type": "text", "text": '{"stories": '},
        {"type": "text", "text": "[]}"},
    ]
    results, text = _collect(blocks)
    assert results[0]["url"] == "https://a.org/x"
    assert text == '{"stories": []}'
    story = {"key_words": [{"word": "Israel"},
                           {"word": "summit"}],
             "numbers": [541]}
    sc = score_story(story, 541)
    assert sc["number_hit"]
    hit = sc["word_hits"][0]["hit"]
    assert hit["spelling"] == "ישראל"
    assert hit["strength"] == 3
    from search.news_terms import count_word
    rows, best = count_word("Jerusalem", 586)
    assert rows[0]["spelling"] == "ירושלים"
    rows, best = count_word("storm", 0, "סְעָרָה")
    assert rows[0]["spelling"] == "סערה"
    assert rows[0]["how"] == "the Hebrew word"


def test_compare():
    from search.compare import compare, spell
    assert spell("David") == ("דוד", "as written in the Bible")
    c = compare("Wine", "יין", "Secret", "סוד")
    assert c["together"] == 140
    assert any(v == 70 for v, *_ in c["same_way"])
    assert c["a"]["totals"]["hechrachi"] == 70


def test_patterns():
    from search.patterns import find_patterns, by_chance
    stories = [
        {"headline": "A", "key_words": [
            {"word": "peace", "hebrew": "שלום"}]},
        {"headline": "B", "key_words": [
            {"word": "peace", "hebrew": "שלום"}]},
    ]
    # the same word twice is not a pattern
    assert find_patterns(stories) == []
    stories[1]["key_words"].append(
        {"word": "bird", "hebrew": "צפור"})
    p = find_patterns(stories)
    assert p[0]["value"] == 376 and p[0]["stories"] == 2
    assert by_chance(1) == 0
    assert 0 <= p[0]["beats_chance"] <= 100
    # rearranged letters are one witness, not many
    from search.patterns import _ways
    assert _ways(["קרב", "בקר"], "hechrachi") == [
        "Mispar Hechrachi"]
    # every Bible word knows its first verse
    light = L.find("אור")
    assert any(w["ref"] == "Genesis 1:3" for w in light)


def test_reading_reply():
    """The form reply, and a freehand reply
    with a line break inside a paragraph (the
    'Bad JSON' error), both work."""
    import api.interpret as I

    class Fake:
        status_code = 200
        text = ""

        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    form = {"stop_reason": "tool_use", "content": [
        {"type": "tool_use", "name": "write_reading",
         "input": {"title": "T", "peshat": "a\nb",
                   "remez": "r", "derash": "d",
                   "sod": "s", "opening": "o",
                   "counsel": "c"}}]}
    broken = {"stop_reason": "end_turn", "content": [
        {"type": "text",
         "text": '{"title": "T", "peshat": "line one\nline two"}'}]}
    real = I.requests.post
    try:
        I.requests.post = lambda *a, **k: Fake(form)
        out = I.pardes_reading({}, "key")
        assert out["title"] == "T" and out["key_word"]["hebrew"] == ""
        I.requests.post = lambda *a, **k: Fake(broken)
        out = I.pardes_reading({}, "key")
        assert out["peshat"] == "line one\nline two"
        sent = {}

        def spy(url, json=None, **k):
            sent.update(json)
            return Fake(form)
        I.requests.post = spy
        I.pardes_reading({}, "key")
        assert sent["tool_choice"] == {"type": "auto"}

        # a 400 about tools retries without them
        calls = []

        class Refused(Fake):
            status_code = 400
            text = "tool_choice not supported"

        def picky(url, json=None, **k):
            calls.append(dict(json))
            if "tools" in json:
                return Refused({})
            return Fake(broken)
        I.requests.post = picky
        out = I.pardes_reading({}, "key")
        assert len(calls) == 2 and "tools" not in calls[1]
        assert out["title"] == "T"
    finally:
        I.requests.post = real


def test_no_letters():
    """Emoji, digits or ß give no spellings,
    and the pages say so instead of crashing."""
    from views.search_page import hebrew_spellings
    from views.number_page import _rows
    for t in ["😀🔥", "12345", "ß"]:
        assert hebrew_spellings(t) == []
        assert _rows(t, 666) == []


if __name__ == "__main__":
    test_tables()
    test_swaps()
    test_sofit()
    test_hebrew_names()
    test_greek()
    test_hippukh()
    test_methods()
    test_index_helpers()
    test_parse()
    test_lore_and_classics()
    test_666()
    test_bible_names()
    test_codes()
    test_new_ciphers()
    test_name_rules()
    test_lexicon_and_remez()
    test_signs_collect()
    test_compare()
    test_patterns()
    test_reading_reply()
    test_no_letters()
    print("All checks passed.")
