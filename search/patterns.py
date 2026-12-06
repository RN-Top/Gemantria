"""Signs: the numbers that repeat in
today's news, found and weighed with care.

Every key word of every story is spelled
in Hebrew (its real Hebrew word first) and
counted three traditional ways. A number is
a pattern when DIFFERENT words from
DIFFERENT stories land on it.

Each pattern is weighed:
- odds: how unlikely so many different
  words are to meet on this number, from
  how often Hebrew words land on it;
- ways: in how many ways of counting the
  same words meet;
- Bible words: whether the news words are
  real words of the Hebrew Bible;
- tradition: whether the number carries a
  traditional meaning or a classical link.
"""

import math
import random
from functools import lru_cache

from ciphers.methods import METHOD_NAMES
from ciphers.methods import total
from ciphers.sofit import letters_only
from ciphers.sofit import to_base
from data.classical import CLASSICAL
from data.number_meanings import MEANINGS
from search import lexicon as L
from search.news_terms import _spellings

# Ways of counting used for news patterns
METHODS = ["hechrachi", "gadol", "milui"]

CLASSICAL_VALUES = {v for _, _, v, _ in CLASSICAL}


@lru_cache(maxsize=1)
def _bible_spellings():
    return {w["he"] for w in L.words()}


def word_entry(kw):
    """(word, Hebrew, how spelled) or None."""
    if isinstance(kw, dict):
        word = str(kw.get("word", "")).strip()
        he = str(kw.get("hebrew", "")).strip()
    else:
        word, he = str(kw).strip(), ""
    if not word:
        return None
    sp = _spellings(word, he)
    if not sp:
        return None
    return word, sp[0][0], sp[0][1]


def _entries(stories):
    """Every counted word: (word, Hebrew, how,
    story index), one per word per story."""
    out = []
    for i, s in enumerate(stories):
        seen = set()
        for kw in s.get("key_words", [])[:10]:
            e = word_entry(kw)
            if e and e[1] not in seen:
                seen.add(e[1])
                out.append((*e, i))
    return out


@lru_cache(maxsize=8)
def _rates(method):
    """Share of common Hebrew words on each
    number, for one way of counting."""
    common = sorted(
        L.meaningful(L.words()), key=lambda w: -w["count"]
    )[:3000]
    counts = {}
    for w in common:
        v = total(w["he"], method)
        counts[v] = counts.get(v, 0) + 1
    n = sum(counts.values())
    return {v: c / n for v, c in counts.items()}, 1 / n


def _poisson_tail(k, lam):
    """Chance of k or more when lam expected."""
    if lam <= 0:
        return 1.0
    term = math.exp(-lam)
    below = 0.0
    for i in range(k):
        below += term
        term *= lam / (i + 1)
    return max(1e-12, 1.0 - below)


def _odds(k, n_words, value, method):
    rates, floor = _rates(method)
    p = rates.get(value, floor)
    return _poisson_tail(k, n_words * p)


FINALS = set("ךםןףץ")


def _meets_in(spellings, method):
    vals = {total(sp, method) for sp in spellings}
    return len(vals) == 1


def _same_letters(spellings):
    """True if the words are the same letters
    rearranged (temurah): they then match in
    most ways of counting automatically."""
    sets = {
        "".join(sorted(to_base(c) for c in letters_only(sp)))
        for sp in spellings
    }
    return len(sets) == 1


def _ways(spellings, method):
    """Ways of counting in which the words
    truly meet. Only the spelled-out count
    (Milui) is independent of the standard
    one: end-letters-high and rearranged
    letters follow from it automatically."""
    ways = [METHOD_NAMES[method]]
    if _same_letters(spellings):
        return ways
    if method != "milui" and _meets_in(spellings, "milui"):
        ways.append(METHOD_NAMES["milui"])
    if method == "milui" and _meets_in(spellings, "hechrachi"):
        ways.append(METHOD_NAMES["hechrachi"])
    return ways


def find_patterns(stories, limit=8, calibrate=True):
    """Patterns, strongest first. Each:
    value, method, words, stories, odds (as
    '1 in N'), ways, bible_words, tradition."""
    entries = _entries(stories)
    n_words = len({e[1] for e in entries})
    bible = _bible_spellings()
    found = {}
    for m in METHODS:
        groups = {}
        for word, sp, how, i in entries:
            v = total(sp, m)
            if v >= 2:
                groups.setdefault(v, []).append((word, sp, how, i))
        for v, items in groups.items():
            spellings = sorted({sp for _, sp, _, _ in items})
            story_ids = {i for *_, i in items}
            if len(spellings) < 2 or len(story_ids) < 2:
                continue
            key = tuple(spellings)
            if key in found:
                continue
            ways = _ways(list(spellings), m)
            p = _odds(len(spellings), n_words, v, m)
            rows, seen = [], set()
            for word, sp, how, i in items:
                if sp in seen:
                    continue
                seen.add(sp)
                rows.append({
                    "word": word, "hebrew": sp, "how": how,
                    "bible_word": sp in bible,
                    "headline": stories[i].get("headline", ""),
                    "url": stories[i].get("url", ""),
                    "region": stories[i].get("region", ""),
                })
            tradition = ""
            if m == "hechrachi":
                tradition = MEANINGS.get(v, "")
            attested = sum(r["bible_word"] for r in rows)
            score = (-math.log10(p) + (len(ways) - 1)
                     + 0.5 * attested / len(rows)
                     + (0.5 if tradition else 0)
                     + (0.5 if v in CLASSICAL_VALUES else 0))
            found[key] = {
                "value": v,
                "method": METHOD_NAMES[m],
                "method_key": m,
                "words": rows,
                "stories": len(story_ids),
                "odds": max(1, round(1 / p)),
                "ways": ways,
                "bible_words": attested,
                "tradition": tradition,
                "classical": v in CLASSICAL_VALUES,
                "temurah": _same_letters(list(spellings)),
                "p": p,
                "score": score,
            }
    out = list(found.values())
    if calibrate and out:
        n_stories = len(stories)
        for pat in out:
            pat["beats_chance"] = beats_chance(
                pat["p"], n_words, n_stories
            )
            # an independent second way is a
            # real second witness
            if len(pat["ways"]) > 1:
                pat["beats_chance"] = min(
                    100, pat["beats_chance"] + 25)
        out.sort(key=lambda p: (-p["beats_chance"], -p["score"]))
    else:
        out.sort(key=lambda p: -p["score"])
    return out[:limit]


def count_words(stories):
    """How many different Hebrew words were
    counted."""
    return len({e[1] for e in _entries(stories)})


def by_chance(n_words):
    """About how many standard-count numbers
    would repeat by chance among n_words."""
    rates, _ = _rates("hechrachi")
    q = sum(r * r for r in rates.values())
    pairs = n_words * (n_words - 1) / 2
    return round(pairs * q, 1)


@lru_cache(maxsize=1)
def _common_spellings():
    return [
        w["he"] for w in sorted(
            L.meaningful(L.words()), key=lambda w: -w["count"]
        )[:3000]
    ]


@lru_cache(maxsize=32)
def _chance_best(n_words, n_stories, sims=200):
    """The best (smallest) pattern odds found
    on random news days of the same size, made
    of real Hebrew words. Sorted."""
    rnd = random.Random(n_words * 1000 + n_stories)
    pool = _common_spellings()
    n_stories = max(2, n_stories)
    best = []
    for _ in range(sims):
        words = rnd.sample(pool, min(n_words, len(pool)))
        stories = [{"key_words": []} for _ in range(n_stories)]
        for k, he in enumerate(words):
            stories[k % n_stories]["key_words"].append(
                {"word": he, "hebrew": he}
            )
        found = find_patterns(stories, limit=1, calibrate=False)
        best.append(found[0]["p"] if found else 1.0)
    return sorted(best)


def beats_chance(p, n_words, n_stories):
    """Share of random news days whose best
    pattern is weaker than this one (0-100)."""
    best = _chance_best(n_words, n_stories)
    weaker = sum(1 for b in best if b > p)
    return round(100 * weaker / len(best))
