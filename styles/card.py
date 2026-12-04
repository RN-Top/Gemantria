"""The picture card: a parchment keepsake
with a name, its Hebrew spelling, its
number in a wax seal, and the word of
the reading. 1080 x 1350 (good for
phones and social posts).

Fonts are bundled in assets/fonts
(SIL Open Font License).
"""

import io
import math
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFilter
from PIL import ImageFont
from PIL import features

FONTS = Path(__file__).parent.parent / "assets" / "fonts"
W, H = 1080, 1350

INK = (43, 29, 14)
INK_SOFT = (62, 39, 35)
RUBRIC = (122, 28, 28)
GOLD = (156, 122, 60)
GOLD_LIGHT = (222, 190, 120)
VELLUM = (241, 230, 203)
VELLUM_DARK = (214, 192, 150)

RAQM = features.check("raqm")


def _font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except (OSError, ValueError):
            pass
    return f


def _he_font(size, weight="Bold"):
    path = str(FONTS / "FrankRuhlLibre.ttf")
    if RAQM:
        f = ImageFont.truetype(
            path, size, layout_engine=ImageFont.Layout.RAQM
        )
    else:
        f = ImageFont.truetype(
            path, size, layout_engine=ImageFont.Layout.BASIC
        )
    try:
        f.set_variation_by_name(weight)
    except (OSError, ValueError):
        pass
    return f


def _he_text(text):
    """Without a bidi engine, Hebrew must be
    drawn in reverse to read right to left."""
    return text if RAQM else text[::-1]


def _he_kw():
    return {"direction": "rtl"} if RAQM else {}


def _fit(draw, text, make_font, start, max_w, **kw):
    """Largest font size that fits max_w."""
    size = start
    while size > 20:
        f = make_font(size)
        if draw.textlength(text, font=f, **kw) <= max_w:
            return f
        size -= 6
    return make_font(size)


def _parchment():
    """A fresh copy of the cached vellum."""
    return _parchment_base().copy()


@lru_cache(maxsize=1)
def _parchment_base():
    """Vellum with light in the middle,
    burnt edges and fine speckle (made once)."""
    img = Image.new("RGB", (W, H), VELLUM)
    px = img.load()
    cx, cy = W / 2, H * 0.45
    maxd = (cx ** 2 + cy ** 2) ** 0.5
    rnd = random.Random(7)
    for y in range(H):
        for x in range(0, W):
            d = (((x - cx) ** 2 + (y - cy) ** 2) ** 0.5) / maxd
            t = min(1.0, d ** 1.8 * 1.25)
            r = VELLUM[0] + (VELLUM_DARK[0] - VELLUM[0]) * t
            g = VELLUM[1] + (VELLUM_DARK[1] - VELLUM[1]) * t
            b = VELLUM[2] + (VELLUM_DARK[2] - VELLUM[2]) * t
            n = rnd.uniform(-7, 7)
            px[x, y] = (int(r + n), int(g + n), int(b + n * 0.8))
    # burnt edge: dark brown fading inward
    edge = Image.new("L", (W, H), 0)
    ed = ImageDraw.Draw(edge)
    ed.rectangle([0, 0, W, H], outline=255, width=60)
    edge = edge.filter(ImageFilter.GaussianBlur(45))
    burnt = Image.new("RGB", (W, H), (92, 58, 24))
    return Image.composite(burnt, img, edge.point(lambda v: int(v * 0.75)))


def _frame(d):
    for inset, width in ((48, 4), (62, 2)):
        d.rectangle([inset, inset, W - inset, H - inset],
                    outline=GOLD, width=width)
    # corner diamonds
    for x, y in ((55, 55), (W - 55, 55), (55, H - 55),
                 (W - 55, H - 55)):
        s = 16
        d.polygon([(x, y - s), (x + s, y), (x, y + s),
                   (x - s, y)], fill=RUBRIC, outline=GOLD)


def _rule(d, y, half=170):
    cx = W // 2
    d.line([(cx - half, y), (cx - 22, y)], fill=GOLD, width=2)
    d.line([(cx + 22, y), (cx + half, y)], fill=GOLD, width=2)
    s = 10
    d.polygon([(cx, y - s), (cx + s, y), (cx, y + s),
               (cx - s, y)], fill=GOLD)


def _center(d, y, text, font, fill, **kw):
    w = d.textlength(text, font=font, **kw)
    d.text(((W - w) / 2, y), text, font=font, fill=fill, **kw)


def _is_hebrew(text):
    return any("\u05D0" <= c <= "\u05EA" for c in text)


def _glow_hebrew(img, y, text, font):
    """Crimson script with a soft gold glow
    (Hebrew right to left; Greek as is)."""
    if _is_hebrew(text):
        t, kw = _he_text(text), _he_kw()
    else:
        t, kw = text, {}
    d = ImageDraw.Draw(img)
    w = d.textlength(t, font=font, **kw)
    x = (W - w) / 2
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).text((x, y), t, font=font, fill=255, **kw)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    gold = Image.new("RGB", (W, H), GOLD_LIGHT)
    img.paste(gold, (0, 0), glow.point(lambda v: int(v * 0.8)))
    d = ImageDraw.Draw(img)
    d.text((x, y), t, font=font, fill=RUBRIC, **kw)


def _seal(img, cy, number):
    """The number pressed into red wax."""
    r = 120
    cx = W // 2
    seal = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    # uneven wax edge
    rnd = random.Random(3)
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        rr = r + rnd.uniform(-7, 9)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    sd.polygon(pts, fill=(110, 20, 20, 255))
    sd.ellipse([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14],
               fill=(140, 32, 30, 255))
    sd.ellipse([cx - r + 24, cy - r + 24, cx + r - 24, cy + r - 24],
               outline=(222, 190, 120, 200), width=2)
    shadow = seal.split()[3].filter(ImageFilter.GaussianBlur(10))
    img.paste((60, 30, 10), (6, 10), shadow.point(lambda v: int(v * 0.5)))
    img.paste(seal, (0, 0), seal)
    d = ImageDraw.Draw(img)
    text = str(number)
    f = _fit(d, text, lambda s: _font("Cinzel.ttf", s, "Bold"),
             110, 2 * r - 70)
    box = d.textbbox((0, 0), text, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text((cx - tw / 2 - box[0], cy - th / 2 - box[1]),
           text, font=f, fill=(240, 217, 160))


def make_card(name, hebrew, number, word=None,
              method="standard count",
              label="THE WORD OF YOUR READING",
              site="gemantria.streamlit.app"):
    """JPEG bytes. word: {"he", "say", "meaning"}
    shown under label (optional)."""
    img = _parchment()
    d = ImageDraw.Draw(img)
    _frame(d)

    _center(d, 110, "GEMATRIA ORACLE",
            _font("Cinzel.ttf", 44, "Bold"), RUBRIC)
    _rule(d, 185)

    nf = _fit(d, name, lambda s: _font("EBGaramond-Italic.ttf", s),
              84, W - 220)
    _center(d, 215, name, nf, INK)

    if _is_hebrew(hebrew):
        hf = _fit(d, _he_text(hebrew), lambda s: _he_font(s),
                  230, W - 220, **_he_kw())
    else:
        hf = _fit(d, hebrew,
                  lambda s: _font("EBGaramond.ttf", s, "Bold"),
                  200, W - 220)
    _glow_hebrew(img, 320, hebrew, hf)

    _seal(img, 720, number)
    d = ImageDraw.Draw(img)
    _center(d, 860, method.upper(),
            _font("Cinzel.ttf", 26), INK_SOFT)

    if word and word.get("he"):
        _rule(d, 925, 240)
        lab = _fit(d, label, lambda s: _font("Cinzel.ttf", s, "Bold"),
                   30, W - 220)
        _center(d, 955, label, lab, RUBRIC)
        wf = _he_font(120)
        t = _he_text(word["he"])
        w = d.textlength(t, font=wf, **_he_kw())
        d.text(((W - w) / 2, 1000), t, font=wf, fill=INK,
               **_he_kw())
        line = " · ".join(
            x for x in (word.get("say", ""), word.get("meaning", ""))
            if x
        )
        lf = _fit(d, line, lambda s: _font("EBGaramond-Italic.ttf", s),
                  44, W - 240)
        _center(d, 1150, line, lf, INK_SOFT)

    _center(d, H - 118, site, _font("Cinzel.ttf", 24), GOLD)

    out = io.BytesIO()
    img.save(out, format="JPEG", quality=90, optimize=True)
    return out.getvalue()
