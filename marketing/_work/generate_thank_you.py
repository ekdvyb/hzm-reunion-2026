#!/usr/bin/env python3
"""Generate the official HZM Reunion 2026 thank-you notice (A4 letterhead).

Drawn at final 300 dpi size in the project palette, with the brand lockup in
the header and the monogram in the footer. A single vertical cursor keeps the
blocks from overlapping; the page asserts it stayed inside the trim margin.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FONTS = os.path.join(ROOT, "tshirt-designs", "fonts")
BRAND = os.path.join(ROOT, "marketing", "campaign", "brand")
OUT = os.path.join(ROOT, "marketing", "campaign", "press")

ARCHIVO = os.path.join(FONTS, "ArchivoBlack.ttf")
CORM = os.path.join(FONTS, "CormorantGaramond.ttf")
MREG = os.path.join(FONTS, "Montserrat.ttf")
MBOLD = os.path.join(FONTS, "Montserrat-Bold.ttf")
LOGO_GOLD = os.path.join(BRAND, "logo-horizontal-gold-3000x760.png")
MONO_FOREST = os.path.join(BRAND, "monogram-forest-1600.png")

INK = (7, 22, 15)
FOREST = (13, 43, 31)
GOLD = (229, 171, 62)
CHAMP = (247, 227, 174)
COPPER = (150, 96, 28)
CREAM = (247, 242, 228)
WHITE = (255, 255, 255)
MUTED = (196, 205, 196)

COMMITTEE = [
    ("Chairman Mukwaira", "Chairperson"),
    ("President Bomba", "President and Chief Treasurer"),
    ("Kirth Chauya", ""),
    ("Samantha Chauya", ""),
    ("Tawanda and Cathy Mack", ""),
    ("Elvis Kwaramba", ""),
    ("Brandon Gundani", ""),
]

CONTACTS = [
    ("Samantha Chauya", "0779 227 983"),
    ("Griffiths Mukwaira", "0776 451 344"),
    ("Elvis Kwaramba", "0772 527 284"),
]

BODY = [
    "The Harare Zimbabwe Mission Reunion 2026 is complete, and the committee "
    "thanks every comrade, family and friend who made the day a success. To "
    "those who travelled from Harare, from Marondera, from across Zimbabwe and "
    "from far away \u2014 some at real cost and inconvenience \u2014 thank you "
    "for coming home.",
    "Thank you to those who honoured Chikonoganda at the memorial service, who "
    "met us at The Temple and who travelled on to Kingfisher Park. Thank you "
    "for the stories and the laughter, and to every hand that set up, cooked, "
    "served, drove and cleaned up without waiting to be asked. To those who "
    "paid early and brought others along, and to the families and children who "
    "filled the park with life \u2014 you are the reason this reunion happened.",
    "To everyone who came through: well done. The fellowship did not end at "
    "Kingfisher Park; it goes with us. May we carry it until we meet again.",
]

A4 = (2480, 3508)


# ---------------------------------------------------------------- helpers
def font(path, size):
    return ImageFont.truetype(path, max(1, int(size)))


def tw(d, s, f, tracking=0):
    if not tracking:
        return d.textlength(s, font=f)
    return sum(d.textlength(c, font=f) for c in s) + tracking * max(0, len(s) - 1)


def text(d, xy, s, f, fill, anchor="lt", tracking=0):
    x, y = xy
    if tracking:
        total = tw(d, s, f, tracking)
        if anchor[0] == "m":
            x -= total / 2
        elif anchor[0] == "r":
            x -= total
        for ch in s:
            d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
            x += d.textlength(ch, font=f) + tracking
    else:
        d.text((x, y), s, font=f, fill=fill, anchor=anchor)


def wrap(d, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if tw(d, test, f) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, s, f, fill, x, y, max_w, leading=1.45, anchor="lt"):
    for line in wrap(d, s, f, max_w):
        d.text((x, y), line, font=f, fill=fill, anchor=anchor)
        y += f.size * leading
    return y


def rule(d, x0, x1, y, color, w):
    d.line([(x0, y), (x1, y)], fill=color, width=max(1, int(w)))


def label(d, x, y, s, size, color=COPPER, track=0.30, anchor="lt"):
    f = font(MBOLD, size)
    text(d, (x, y), s, f, color, anchor=anchor, tracking=f.size * track)


def paste(im, path, width, xy):
    src = Image.open(path).convert("RGBA")
    height = int(width * src.height / src.width)
    im.alpha_composite(src.resize((int(width), height), Image.LANCZOS),
                       (int(xy[0]), int(xy[1])))
    return height


# ---------------------------------------------------------------- notice
def notice(w, h):
    im = Image.new("RGBA", (w, h), CREAM)
    d = ImageDraw.Draw(im)
    m = w * 0.088

    # letterhead band
    band = h * 0.122
    d.rectangle([0, 0, w, band], fill=FOREST)
    d.rectangle([0, 0, w, h * 0.0022], fill=GOLD)
    d.rectangle([0, band, w, band + h * 0.0022], fill=GOLD)
    lh = h * 0.050
    paste(im, LOGO_GOLD, lh * 3000 / 760, (m, (band - lh) / 2))

    d = ImageDraw.Draw(im)
    label(d, w - m, band - h * 0.062, "OFFICIAL THANK-YOU NOTICE",
          w * 0.0068, GOLD, 0.28, "rt")
    f = font(MBOLD, w * 0.0082)
    text(d, (w - m, band - h * 0.040), "HARARE, ZIMBABWE  \u00b7  5 DECEMBER 2026",
         f, CHAMP, anchor="rt", tracking=f.size * 0.08)

    y = band + h * 0.034

    label(d, m, y, "FOR IMMEDIATE RELEASE", w * 0.0072, COPPER, 0.34)
    y += h * 0.022

    f = font(CORM, w * 0.047)
    text(d, (m, y), "Thank you, comrades.", f, FOREST)
    y += f.size * 1.02
    f = font(CORM, w * 0.028)
    text(d, (m, y), "Reunion 2026 was a success because of you.", f, COPPER)
    y += f.size * 1.30

    rule(d, m, w - m, y, GOLD, w * 0.0016)
    y += h * 0.026

    f = font(MREG, w * 0.0162)
    for i, p in enumerate(BODY):
        y = para(d, p, f, INK, m, y, w - 2 * m)
        y += h * 0.011 if i < len(BODY) - 1 else 0
    y += h * 0.026

    # committee card
    pad = w * 0.030
    row = h * 0.0325
    rows = (len(COMMITTEE) + 1) // 2
    card_h = pad * 2 + h * 0.032 + rows * row
    d.rounded_rectangle([m, y, w - m, y + card_h], radius=w * 0.012, fill=FOREST)
    d.rectangle([m, y + card_h * 0.22, m + w * 0.0035, y + card_h * 0.78], fill=GOLD)
    label(d, m + pad, y + pad * 0.72,
          "HARARE ZIMBABWE MISSION REUNION 2026", w * 0.0072, GOLD, 0.28)
    label(d, m + pad, y + pad * 0.72 + h * 0.0175, "COMMITTEE", w * 0.0072,
          CHAMP, 0.42)

    col_w = (w - 2 * m - 2 * pad) / 2
    ty = y + pad + h * 0.040
    for i, (name, role) in enumerate(COMMITTEE):
        cx = m + pad + (i // rows) * (col_w + pad * 0.40)
        ry = ty + (i % rows) * row
        text(d, (cx, ry), name, font(MBOLD, w * 0.0118), CHAMP)
        if role:
            text(d, (cx, ry + h * 0.0125), role, font(MREG, w * 0.0086), MUTED)
    y += card_h + h * 0.030

    f = font(CORM, w * 0.019)
    text(d, (m, y), "Issued by the Harare Zimbabwe Mission Reunion Committee.", f, FOREST)
    y += f.size * 1.55

    # contacts
    label(d, m, y, "MEDIA & COMMITTEE CONTACTS", w * 0.0072, COPPER, 0.30)
    y += h * 0.021
    cell = (w - 2 * m) / 3
    for i, (name, phone) in enumerate(CONTACTS):
        cx = m + cell * i
        text(d, (cx, y), name, font(MBOLD, w * 0.0096), FOREST)
        text(d, (cx, y + h * 0.0115), phone, font(MBOLD, w * 0.0096), COPPER)
    y += h * 0.036

    label(d, w / 2, y, "ENDS", w * 0.0070, COPPER, 0.34, "mt")
    y += h * 0.016

    # footer
    rule(d, m, w - m, y, GOLD, w * 0.0012)
    y += h * 0.016
    label(d, m, y, "COME AND BE TOGETHER AGAIN", w * 0.0070, COPPER, 0.34)
    y += h * 0.019
    f = font(MREG, w * 0.0078)
    text(d, (m, y), "#HZMReunion2026  \u00b7  #ComeAndBeTogetherAgain  \u00b7  "
         "#HarareZimbabweMission", f, FOREST)

    # monogram, bottom right
    mono = h * 0.072
    paste(im, MONO_FOREST, mono, (w - m - mono, h - m - mono))

    assert y + h * 0.020 <= h - m, "notice content overflows"
    assert w - m - mono > m, "monogram outside the page"
    return im.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    page = notice(*A4)
    png = os.path.join(OUT, "thank-you-notice-2480x3508.png")
    page.save(png, "PNG", optimize=True)
    page.save(os.path.join(OUT, "HZM-Reunion-2026-Thank-You-Notice.pdf"), "PDF",
              resolution=300.0)
    page.resize((1240, 1754), Image.LANCZOS).save(
        os.path.join(OUT, "thank-you-notice-1240x1754.png"), "PNG", optimize=True)
    print("wrote", png, page.size)


if __name__ == "__main__":
    main()
