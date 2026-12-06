"""Build data/lexicon.json, the app's Hebrew word list.

Run once, offline:
    python tools/build_lexicon.py STRONGS_JS WLC_DIR

Sources:
- Strong's Hebrew dictionary (public domain),
  via github.com/openscriptures/strongs
- Word counts from the Open Scriptures Hebrew
  Bible (CC BY 4.0), github.com/openscriptures/morphhb

Each row: [id, hebrew, translit, meaning,
           renderings, root_ids, count, is_name,
           first_ref, first_verse]
first_ref is the word's first appearance in
Tanakh order ("Genesis 1:1"); first_verse is
that verse in plain Hebrew letters.
"""

import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from ciphers.sofit import apply_sofit  # noqa: E402
from ciphers.sofit import strip_niqqud  # noqa: E402

NOT_HEBREW = re.compile("[^א-ת ]")

# OSIS book code -> Sefaria name, Tanakh order
BOOKS = [
    ("Gen", "Genesis"), ("Exod", "Exodus"),
    ("Lev", "Leviticus"), ("Num", "Numbers"),
    ("Deut", "Deuteronomy"), ("Josh", "Joshua"),
    ("Judg", "Judges"), ("1Sam", "I Samuel"),
    ("2Sam", "II Samuel"), ("1Kgs", "I Kings"),
    ("2Kgs", "II Kings"), ("Isa", "Isaiah"),
    ("Jer", "Jeremiah"), ("Ezek", "Ezekiel"),
    ("Hos", "Hosea"), ("Joel", "Joel"),
    ("Amos", "Amos"), ("Obad", "Obadiah"),
    ("Jonah", "Jonah"), ("Mic", "Micah"),
    ("Nah", "Nahum"), ("Hab", "Habakkuk"),
    ("Zeph", "Zephaniah"), ("Hag", "Haggai"),
    ("Zech", "Zechariah"), ("Mal", "Malachi"),
    ("Ps", "Psalms"), ("Prov", "Proverbs"),
    ("Job", "Job"), ("Song", "Song of Songs"),
    ("Ruth", "Ruth"), ("Lam", "Lamentations"),
    ("Eccl", "Ecclesiastes"), ("Esth", "Esther"),
    ("Dan", "Daniel"), ("Ezra", "Ezra"),
    ("Neh", "Nehemiah"), ("1Chr", "I Chronicles"),
    ("2Chr", "II Chronicles"),
]

VERSE = re.compile(r'<verse osisID="([^"]+)">(.*?)</verse>', re.S)
WORD = re.compile(r'<w ([^>]*)>([^<]*)</w>')
LEMMA = re.compile(r'lemma="([^"]+)"')


def _plain(word):
    """Surface word to plain letters."""
    word = word.replace("/", "")
    return NOT_HEBREW.sub("", strip_niqqud(word))


def scan_bible(wlc_dir):
    """Counts and first appearance of every
    lemma, reading the books in Tanakh order."""
    freq = collections.Counter()
    first = {}
    for code, name in BOOKS:
        text = Path(f"{wlc_dir}/{code}.xml").read_text(
            encoding="utf-8")
        for osis, body in VERSE.findall(text):
            _, ch, vs = osis.split(".")
            ref = f"{name} {ch}:{vs}"
            words = WORD.findall(body)
            plain = " ".join(
                p for p in (_plain(w) for _, w in words) if p
            )
            for attrs, _ in words:
                m = LEMMA.search(attrs)
                if not m:
                    continue
                for part in m.group(1).split("/"):
                    n = re.match(r"\s*(\d+)", part)
                    if not n:
                        continue
                    key = "H" + n.group(1)
                    freq[key] += 1
                    if key not in first:
                        first[key] = (ref, plain)
    return freq, first


def short(text, limit):
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "…"


def main(strongs_js, wlc_dir, out):
    js = Path(strongs_js).read_text(encoding="utf-8")
    dic = json.loads(js[js.index("{"): js.rindex("}") + 1])

    freq, seen = scan_bible(wlc_dir)

    rows = []
    for key, e in dic.items():
        he = NOT_HEBREW.sub("", strip_niqqud(e.get("lemma", "")))
        he = apply_sofit(" ".join(he.split()))
        if not he:
            continue
        xlit = e.get("xlit", "")
        first = xlit.lstrip("ʼʻ'`")[:1]
        is_name = first.isupper()
        # Only the real root: the first word
        # named, never "compare H..." notes
        deriv = e.get("derivation", "")
        # Drop bracketed notes (verse refs),
        # innermost first
        while re.search(r"\([^()]*\)", deriv):
            deriv = re.sub(r"\([^()]*\)", "", deriv)
        deriv = deriv.split("compare")[0]
        deriv = deriv.split("Compare")[0]
        roots = re.findall(r"H\d+", deriv)[:1]
        rows.append([
            key, he, xlit,
            short(e.get("strongs_def", ""), 110),
            short(e.get("kjv_def", ""), 70),
            roots, freq[key], is_name,
            seen.get(key, ("", ""))[0],
            seen.get(key, ("", ""))[1],
        ])
    rows.sort(key=lambda r: int(r[0][1:]))
    Path(out).write_text(
        json.dumps(rows, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(len(rows), "words written to", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "data/lexicon.json")
