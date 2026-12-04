"""Build data/lexicon.json, the app's Hebrew word list.

Run once, offline:
    python tools/build_lexicon.py STRONGS_JS WLC_DIR

Sources:
- Strong's Hebrew dictionary (public domain),
  via github.com/openscriptures/strongs
- Word counts from the Open Scriptures Hebrew
  Bible (CC BY 4.0), github.com/openscriptures/morphhb

Each row: [id, hebrew, translit, meaning,
           renderings, root_ids, count, is_name]
"""

import collections
import glob
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from ciphers.sofit import apply_sofit  # noqa: E402
from ciphers.sofit import strip_niqqud  # noqa: E402

NOT_HEBREW = re.compile("[^א-ת ]")


def short(text, limit):
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "…"


def main(strongs_js, wlc_dir, out):
    js = Path(strongs_js).read_text(encoding="utf-8")
    dic = json.loads(js[js.index("{"): js.rindex("}") + 1])

    freq = collections.Counter()
    for f in glob.glob(f"{wlc_dir}/*.xml"):
        text = Path(f).read_text(encoding="utf-8")
        for lem in re.findall(r'<w [^>]*lemma="([^"]+)"', text):
            for part in lem.split("/"):
                m = re.match(r"\s*(\d+)", part)
                if m:
                    freq["H" + m.group(1)] += 1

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
        ])
    rows.sort(key=lambda r: int(r[0][1:]))
    Path(out).write_text(
        json.dumps(rows, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(len(rows), "words written to", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "data/lexicon.json")
