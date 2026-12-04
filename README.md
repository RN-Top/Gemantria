# Gematria Oracle

A scholarly gematria tool built on traditional
Jewish methods, not modern numerology.
Built with Python and Streamlit.

## Layout

```
gematria-oracle/
├── app.py                 Streamlit page
├── requirements.txt
├── README.md
├── ciphers/
│   ├── __init__.py
│   ├── hebrew_letters.py   letter values
│   ├── sofit.py            finals, niqqud
│   ├── substitution_maps.py  Atbash, Albam
│   ├── greek_letters.py    isopsephy
│   ├── hippukh.py          reversal, mirrors
│   └── methods.py          the six ciphers
├── transliteration/
│   ├── __init__.py
│   ├── en_to_he_rules.py   spelling rules
│   ├── en_to_he.py         Hebrew engine
│   └── en_to_gr.py         Greek engine
├── api/
│   ├── __init__.py
│   ├── sefaria.py          lexicon, verses
│   ├── tanakh_books.py     the 39 books
│   ├── tanakh_index.py     word-value index
│   ├── prompt.py           Pardes instructions
│   └── interpret.py        Claude API call
├── views/
│   ├── __init__.py
│   ├── index_cache.py      caching
│   ├── readings.py         letters, ciphers
│   ├── scripture.py        witnesses
│   └── pardes.py           four sections
├── styles/
│   ├── __init__.py
│   ├── scroll.css          parchment theme
│   ├── loader.py           injects the CSS
│   ├── render.py           HTML pieces
│   └── tables.py           tables, Pardes
└── tests/
    ├── __init__.py
    └── test_core.py
```

## Methods

- Mispar Hechrachi: standard 1–400
- Mispar Gadol: finals 500–900
- Mispar Katan: reduced 1–9
- Mispar Siduri: ordinal 1–22
- Atbash and Albam: letter swaps
- Greek isopsephy: Milesian values

## Hippukh (reversal)

Every phrase is also read backward,
letter by letter, with final forms re-set
at the new word ends. Palindromes are
flagged, and letters that match their
mirror partner are shaded in gold.

## About the spelling step

English sounds do not map one-to-one onto
Hebrew letters. The same name can be spelled
several valid ways, and each gives a different
number. The engine gives a first draft. Check
it and fix it before trusting any total.

Two styles are offered:

- **hebraic**: for names that come from
  Hebrew (ch → ח, j → י, t → ת)
- **modern**: Israeli spelling of foreign
  names (ch → צ׳, j → ג׳, t → ט)

Geresh (׳) marks a sound change only.
It has no number value.

## Scripture search

Sefaria's API cannot search by number, so
the app downloads the plain Hebrew Tanakh
from Sefaria's public export the first time
a scope is chosen (Torah, Torah + Prophets,
or the whole Tanakh), values every word,
and caches it. Lexicon entries and English
verses come from the Sefaria API (free,
no key).

## Pardes interpretation

The four sections are written by Claude
from the evidence on the scroll. Add your
key in Streamlit Cloud under
App settings → Secrets:

```
ANTHROPIC_API_KEY = "sk-ant-..."
```

Optional: `ANTHROPIC_MODEL` to pick a
different model. Never put the key in
GitHub.

## Run

```
pip install -r requirements.txt
streamlit run app.py
```

## Test

```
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
