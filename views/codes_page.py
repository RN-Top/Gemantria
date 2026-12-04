"""The Scripture Codes tab.

Hands-on cards for the number and letter
codes found in or read into the Bible.
Every total is computed live.
Verses: King James Version (public
domain).
"""

from html import escape

import streamlit as st

from ciphers.methods import swapped_text
from ciphers.methods import total
from ciphers.sofit import letters_only
from ciphers.sofit import to_base
from ciphers.hebrew_letters import STANDARD
from styles import render as R
from transliteration.en_to_he import prepare_hebrew

# Where each code comes from
IN_TEXT = "In the Bible itself"
LATER = "Found later by the rabbis"
MODERN = "A modern scholar's idea"


# What to show; set at the top of run()
VIEW = {"math": True, "meaning": True}


def show(html):
    st.markdown(html, unsafe_allow_html=True)


def meaning(paragraphs):
    """The why behind the code."""
    if not VIEW["meaning"]:
        return
    body = "".join(
        f"<p>{escape(p)}</p>" for p in paragraphs
    )
    show(
        '<div class="code-meaning">'
        '<div class="code-meaning-head">'
        "Why They Wrote It</div>"
        f"{body}</div>"
    )


def card_head(title, ref, source):
    show(
        '<div class="code-head">'
        f'<div class="code-title">{escape(title)}</div>'
        f'<div class="code-ref">{escape(ref)}</div>'
        f'<span class="code-tag">{escape(source)}</span>'
        "</div>"
    )


def verse(text):
    show(f'<p class="code-verse">“{escape(text)}”</p>')


def math(he_text):
    """Letters, then the sum written out."""
    vals = [STANDARD[to_base(c)] for c in letters_only(he_text)]
    if not VIEW["math"]:
        return sum(vals)
    show(R.script_line(he_text, "Hebrew"))
    show(R.interlinear(he_text, "Hebrew"))
    line = " + ".join(str(v) for v in vals)
    show(
        f'<p class="code-sum">{line} ='
        f" <b>{sum(vals)}</b></p>"
    )
    return sum(vals)


def explain(text):
    if VIEW["math"]:
        show(f'<p class="about">{escape(text)}</p>')


def nero():
    card_head("The Number of a Man", "Revelation 13:18",
              IN_TEXT)
    verse(
        "Here is wisdom. Let him that hath"
        " understanding count the number of the"
        " beast: for it is the number of a man;"
        " and his number is Six hundred"
        " threescore and six."
    )
    form = st.radio(
        "Spell the emperor's name",
        ["Greek form: Neron Kaisar",
         "Latin form: Nero Caesar"],
        key="code_nero",
    )
    if form.startswith("Greek"):
        math("נרון קסר")
        explain(
            "Written in Hebrew letters, the"
            " Greek form of Nero's title counts"
            " to 666."
        )
    else:
        math("נרו קסר")
        explain(
            "Drop the final nun (the Latin form,"
            " Nero) and it counts to 616, and"
            " some early copies of Revelation say"
            " 616. One name explains both"
            " readings, which is why most scholars"
            " read the number as Nero."
        )
    meaning([
        (
            'Revelation was written to Christians living '
            'under Rome. Nero had blamed them for the '
            'great fire of Rome in 64 AD and had many of '
            'them put to death; the Roman historian '
            'Tacitus describes it. To name the emperor '
            'openly was dangerous. A number let those who'
            ' understood know who was meant.'
        ),
        (
            'It also made a point: the beast is "the '
            'number of a man," a ruler of flesh and '
            'blood, not an unbeatable power. After Nero '
            'died in 68 AD, rumors said he would return, '
            'and the beast that "was, and is not" '
            '(Revelation 17:8) may echo that fear.'
        ),
        (
            'Many readers also notice that 6 falls one '
            "short of 7, the Bible's number of "
            'completeness: 666 is short three times over,'
            ' always almost, never whole.'
        ),
    ])


def matthew():
    card_head("Three Times Fourteen", "Matthew 1:17",
              IN_TEXT)
    verse(
        "So all the generations from Abraham to"
        " David are fourteen generations; and"
        " from David until the carrying away into"
        " Babylon are fourteen generations; and"
        " from the carrying away into Babylon"
        " unto Christ are fourteen generations."
    )
    math("דוד")
    explain(
        "Matthew shapes the family tree of the"
        " Messiah, the son of David, into three"
        " sets of 14, and David's name counts to"
        " 14. David is also the 14th name in the"
        " list. Many scholars think this is on"
        " purpose; Matthew never says it out"
        " loud."
    )
    meaning([
        (
            'Matthew wanted his readers to see Jesus as '
            "the promised king from David's family. "
            "Building the family tree on David's number "
            'says "this is David\'s son" in the very shape'
            ' of the list.'
        ),
        (
            'Some scholars add that three fourteens are '
            'six sevens, so Jesus begins the seventh '
            'seven: seven being the number of completion '
            'and Sabbath rest. For Matthew, history was '
            'not random. It was moving toward its '
            'fulfillment.'
        ),
    ])


def jeremiah():
    card_head("The Flipped Alphabet", "Jeremiah 25:26,"
              " 51:1, 51:41", IN_TEXT)
    verse(
        "...and the king of Sheshach shall drink"
        " after them."
    )
    explain(
        "Atbash swaps the first letter of the"
        " alphabet with the last, the second with"
        " the second to last, and so on."
        " Jeremiah writes Sheshach (ששך) for"
        " Babylon (בבל), and Leb-kamai (לב"
        " קמי, \"the heart of those who rise"
        " against me\") for the Chaldeans (כשדים)."
    )
    rows = [
        ("בבל", "Babel, Babylon"),
        ("כשדים", "Kasdim, the Chaldeans"),
    ]
    for word, name in rows:
        out = swapped_text(word, "atbash")
        show(
            '<div class="code-swap">'
            f'<span class="he" dir="rtl">{word}</span>'
            ' <span class="arrow">→</span> '
            f'<span class="he" dir="rtl">{out}</span>'
            f'<div class="m-note">{escape(name)}</div>'
            "</div>"
        )
    mine = st.text_input(
        "Try it: type a Hebrew word (or"
        " English, and we spell it)",
        key="code_atbash",
    )
    if mine.strip():
        he, _ = prepare_hebrew(mine)
        show(
            '<div class="code-swap">'
            f'<span class="he" dir="rtl">{escape(he)}</span>'
            ' <span class="arrow">→</span> '
            f'<span class="he" dir="rtl">'
            f'{escape(swapped_text(he, "atbash"))}</span>'
            "</div>"
        )
    meaning([
        (
            'Babylon had conquered Judah and burned '
            'Jerusalem. Atbash turns the alphabet upside '
            'down, and with it the name of the conqueror:'
            " a scribe's way of saying that the order of "
            'the world will be overturned.'
        ),
        (
            'It was hardly a secret, since Jeremiah also '
            'names Babylon openly in the same chapters. '
            'So most scholars see a taunt, the kind of '
            'mocking curse prophets spoke against enemy '
            'nations.'
        ),
        (
            'And look closer: "Leb-kamai" is real Hebrew,'
            ' "the heart of those who rise up against '
            'me." Flip the Chaldeans\' name and you find '
            'what they are before God.'
        ),
    ])


def _triangle(rows):
    """Dots in a triangle: 1, 2, 3 ... rows."""
    lines = "".join(
        '<div class="tri-row">'
        + '<span class="dot"></span>' * n
        + "</div>"
        for n in range(1, rows + 1)
    )
    return f'<div class="triangle">{lines}</div>'


def fish():
    card_head("The 153 Fish", "John 21:11", MODERN)
    verse(
        "Simon Peter went up, and drew the net to"
        " land full of great fishes, an hundred"
        " and fifty and three: and for all there"
        " were so many, yet was not the net"
        " broken."
    )
    show(_triangle(17))
    explain(
        "153 is 1 + 2 + 3 + ... + 17: stack the"
        " numbers 1 to 17 and they make a perfect"
        " triangle of 153, as Augustine noticed"
        " long ago."
    )
    explain(
        "A modern proposal links it to Ezekiel"
        " 47:10, where fishers stand \"from"
        " Engedi even unto Eneglaim.\" In Hebrew,"
        " Gedi counts to 17 and Eglaim to 153:"
    )
    math("גדי")
    math("עגלים")
    meaning([
        (
            'Early Christians read the catch as a picture'
            ' of the church. Jerome wrote that the old '
            'naturalists counted 153 kinds of fish, so '
            'the net holds every kind of person, and it '
            'does not break.'
        ),
        (
            'Augustine saw 17 as 10 + 7: the Ten '
            'Commandments joined with the seven gifts of '
            'the Spirit, law and grace together.'
        ),
        (
            'The Ezekiel link adds another layer. Ezekiel'
            ' saw a river flowing out of the Temple that '
            'brings the Dead Sea to life, so full of fish'
            ' that fishers line its shore from Engedi to '
            'Eneglaim. If John is pointing there, the '
            'miracle says the prophecy is coming true: '
            'the living water has arrived.'
        ),
    ])


def eliezer():
    card_head("Abraham's 318 Men", "Genesis 14:14",
              LATER)
    verse(
        "...he armed his trained servants, born"
        " in his own house, three hundred and"
        " eighteen, and pursued them unto Dan."
    )
    math("אליעזר")
    explain(
        "The Talmud (Nedarim 32a) notes that"
        " Eliezer, Abraham's servant, counts to"
        " 318, and reads the verse as Abraham"
        " going out with Eliezer alone."
    )
    meaning([
        (
            'The plain story says Abraham took 318 men to'
            ' rescue his nephew Lot from four kings. The '
            'rabbis noticed that 318 is the number of his'
            " servant Eliezer's name, and taught that "
            'Abraham really went out with Eliezer alone.'
        ),
        (
            'The lesson: Abraham won by faith in God, not'
            ' by the size of his army. A number in the '
            'story becomes a person, and the person '
            'becomes a teaching about trust.'
        ),
    ])


def shiloh():
    card_head("Until Shiloh Come", "Genesis 49:10",
              LATER)
    verse(
        "The sceptre shall not depart from Judah,"
        " nor a lawgiver from between his feet,"
        " until Shiloh come."
    )
    a = math("יבא שילה")
    b = math("משיח")
    if a == b:
        explain(
            "\"Shiloh shall come\" and \"Messiah\""
            " both count to 358, as the Ba'al"
            " HaTurim pointed out in the 1300s."
        )
    meaning([
        (
            "Genesis 49 is Jacob's blessing over his "
            'sons. "Shiloh" is a puzzling word here, and '
            'Jewish and Christian readers alike have long'
            ' heard the Messiah in it. The ancient '
            'Aramaic translation, Targum Onkelos, renders'
            ' it "until the Messiah comes."'
        ),
        (
            'The matching number came much later, as a '
            'seal on what readers already believed: the '
            'royal line of Judah carries the promise of '
            'the coming king.'
        ),
    ])


def run():
    show(R.section("Codes in Scripture"))
    show(R.note(
        "The real number and letter codes of the"
        " Bible, worked out in front of you. Each"
        " card says whether the code is in the"
        " Bible itself or was found by later"
        " readers."
    ))
    view = st.radio(
        "Look at it as",
        ["The code and its meaning",
         "Only the code (the math)",
         "Only the meaning"],
        key="code_view",
    )
    # "Only the meaning" hides the math;
    # "Only the code" hides the meaning.
    VIEW["math"] = not view.startswith("Only the m")
    VIEW["meaning"] = not view.startswith("Only the c")
    cards = [nero, matthew, jeremiah, fish,
             eliezer, shiloh]
    for i, card in enumerate(cards):
        if i:
            show(R.ornament())
        card()
