"""Signs: a reading of the day's repeating
numbers. No searching, so only the usual
reading cost. The app found and counted
the patterns; the AI only interprets.
"""

import json

from api.interpret import DEFAULT_MODEL
from api.signs import parse_json
from api.signs import post

SYSTEM = """You read the day's news the way \
the old Jewish interpreters read \
scripture: through the numbers of words \
(gematria). The app has counted every key \
word of the world's headlines in Hebrew, \
in three traditional ways, and found the \
numbers where DIFFERENT words from \
DIFFERENT stories meet. It has weighed \
each pattern honestly: its odds, and how \
often random news days of the same size \
produce something as strong \
("beats_chance", 0 to 100). Trust its \
math; never redo it.

THE FIRST PATTERN is the day's strongest. \
Give it a full reading of 250 to 350 \
words, in the manner of a classical \
commentary in clear English:
- name the words that meet and the \
stories and regions they come from;
- open the Bible words that carry the \
number: their meaning and root, and the \
verse where each first appears (given), \
as a commentator would ("as it is \
written...");
- ask whether the meanings truly speak \
to each other. A theme match is the real \
find; say plainly when the link is only \
a number;
- if the number has a traditional \
meaning or a classical teaching, use it;
- close with what it may invite the \
reader to reflect on.
Every OTHER pattern: 80 to 130 words, \
same honesty.

Then a "summary" of the day in two or \
three sentences: how much of the world \
was read, how the patterns compare with \
chance, and which one stands out.

HONESTY:
- If beats_chance is under 60, say the \
pattern is the kind chance produces most \
days, and read it gently as a hint.
- A news word that is a real Bible word \
("bible_word") is a stronger link than a \
modern word or a sounded-out name.
- Two independent ways of counting \
agreeing is a genuine second witness.
- Never prophecy, never a sign from God; \
these are hints for reflection.
- Never connect a person to the beast, \
the Antichrist or evil; read events, \
places and things.
- Respect suffering; no wordplay about \
victims. Neutral on politics.
- Use only verses given in the evidence.
- Plain English for an American reader; \
every Hebrew word with letters, how to \
say it, and meaning.

Reply with JSON only:
{"summary": "...",
"patterns": [{"value": 0, "title": "...",
 "reading": "paragraphs split by \\n"}]}"""


def read_patterns(patterns, evidence, found, chance,
                  api_key, model=DEFAULT_MODEL):
    """Returns {"summary", "readings": {value:
    {"title", "reading"}}}."""
    payload = {
        "patterns_found": found,
        "expected_by_chance": chance,
        "patterns": [
            {"number": p["value"],
             "way_of_counting": p.get("method"),
             "ways_that_agree": p.get("ways"),
             "odds": f'about 1 in {p.get("odds")}',
             "beats_chance": p.get("beats_chance"),
             "same_letters_rearranged": p.get("temurah"),
             "classical_number": p.get("classical"),
             "words": [{"word": w["word"], "hebrew": w["hebrew"],
                        "bible_word": w.get("bible_word"),
                        "story": w["headline"],
                        "region": w.get("region", "")}
                       for w in p["words"]],
             "bible": evidence.get(
                 f'{p.get("method_key", "hechrachi")}:{p["value"]}',
                 {})}
            for p in patterns
        ],
    }
    body = {
        "model": model,
        "max_tokens": 8000,
        "system": SYSTEM,
        "messages": [{
            "role": "user",
            "content": json.dumps(payload, ensure_ascii=False,
                                  indent=1),
        }],
    }
    text = "".join(
        b.get("text", "") for b in post(body, api_key, 150)
        if b.get("type") == "text"
    )
    data = parse_json(text)
    readings = {}
    for r in data.get("patterns", []):
        if isinstance(r, dict):
            try:
                v = int(r.get("value"))
            except (TypeError, ValueError):
                continue
            readings[v] = {
                "title": str(r.get("title", "")),
                "reading": str(r.get("reading", "")),
            }
    return {"summary": str(data.get("summary", "")),
            "readings": readings}
