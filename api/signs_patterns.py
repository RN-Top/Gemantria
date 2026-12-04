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
word of today's headlines in Hebrew and \
found numbers that DIFFERENT words from \
DIFFERENT stories share. Trust its math; \
never redo it.

For each pattern given, write:
- "title": a short name for it;
- "reading": 120 to 180 words. Name the \
words that meet on this number and the \
stories they come from. Then look at the \
Bible words that carry the same number \
(from the evidence) and ask: do the \
meanings speak to each other? A theme \
match (a flood story meeting a Flood word) \
is the real find; say plainly when the \
link is only a number. Close with what it \
might invite the seeker to reflect on.
Then a "summary" of the day in two or \
three sentences that is honest about \
chance: compare the patterns found with \
the number expected by chance (given).

RULES:
- Hints to reflect on, never prophecy or \
proof of a sign from God.
- Never connect a person to the beast, \
the Antichrist or evil; read events, \
places and things.
- Respect suffering; no wordplay about \
victims. Neutral on politics.
- Plain English for an American reader; \
every Hebrew word with letters, how to \
say it, and meaning.

Reply with JSON only:
{"summary": "...",
"patterns": [{"value": 0, "title": "...",
 "reading": "..."}]}"""


def read_patterns(patterns, evidence, found, chance,
                  api_key, model=DEFAULT_MODEL):
    """Returns {"summary", "readings": {value:
    {"title", "reading"}}}."""
    payload = {
        "patterns_found": found,
        "expected_by_chance": chance,
        "patterns": [
            {"number": p["value"],
             "words": [{"word": w["word"], "hebrew": w["hebrew"],
                        "story": w["headline"]}
                       for w in p["words"]],
             "bible": evidence.get(p["value"], {})}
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
