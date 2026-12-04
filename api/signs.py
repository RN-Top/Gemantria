"""Signs: current events that involve a
number, found with Claude's web search and
read through scripture.

Uses the Anthropic API key in Streamlit
secrets. Each search run costs a little:
up to MAX_SEARCHES web searches, about
one cent each, plus the usual reading cost.
"""

import json

import requests

from api.interpret import DEFAULT_MODEL
from api.interpret import URL
from api.interpret import InterpretError

MAX_SEARCHES = 5

SYSTEM = """You help a seeker look for \
numbers in today's news and read them \
through the Hebrew Bible and the old \
Jewish way of counting letters \
(gematria). Use the web search tool.

TASK: search recent news (the last few \
weeks) for real events in which the \
seeker's number appears plainly: a count, \
a date, a figure, a score, a price, a \
place. Find 3 to 6 such stories from \
reliable news sources. If a topic is \
given, stay within it.

For each story, connect the number to \
scripture using ONLY the evidence given \
(Bible words and verses that carry the \
number), then offer a short reflection.

RULES:
- Report the news accurately, from the \
search results only. Every story must \
have the real URL of a search result.
- Never say an event fulfills prophecy \
or is a sign from God. Offer it as a \
hint to reflect on, as the old readers \
treated number links.
- Say honestly how common the number is \
("numbers like 7 turn up in the news \
every day").
- Never connect a living person to the \
beast, the Antichrist, 666 or any evil \
figure. If a story is about a person, \
keep the reading on the event, not the \
person's character.
- Treat deaths, disasters and suffering \
with respect: no wordplay about victims; \
skip such stories if a respectful \
reading is not possible.
- Stay neutral on politics: report, do \
not take sides.
- Plain English for an American reader. \
Every Hebrew word: letters, how to say \
it, meaning.

Reply with JSON only, after your \
searches, no other text:
{"summary": "two or three sentences",
"stories": [
 {"headline": "...", "date": "...",
  "source": "site name", "url": "...",
  "where_the_number_appears": "...",
  "scripture": "the Bible word or verse \
it echoes, from the evidence",
  "reflection": "two or three sentences",
  "how_unusual": "common | notable | \
striking"}
]}"""


def _evidence_text(number, topic, evidence):
    return (
        f"The seeker's number: {number}\n"
        f"Topic (optional): {topic or 'any'}\n"
        "Evidence from the Hebrew Bible:\n"
        + json.dumps(evidence, ensure_ascii=False, indent=1)
    )


def _collect(blocks):
    """Search result links, and the final
    text after the last search."""
    results = []
    text_parts = []
    for b in blocks:
        kind = b.get("type")
        if kind == "web_search_tool_result":
            text_parts = []
            content = b.get("content")
            if isinstance(content, list):
                for r in content:
                    if r.get("type") == "web_search_result":
                        results.append({
                            "url": r.get("url", ""),
                            "title": r.get("title", ""),
                            "age": r.get("page_age", ""),
                        })
        elif kind == "text":
            text_parts.append(b.get("text", ""))
    return results, "".join(text_parts)


def _parse(text):
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < start:
        raise InterpretError("No JSON in the reply")
    try:
        return json.loads(text[start:end + 1])
    except ValueError as e:
        raise InterpretError("Bad JSON") from e


def find_signs(number, topic, evidence, api_key,
               model=DEFAULT_MODEL, timeout=240):
    """Returns {"summary", "stories", "sources"}.
    Stories whose URL was not in the search
    results are dropped, so nothing is made up.
    """
    body = {
        "model": model,
        "max_tokens": 4000,
        "system": SYSTEM,
        "tools": [{
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": MAX_SEARCHES,
        }],
        "messages": [{
            "role": "user",
            "content": _evidence_text(number, topic, evidence),
        }],
    }
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    try:
        r = requests.post(URL, json=body,
                          headers=headers, timeout=timeout)
    except requests.RequestException as e:
        raise InterpretError(str(e)) from e
    if r.status_code != 200:
        raise InterpretError(
            f"API error {r.status_code}: {r.text[:300]}"
        )
    results, text = _collect(r.json().get("content", []))
    data = _parse(text)
    known = {x["url"] for x in results}
    stories = [
        s for s in data.get("stories", [])
        if isinstance(s, dict) and s.get("url") in known
    ]
    return {
        "summary": str(data.get("summary", "")),
        "stories": stories,
        "sources": results,
    }
