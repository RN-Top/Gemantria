"""Signs, step 3: read the stories whose
words truly reach the number.

No searching here, so it costs only the
usual reading. The counts come from the
app; the AI only interprets them.
"""

import json

from api.interpret import DEFAULT_MODEL
from api.signs import parse_json
from api.signs import post

SYSTEM = """You read news stories through \
the Hebrew Bible and gematria (the old \
Jewish way of counting letters) for a \
seeker. The app has already counted every \
word; trust its numbers and never redo \
the math.

For each story given, write:
- "connection": which word of the story \
reaches the seeker's number, its Hebrew \
spelling and how it was counted, and \
what in scripture shares that number \
(use only the Bible words in the \
evidence);
- "reflection": two or three sentences \
on what it might invite the seeker to \
consider.
Then a two or three sentence "summary".

RULES:
- These are hints to reflect on, never \
proof of prophecy or a sign from God. \
Say so once, gently, in the summary.
- Say when a link rests on a guessed \
spelling of a non-Hebrew word ("strength" \
below 3) and so is weak.
- Never connect any person to the beast, \
the Antichrist or evil. Read events, \
places and things, not people.
- Respect suffering: no wordplay about \
victims.
- Neutral on politics.
- Plain English for an American reader; \
every Hebrew word with letters, how to \
say it, and meaning.

Reply with JSON only:
{"summary": "...",
"readings": [{"url": "...",
 "connection": "...", "reflection": "..."}]}"""


def read_hits(number, stories, evidence, api_key,
              model=DEFAULT_MODEL):
    """Returns {"summary", "readings": {url:
    {"connection", "reflection"}}}."""
    slim = [
        {"headline": s.get("headline"), "url": s.get("url"),
         "summary": s.get("summary"),
         "number_in_story": s.get("number_hit"),
         "words_that_reach_it": [
             {"word": w["word"],
              "spelling": w["hit"]["spelling"],
              "how_spelled": w["hit"]["how"],
              "counted_by": w["hit"]["method"],
              "strength": w["hit"]["strength"]}
             for w in s.get("word_hits", [])
         ]}
        for s in stories
    ]
    body = {
        "model": model,
        "max_tokens": 4000,
        "system": SYSTEM,
        "messages": [{
            "role": "user",
            "content": (
                f"The seeker's number: {number}\n"
                "Stories:\n"
                + json.dumps(slim, ensure_ascii=False, indent=1)
                + "\nEvidence from the Hebrew Bible:\n"
                + json.dumps(evidence, ensure_ascii=False,
                             indent=1)
            ),
        }],
    }
    text = "".join(
        b.get("text", "") for b in post(body, api_key, 150)
        if b.get("type") == "text"
    )
    data = parse_json(text)
    readings = {}
    for r in data.get("readings", []):
        if isinstance(r, dict) and r.get("url"):
            readings[r["url"]] = {
                "connection": str(r.get("connection", "")),
                "reflection": str(r.get("reflection", "")),
            }
    return {"summary": str(data.get("summary", "")),
            "readings": readings}
