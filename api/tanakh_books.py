"""The 39 books of the Tanakh, in order.

Titles match Sefaria's export exactly.
"""

TORAH = [
    "Genesis", "Exodus", "Leviticus",
    "Numbers", "Deuteronomy",
]

PROPHETS = [
    "Joshua", "Judges", "I Samuel",
    "II Samuel", "I Kings", "II Kings",
    "Isaiah", "Jeremiah", "Ezekiel",
    "Hosea", "Joel", "Amos", "Obadiah",
    "Jonah", "Micah", "Nahum", "Habakkuk",
    "Zephaniah", "Haggai", "Zechariah",
    "Malachi",
]

WRITINGS = [
    "Psalms", "Proverbs", "Job",
    "Song of Songs", "Ruth", "Lamentations",
    "Ecclesiastes", "Esther", "Daniel",
    "Ezra", "Nehemiah", "I Chronicles",
    "II Chronicles",
]

SECTIONS = {
    "Torah": TORAH,
    "Prophets": PROPHETS,
    "Writings": WRITINGS,
}

# Choices shown in the app
SCOPES = {
    "Torah (fast)": ["Torah"],
    "Torah + Prophets": ["Torah", "Prophets"],
    "Whole Tanakh": [
        "Torah", "Prophets", "Writings",
    ],
}


def books_for(scope):
    """[(section, book), ...] for a scope."""
    out = []
    for section in SCOPES[scope]:
        for book in SECTIONS[section]:
            out.append((section, book))
    return out
