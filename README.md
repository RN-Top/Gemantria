# Gematria Oracle

A scholarly gematria app in the style of an
old scroll. Every Hebrew letter is also a
number; the app counts names and words the
traditional Jewish ways, finds what in the
Hebrew Bible shares their numbers, and writes
a four-level (Pardes) reading.

Built with Python and Streamlit.

## The tabs

| Tab | What it does | Main file |
|---|---|---|
| Your Reading | Name or word → Hebrew spelling → eleven counts → ranked hints → a Pardes reading you can save as a page, text or picture card, and share by link | `views/reading_page.py` |
| Any Name | Name → its number, number → every Bible word, term and name that reaches it, or two names compared | `views/search_page.py`, `views/compare_page.py` |
| 666 | All the 666s (or any number), a reading of the number, a name tester, the history | `views/number_page.py` |
| Signs | The whole world's news counted in Hebrew three ways: the numbers where different stories meet, each with its odds, a check against 200 random news days, its Bible words and their first verses; or one number searched in the news | `views/signs_patterns_page.py`, `views/signs_page.py` |
| Scripture Codes | The real codes of the Bible (Revelation 13, Matthew 1, Jeremiah's Atbash, ...) with why they were written | `views/codes_page.py` |
| How It Works | The method, the spelling rules, the history and the sources | `views/about_page.py` |

## Folders

```
app.py              the page: title and tabs
ciphers/            letter values and the eleven ways of counting
transliteration/    English → Hebrew and Greek spelling rules
search/             the Bible word list, number lookups, Remez hints
api/                Sefaria, the Claude API (readings, news search)
data/               word lists, names, places, terms, meanings
views/              one file per tab, plus shared page pieces
styles/             the parchment look (CSS), HTML pieces, picture cards
assets/fonts/       fonts for the picture cards (SIL Open Font License)
tests/              checks for every number and rule
tools/              rebuilds data/lexicon.json from the sources
.streamlit/         theme (always light parchment)
```

## Ways of counting

Mispar Hechrachi (standard), Gadol (end letters
500-900), Katan (zeros dropped), Siduri (place
in the alphabet), Atbash, Albam, Avgad (letter
codes), Milui (letters spelled out), Ne'elam
(the hidden part of the spelled-out letter),
Hakadmi (running count), Kolel (+1 for the
word). Greek: Milesian isopsephy.

## Spelling

Bible names keep their Bible spelling and places
their Hebrew names. Other English names follow
the Academy of the Hebrew Language's practice for
foreign names (see `transliteration/standard_rules.py`).
The user can always see and change the spelling.

## Settings (Streamlit secrets)

```
ANTHROPIC_API_KEY = "sk-ant-..."
```

Needed for readings and the Signs news search
(Signs searches every region of the world with Claude's
web search: up to 12 searches, well under a dollar a run).
Optional: `ANTHROPIC_MODEL`. Never put the key in
GitHub.

## Run and test

```
pip install -r requirements.txt
streamlit run app.py
python -m tests.test_core
```

## Data sources

- `data/lexicon.json`: built by `tools/build_lexicon.py`
  from Strong's Hebrew Dictionary (public domain,
  via github.com/openscriptures/strongs) and word
  counts from the Open Scriptures Hebrew Bible.
- Original work of the Open Scriptures Hebrew Bible
  available at https://github.com/openscriptures/morphhb
  (CC BY 4.0), based on the Westminster Leningrad
  Codex (public domain).
- Verses and dictionary lookups: Sefaria.
- English verses on the cards: King James Version.
