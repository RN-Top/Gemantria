"""Number -> names lookup.

Every name is spelled every usual way
and counted. A name is found for a
number if any of its spellings reach it.
"""

from ciphers.methods import greek_total
from ciphers.methods import total
from data.common_names import FIRST
from data.common_names import LAST
from data.names import BIBLE
from transliteration.en_to_gr import prepare_greek
from transliteration.variants import hebrew_spellings

# label shown -> method key
METHODS = {
    "Standard count": "hechrachi",
    "End letters count high": "gadol",
    "Greek count": "greek",
}


def _add(index, value, group, name, spelling, how):
    index.setdefault(value, {}).setdefault(
        group, []
    ).append((name, spelling, how))


def build(method):
    """{value: {group: [(name, spelling,
    how)]}} for one way of counting.
    """
    index = {}
    if method != "greek":
        for en, he in BIBLE:
            _add(index, total(he, method), "bible",
                 en, he, "as written in the Bible")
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
