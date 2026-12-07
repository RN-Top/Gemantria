# Gematria Oracle

**Live app: [gemantria.streamlit.app](https://gemantria.streamlit.app)**

Type a name or a word. The app writes it in
Hebrew letters, counts it the way Jewish
scholars have counted words for two thousand
years, and shows you which words and verses of
the Hebrew Bible share its number. Then it
writes a reading on four levels, the way the
old interpreters read scripture.

It is a tool for study and reflection, not
fortune-telling. The app does all the math
itself, every Bible word comes from real
sources, and it tells you honestly when a
match is the kind chance makes.

## What is gematria?

Hebrew has no separate digits. Its 22 letters
double as numbers: א (alef) is 1, ב (bet) is
2, up to י (yod) 10, then tens to ק (qof) 100
and hundreds to ת (tav) 400. So every Hebrew
word is also a number, and two words with the
same number were thought to share something.

A classic example: the Talmud (Nedarim 32a)
notes that Abraham took 318 men to rescue Lot
(Genesis 14:14), and that his servant's name,
Eliezer (אליעזר), also adds up to 318. Another
(Yoma 20a): השטן, "the Accuser", is 364, one
short of the days in a year, so on one day,
Yom Kippur, he has no power to accuse.

## Where it comes from

- **Letters as numbers.** Greeks used their
  alphabet as numbers, and Jews did the same
  with Hebrew by the time of the Second Temple,
  as coins of the period show. Counting a
  word's letters was common in that world: a
  wall in Pompeii reads "I love her whose
  number is 545."
- **The name.** "Gematria" most likely comes
  from the Greek *geometria* (measuring).
- **The rabbis.** The Mishnah (Pirkei Avot
  3:18) calls gematria a "dessert of wisdom":
  sweet, but not the main meal. Gematria is
  one of the 32 rules for reading the Torah
  taught by Rabbi Eliezer ben Yose HaGalili.
- **The New Testament.** Revelation 13:18 asks
  the reader to "count the number of the
  beast," 666: the same practice, in Greek.
- **The Middle Ages.** The German Pietists
  (Rabbi Eleazar of Worms) and the commentator
  Baal HaTurim (Jacob ben Asher, 1300s) made
  number links a standard part of Torah
  commentary, and the Kabbalists built new
  ways of counting.
- **Pardes.** Medieval Jewish teachers said
  scripture is read on four levels: Peshat
  (plain), Remez (hint), Drash (teaching) and
  Sod (secret). The first letters spell
  PaRDeS, "orchard," the root of the word
  "paradise." Gematria belongs to Remez, the
  level of hints, and the app's readings walk
  through all four.

## Using the app

1. Open **Your Reading** and type a name or
   word in English, Hebrew or Greek.
2. Check the Hebrew spelling (English names
   can be spelled more than one way) and fix
   it if you like.
3. See its numbers, the Bible words that
   share them, and the strongest word.
4. Tap the seal for the full reading. Save it
   as a page, text or picture card, or share
   a link.

The other tabs are listed below.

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
