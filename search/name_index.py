"""Number -> names and words lookup.

Groups for each value:
- bible: Bible names (Strong's, real
  spellings), most used first
- words: Bible words with meanings
- terms: Kabbalah, holy days, months,
  soul levels (or Greek terms)
- first, last: common American names,
  every usual spelling tried
"""

from ciphers.methods import greek_total
from ciphers.methods import total
from data.common_names import FIRST
from data.common_names import LAST
from search import lexicon as L
from transliteration.en_to_gr import prepare_greek
from transliteration.variants import hebrew_spellings

# label shown -> method key
METHODS = {
    "Standard count": "hechrachi",
    "End letters count high": "gadol",
    "Spelled-out letters (Milui)": "milui",
    "Greek count": "greek",
}

PER_GROUP = 60


import re

# Dictionary shorthand that means nothing
# to a general reader
NOISE = re.compile(
    r"(\bi\.e\.|\be\.g\.|\bproperly\b|\bby implication\b|"
    r"\bfiguratively\b|\bliterally\b|\babstractly\b|"
    r"\bconcretely\b|\babstract\b|\bconcrete\b|"
    r"\bspecifically\b|\bcausatively\b|"
    r"\bcausative\b|\bespecially\b),?",
    re.I,
)


def gloss(w, limit=45):
    """Short, plain meaning from Strong's:
    "safe, well, happy, friendly"."""
    text = w["meaning"]
    while re.search(r"\([^()]*\)", text):
        text = re.sub(r"\([^()]*\)", "", text)
    text = text.replace("{", "").replace("}", "")
    text = NOISE.sub("", text.split(";")[0])
    text = re.sub(r"\s*,\s*(,\s*)+", ", ", text)
    text = " ".join(text.split()).strip(" ,.")
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0].strip(" ,") + "…"
    return text or w["say"]


def english_name(w):
    """Plain English form of a Bible name,
    from the King James rendering: "Sethur"."""
    first = w["kjv"].split(",")[0].split("(")[0]
    first = first.strip(" .{}")
    return first or w["say"]


def _add(index, value, group, name, spelling, how):
    index.setdefault(value, {}).setdefault(
        group, []
    ).append((name, spelling, how))


def _lexicon(index, method):
    for v, ws in L.by_value(method).items():
        seen = set()
        for w in ws:
            if w["particle"] or w["he"] in seen:
                continue
            seen.add(w["he"])
            group = "bible" if w["name"] else "words"
            rows = index.get(v, {}).get(group, [])
            if len(rows) >= PER_GROUP:
                continue
            label = english_name(w) if w["name"] else gloss(w)
            _add(index, v, group, label, w["he"],
                 f"×{w['count']} in the Bible")
    for v, ts in L.hebrew_terms_by_value(method).items():
        for t in ts:
            _add(index, v, "terms", t["meaning"],
                 t["he"], t["group"])


def build(method):
    """{value: {group: [(name, spelling,
    how)]}} for one way of counting.
    """
    index = {}
    if method == "greek":
        for v, ts in L.greek_terms_by_value().items():
            for t in ts:
                _add(index, v, "terms", t["meaning"],
                     t["gr"], t["note"])
    else:
        _lexicon(index, method)
    for group, names in (("first", FIRST),
                         ("last", LAST)):
        for name in names:
            if method == "greek":
                gr, _ = prepare_greek(name)
                _add(index, greek_total(gr), group,
                     name, gr, "Greek")
                continue
            seen = set()
            for sp, how in hebrew_spellings(name):
                v = total(sp, method)
                if v in seen:
                    continue
                seen.add(v)
                _add(index, v, group, name, sp, how)
    return index
