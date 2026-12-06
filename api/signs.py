"""Signs, step 1: search the news.

Claude searches recent news and lists the
key words of each story (places, groups,
events, things). The app does all the
counting itself, in search/news_terms.py.

Each search run uses up to MAX_SEARCHES
web searches on the API key, about one
cent each, plus the usual reading cost.
"""

import requests

from api.interpret import DEFAULT_MODEL
from api.interpret import URL
from api.interpret import InterpretError

MAX_SEARCHES = 12

SYSTEM = """You gather today's news for a \
gematria app (the old Jewish way of \
counting the letters of words). Use the \
web search tool.

TASK: gather as much of the world's news \
as you can, freshest first (the last few \
days; up to two weeks only if needed).
- Search region by region: the Americas, \
Europe, the Middle East, Africa, Asia, \
and Oceania and the Pacific. Then search \
world-wide subjects: science and space, \
the economy, climate and weather, \
religion, health.
- If a topic is given, search that topic \
in every region.
- Pick 25 to 30 real stories, at least 3 \
per region, from reputable outlets in \
any country (English editions are fine). \
Do not let one country dominate.

For each story list its KEY WORDS, the \
words the app will count in Hebrew:
- places (cities, countries, rivers, \
mountains), organizations, companies, \
events, objects, and the main nouns of \
the headline;
- 3 to 8 words or short phrases per \
story, in English, exactly as written;
- for each, "hebrew": the usual Hebrew \
word for it, without vowel points (storm \
= סערה, peace = שלום, war = מלחמה), or \
the standard Hebrew spelling of a place \
or group; use "" if there is none;
- NEVER the name of a person, living or \
dead. Skip people's names entirely.
Also list any numbers that appear in the \
story (counts, dates, prices, scores).

RULES: report the news accurately from \
the search results only; every story \
needs the real URL of a search result; \
no opinions on politics; do not do any \
gematria yourself.

Reply with JSON only, after your \
searches, no other text:
{"stories": [
 {"headline": "...", "date": "...",
  "source": "site name", "url": "...",
  "summary": "one plain sentence",
  "key_words": [{"word": "...",
    "hebrew": "...",
    "kind": "place | group | event | \
thing | word"}],
  "numbers": [0],
  "region": "Americas | Europe | Middle \
East | Africa | Asia | Oceania | World"}
]}"""


def _headers(api_key):
    return {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }


def post(body, api_key, timeout=240):
    """Send one request; return content."""
    try:
        r = requests.post(URL, json=body,
                          headers=_headers(api_key),
                          timeout=timeout)
    except requests.RequestException as e:
        raise InterpretError(str(e)) from e
    if r.status_code != 200:
        raise InterpretError(
            f"API error {r.status_code}: {r.text[:300]}"
        )
    return r.json().get("content", [])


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


def parse_json(text):
    from api.interpret import loads
    return loads(text)


def find_news(topic, api_key, model=DEFAULT_MODEL):
    """Stories with key words and numbers.
    Stories whose URL was not in the search
    results are dropped, so nothing is made up.
    """
    body = {
        "model": model,
        "max_tokens": 16000,
        "system": SYSTEM,
        "tools": [{
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": MAX_SEARCHES,
        }],
        "messages": [{
            "role": "user",
            "content": f"Topic: {topic or 'main world news'}",
        }],
    }
    results, text = _collect(post(body, api_key))
    data = parse_json(text)
    known = {x["url"] for x in results}
    return [
        s for s in data.get("stories", [])
        if isinstance(s, dict) and s.get("url") in known
    ]
