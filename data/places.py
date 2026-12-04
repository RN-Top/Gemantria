"""Hebrew names of places, as written in
the Bible or in standard modern Hebrew.

(English, Hebrew)
"""

PLACES = [
    # Bible lands and cities
    ("Jerusalem", "ירושלים"), ("Israel", "ישראל"),
    ("Zion", "ציון"), ("Judah", "יהודה"),
    ("Judea", "יהודה"), ("Samaria", "שומרון"),
    ("Galilee", "גליל"), ("Egypt", "מצרים"),
    ("Babylon", "בבל"), ("Assyria", "אשור"),
    ("Persia", "פרס"), ("Damascus", "דמשק"),
    ("Lebanon", "לבנון"), ("Jordan", "ירדן"),
    ("Gaza", "עזה"), ("Bethlehem", "בית לחם"),
    ("Nazareth", "נצרת"), ("Jericho", "יריחו"),
    ("Hebron", "חברון"), ("Sinai", "סיני"),
    ("Euphrates", "פרת"), ("Tigris", "חדקל"),
    ("Nineveh", "נינוה"), ("Tyre", "צור"),
    ("Sidon", "צידון"), ("Edom", "אדום"),
    ("Moab", "מואב"), ("Canaan", "כנען"),
    ("Greece", "יוון"), ("India", "הודו"),
    ("Ethiopia", "כוש"), ("Megiddo", "מגידו"),
    ("Armageddon", "הר מגידו"),
    # Modern countries and places
    ("Rome", "רומא"), ("Italy", "איטליה"),
    ("Iran", "איראן"), ("Iraq", "עיראק"),
    ("Syria", "סוריה"), ("Turkey", "טורקיה"),
    ("Saudi Arabia", "ערב הסעודית"),
    ("Yemen", "תימן"), ("Russia", "רוסיה"),
    ("Ukraine", "אוקראינה"), ("China", "סין"),
    ("Japan", "יפן"), ("Korea", "קוריאה"),
    ("America", "אמריקה"),
    ("United States", "ארצות הברית"),
    ("Europe", "אירופה"), ("Africa", "אפריקה"),
    ("Asia", "אסיה"), ("England", "אנגליה"),
    ("Britain", "בריטניה"), ("France", "צרפת"),
    ("Germany", "גרמניה"), ("Spain", "ספרד"),
    ("Canada", "קנדה"), ("Mexico", "מקסיקו"),
    ("Brazil", "ברזיל"), ("Australia", "אוסטרליה"),
    ("Washington", "וושינגטון"),
    ("New York", "ניו יורק"), ("London", "לונדון"),
    ("Paris", "פריז"), ("Moscow", "מוסקבה"),
    ("Beijing", "בייג׳ינג"), ("Tehran", "טהרן"),
    ("Tel Aviv", "תל אביב"), ("Vatican", "הוותיקן"),
]

PLACE_BY_NAME = {en.lower(): he for en, he in PLACES}
