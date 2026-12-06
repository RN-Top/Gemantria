"""Signs: the numbers that repeat in
today's news.

Every key word of every story is counted
(standard count, the word's real Hebrew
first). A number is a pattern when
different words, from different stories,
land on it. The same word twice is not a
pattern; it is the same news told twice.

A chance check says how many numbers would
repeat anyway in a random set of Hebrew
words of the same size.
"""

from functools import lru_cache

from ciphers.methods import total
from search import lexicon as L
from search.news_terms import _spellings


def word_entry(kw):
    """(word, Hebrew, how spelled, value)."""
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
    spelling, how = sp[0]
    return word, spelling, how, total(spelling, "hechrachi")


def find_patterns(stories, limit=8):
    """[{value, words: [(word, Hebrew, story)],
    stories: n}] strongest first."""
    groups = {}
    for i, s in enumerate(stories):
        for kw in s.get("key_words", [])[:10]:
            e = word_entry(kw)
            if not e or e[3] < 2:
                continue
            word, spelling, how, value = e
            groups.setdefault(value, []).append(
                (word, spelling, how, i)
            )
    out = []
    for value, items in groups.items():
        spellings = {sp for _, sp, _, _ in items}
        story_ids = {i for *_, i in items}
        if len(spellings) < 2 or len(story_ids) < 2:
            continue
        # one row per different Hebrew word
        seen = set()
        rows = []
        for word, sp, how, i in items:
            if sp in seen:
                continue
            seen.add(sp)
            rows.append({
                "word": word, "hebrew": sp, "how": how,
                "headline": stories[i].get("headline", ""),
                "url": stories[i].get("url", ""),
            })
        out.append({
            "value": value,
            "words": rows,
            "stories": len(story_ids),
            "score": len(spellings) + len(story_ids),
        })
    out.sort(key=lambda p: (-p["score"], p["value"]))
    return out[:limit]


def count_words(stories):
    """How many different Hebrew words were
    counted."""
    spellings = set()
    for s in stories:
        for kw in s.get("key_words", [])[:10]:
            e = word_entry(kw)
            if e:
                spellings.add(e[1])
    return len(spellings)


@lru_cache(maxsize=1)
def _collision_rate():
    """Chance that two common Hebrew words
    share a standard number."""
    common = sorted(
        L.meaningful(L.words()), key=lambda w: -w["count"]
    )[:3000]
    counts = {}
    for w in common:
        v = total(w["he"], "hechrachi")
        counts[v] = counts.get(v, 0) + 1
    n = sum(counts.values())
    return sum((c / n) ** 2 for c in counts.values())


def by_chance(n_words):
    """About how many numbers would repeat
    by pure chance among n_words words."""
    pairs = n_words * (n_words - 1) / 2
    return round(pairs * _collision_rate(), 1)
