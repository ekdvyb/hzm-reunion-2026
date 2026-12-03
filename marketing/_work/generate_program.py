#!/usr/bin/env python3
"""Generate the HZM Reunion 2026 programme poster (A3) and brochure (A4, 4 pages).

Everything is drawn at final 300 dpi size. The layout is a single vertical
cursor per page, so blocks cannot overlap; each page asserts it stayed inside
the trim margin.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # repo root
FONTS = os.path.join(ROOT, "tshirt-designs", "fonts")
OUT = os.path.join(ROOT, "marketing", "campaign", "print")

ARCHIVO = os.path.join(FONTS, "ArchivoBlack.ttf")
CORM = os.path.join(FONTS, "CormorantGaramond.ttf")
MREG = os.path.join(FONTS, "Montserrat.ttf")
MBOLD = os.path.join(FONTS, "Montserrat-Bold.ttf")

INK = (7, 22, 15)
FOREST = (13, 43, 31)
EMERALD = (22, 64, 44)
GOLD = (229, 171, 62)
PALE = (216, 181, 90)
CHAMP = (247, 227, 174)
COPPER = (184, 122, 42)
CREAM = (247, 242, 228)
WHITE = (255, 255, 255)
MUTED = (196, 205, 196)

EVENT = {
    "date": "SATURDAY 5 DECEMBER 2026",
    "route": "MARONDERA  \u00b7  THE TEMPLE  \u00b7  KINGFISHER PARK",
    "contacts": [
        ("Samantha Chauya", "0779 227 983"),
        ("Griffiths Mukwaira", "0776 451 344"),
        ("Elvis Kwaramba", "0772 527 284"),
    ],
}

# (time, title, detail, optional)
PROGRAMME = [
    ("09:00\u201310:00", "Chikonoganda's memorial service",
     "Marondera \u00b7 for those willing to go", True),
    ("10:00\u201311:00", "Travel to The Temple",
     "From Marondera, if you attended the memorial", False),
    ("11:00", "Temple meet-up", "Everyone gathers at The Temple", False),
    ("11:15", "Temple photos", "Freelance: take your own memories", False),
    ("11:40", "Group photo", "All comrades, together", False),
    ("11:45", "Kneel in prayer", "One minute each", False),
    ("12:15", "Depart for Kingfisher Park",
     "Group ride together, if you are willing", False),
    ("13:00", "Sharing: introductions & testimonies",
     "For those comfortable introducing their family", False),
    ("14:00", "Braai & mingling",
     "Bring your own food, or buy a braai pack", False),
    ("15:00", "Games",
     "Our games are free; Kingfisher's games are optional and paid by you", False),
    ("16:45", "Closing prayer", "Give thanks together", False),
    ("17:00", "Finish", "Travel home safely", False),
]


# ---------------------------------------------------------------- helpers
def font(path, size):
    return ImageFont.truetype(path, max(1, int(size)))


def vgrad(w, h, stops):
    strip = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                k = (t - p0) / max(1e-6, p1 - p0)
                strip.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
                break
        else:
            strip.putpixel((0, y), stops[-1][1])
    return strip.resize((w, h))


def glow(im, cx, cy, r, color=GOLD, alpha=34, steps=28):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(steps, 0, -1):
        k = i / steps
        rr = r * k
        a = int(alpha * (1 - k) ** 1.7) + 1
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  fill=(color[0], color[1], color[2], a))
    im.alpha_composite(ov)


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


def fit(d, s, path, max_w, start, tracking_em=0.0, floor=10):
    size = start
    while size > floor:
        f = font(path, size)
        if tw(d, s, f, tracking_em * size) <= max_w:
            return f
        size -= max(1, size // 70)
    return font(path, floor)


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


def para(d, s, f, fill, x, y, max_w, leading=1.3, anchor="lt"):
    lines = wrap(d, s, f, max_w)
    for line in lines:
        d.text((x, y), line, font=f, fill=fill, anchor=anchor)
        y += f.size * leading
    return y


def rule(d, x0, x1, y, color, w):
    d.line([(x0, y), (x1, y)], fill=color, width=max(1, int(w)))


def label(d, x, y, s, size, color=GOLD, track=0.30, anchor="lt"):
    f = font(MBOLD, size)
    text(d, (x, y), s, f, color, anchor=anchor, tracking=f.size * track)


def footer(im, d, w, h, y):
    rule(d, w * 0.08, w * 0.92, y, (216, 181, 90, 120), w * 0.0012)
    label(d, w / 2, y + h * 0.018, "COME AND BE TOGETHER AGAIN", w * 0.011,
          PALE, 0.32, "mt")
    f = font(MREG, w * 0.010)
    text(d, (w / 2, y + h * 0.046), "#HZMReunion2026  \u00b7  Harare Zimbabwe Mission",
         f, CREAM, anchor="mt")


# ---------------------------------------------------------------- poster
def poster(w, h):
    im = vgrad(w, h, [(0, (10, 30, 21)), (0.35, FOREST), (0.72, (10, 30, 21)),
                      (1, INK)]).convert("RGBA")
    glow(im, w * 0.5, h * 0.20, w * 0.55, alpha=30)
    d = ImageDraw.Draw(im)
    m = w * 0.075
    y = h * 0.042

    label(d, w / 2, y, "HARARE ZIMBABWE MISSION", w * 0.0115, GOLD, 0.34, "mt")
    y += w * 0.020

    f = font(CORM, w * 0.105)
    text(d, (w / 2, y), "REUNION", f, CHAMP, anchor="mt", tracking=f.size * 0.01)
    y += f.size * 0.92

    f = font(ARCHIVO, w * 0.026)
    text(d, (w / 2, y), "2026", f, CREAM, anchor="mt", tracking=f.size * 0.55)
    y += f.size * 1.5

    rule(d, w * 0.32, w * 0.68, y, PALE, w * 0.0016)
    y += h * 0.024

    f = font(ARCHIVO, w * 0.050)
    text(d, (w / 2, y), "THE PROGRAMME", f, WHITE, anchor="mt", tracking=f.size * 0.02)
    y += f.size * 1.18

    f = font(MBOLD, w * 0.0165)
    text(d, (w / 2, y), EVENT["date"], f, GOLD, anchor="mt", tracking=f.size * 0.10)
    y += f.size * 1.5

    f = font(MBOLD, w * 0.0115)
    text(d, (w / 2, y), EVENT["route"], f, MUTED, anchor="mt", tracking=f.size * 0.16)
    y += f.size * 2.0

    # timeline
    row = h * 0.0405
    line_x = m + w * 0.155
    text_x = line_x + w * 0.028
    top = y
    d.line([(line_x, top + row * 0.35), (line_x, top + row * 11.35)],
           fill=(216, 181, 90, 110), width=max(1, int(w * 0.0011)))

    for i, (time, title, detail, optional) in enumerate(PROGRAMME):
        ry = top + i * row
        ft = font(MBOLD, w * 0.0155)
        text(d, (line_x - w * 0.022, ry + row * 0.16), time, ft,
             CHAMP if optional else PALE, anchor="rt", tracking=ft.size * 0.02)
        d.ellipse([line_x - w * 0.0055, ry + row * 0.16,
                   line_x + w * 0.0055, ry + row * 0.16 + w * 0.011],
                  fill=GOLD if optional else PALE)
        fh = font(MBOLD, w * 0.0175)
        text(d, (text_x, ry + row * 0.08), title, fh,
             GOLD if optional else WHITE, tracking=fh.size * 0.015)
        fb = font(MREG, w * 0.0115)
        text(d, (text_x, ry + row * 0.52), detail, fb, MUTED)
        if optional:
            pill_w = w * 0.066
            px = w - m - pill_w
            d.rounded_rectangle([px, ry + row * 0.06, px + pill_w, ry + row * 0.30],
                                radius=w * 0.008, outline=GOLD, width=max(1, int(w * 0.0012)))
            label(d, px + pill_w / 2, ry + row * 0.12, "OPTIONAL", w * 0.0072, GOLD, 0.20, "mt")

    y += row * len(PROGRAMME) + h * 0.012

    # payment block
    py = y
    ph = h * 0.105
    d.rounded_rectangle([m, py, w - m, py + ph], radius=w * 0.012, fill=GOLD)
    pad = w * 0.022
    label(d, m + pad, py + h * 0.010, "ENTRANCE & PAYMENT", w * 0.0135, FOREST, 0.22)
    f = font(MBOLD, w * 0.0155)
    text(d, (m + pad, py + h * 0.031), "US$5 per adult  \u00b7  US$4 per child",
         f, FOREST, tracking=f.size * 0.02)
    f = font(MBOLD, w * 0.0115)
    text(d, (m + pad, py + h * 0.052),
         "Pay by EcoCash to President Bomba, Chief Treasurer.", f, FOREST)
    f = font(MREG, w * 0.0098)
    text(d, (m + pad, py + h * 0.069),
         "Send proof of payment to any committee contact.  "
         "Transport US$2 \u00b7 Braai pack US$5\u201310 \u00b7 Drinks US$2", f, FOREST)
    f = font(CORM, w * 0.0145)
    text(d, (m + pad, py + h * 0.088),
         "Financial commitment goes a long way into making this happen.", f,
         (70, 45, 8))
    y = py + ph + h * 0.018

    # contacts
    label(d, w / 2, y, "COMMITTEE CONTACTS \u00b7 RSVP & PROOF OF PAYMENT",
          w * 0.0095, PALE, 0.30, "mt")
    y += w * 0.018
    f = font(MBOLD, w * 0.0105)
    cell = w * 0.28
    x0 = (w - cell * 3) / 2
    for i, (name, phone) in enumerate(EVENT["contacts"]):
        cx = x0 + cell * (i + 0.5)
        text(d, (cx, y), name, f, WHITE, anchor="mt")
        text(d, (cx, y + f.size * 1.55), phone, font(MREG, w * 0.0105),
             GOLD, anchor="mt")
    y += f.size * 2.9

    footer(im, d, w, h, y)
    y += h * 0.065
    assert y <= h - h * 0.02, "poster content overflows"
    return im.convert("RGB")


# ---------------------------------------------------------------- brochure
A4 = (2480, 3508)


def cover(w, h):
    im = vgrad(w, h, [(0, (10, 30, 21)), (0.45, FOREST), (1, INK)]).convert("RGBA")
    glow(im, w * 0.5, h * 0.32, w * 0.70, alpha=32)
    d = ImageDraw.Draw(im)
    m = w * 0.08
    d.rectangle([m, m, w - m, h - m], outline=(229, 171, 62, 200),
                width=max(2, int(w * 0.003)))
    d.rectangle([m * 1.04, m * 1.04, w - m * 1.04, h - m * 1.04],
                outline=(247, 227, 174, 70), width=max(1, int(w * 0.0012)))

    y = h * 0.10
    # monogram sun
    cx, cy, r = w / 2, y + w * 0.075, w * 0.075
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=max(2, int(w * 0.003)))
    d.ellipse([cx - r * 0.30, cy - r * 0.30, cx + r * 0.30, cy + r * 0.30], fill=GOLD)
    y += w * 0.20

    label(d, w / 2, y, "HARARE ZIMBABWE MISSION", w * 0.012, GOLD, 0.34, "mt")
    y += w * 0.030

    f = font(CORM, w * 0.155)
    text(d, (w / 2, y), "REUNION", f, CHAMP, anchor="mt", tracking=f.size * 0.01)
    y += f.size * 0.92
    f = font(ARCHIVO, w * 0.040)
    text(d, (w / 2, y), "2026", f, CREAM, anchor="mt", tracking=f.size * 0.55)
    y += f.size * 1.5

    rule(d, w * 0.30, w * 0.70, y, PALE, w * 0.0018)
    y += h * 0.030

    f = font(ARCHIVO, w * 0.058)
    text(d, (w / 2, y), "THE PROGRAMME", f, WHITE, anchor="mt", tracking=f.size * 0.02)
    y += f.size * 1.25

    f = font(MBOLD, w * 0.020)
    text(d, (w / 2, y), EVENT["date"], f, GOLD, anchor="mt", tracking=f.size * 0.10)
    y += f.size * 1.6
    f = font(MBOLD, w * 0.0135)
    text(d, (w / 2, y), EVENT["route"], f, MUTED, anchor="mt", tracking=f.size * 0.16)
    y += f.size * 2.2

    # payment strip
    py = h * 0.735
    d.rounded_rectangle([m, py, w - m, py + h * 0.115], radius=w * 0.014, fill=GOLD)
    label(d, w / 2, py + h * 0.014, "ENTRANCE", w * 0.0135, FOREST, 0.30, "mt")
    f = font(MBOLD, w * 0.021)
    text(d, (w / 2, py + h * 0.033), "US$5 per adult  \u00b7  US$4 per child",
         f, FOREST, anchor="mt", tracking=f.size * 0.02)
    f = font(MBOLD, w * 0.0145)
    text(d, (w / 2, py + h * 0.062),
         "Pay by EcoCash to President Bomba, Chief Treasurer.", f, FOREST, anchor="mt")
    f = font(MREG, w * 0.012)
    text(d, (w / 2, py + h * 0.080),
         "Send proof of payment to any committee contact.", f, FOREST, anchor="mt")
    f = font(CORM, w * 0.016)
    text(d, (w / 2, py + h * 0.097),
         "Financial commitment goes a long way into making this happen.", f,
         (70, 45, 8), anchor="mt")

    y = h * 0.885
    f = font(MBOLD, w * 0.013)
    text(d, (w / 2, y), "COME AND BE TOGETHER AGAIN", f, PALE, anchor="mt",
         tracking=f.size * 0.28)
    y += f.size * 2.0
    f = font(MREG, w * 0.0115)
    text(d, (w / 2, y), "Samantha 0779 227 983  \u00b7  Griffiths 0776 451 344  \u00b7  "
         "Elvis 0772 527 284", f, CREAM, anchor="mt")
    assert y <= h - m, "cover overflows"
    return im.convert("RGB")


def programme_page(w, h):
    im = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(im)
    m = w * 0.08
    y = h * 0.055

    label(d, m, y, "THE PROGRAMME", w * 0.012, GOLD, 0.34)
    y += w * 0.026
    f = font(CORM, w * 0.050)
    text(d, (m, y), "Saturday 5 December 2026", f, CREAM)
    y += f.size * 1.20
    rule(d, m, w - m, y, (216, 181, 90, 120), w * 0.0012)
    y += h * 0.018

    row = h * 0.0575
    line_x = m + w * 0.145
    text_x = line_x + w * 0.030
    d.line([(line_x, y + row * 0.30), (line_x, y + row * 11.30)],
           fill=(216, 181, 90, 100), width=max(1, int(w * 0.0012)))

    for i, (time, title, detail, optional) in enumerate(PROGRAMME):
        ry = y + i * row
        ft = font(MBOLD, w * 0.0165)
        text(d, (line_x - w * 0.020, ry + row * 0.12), time, ft,
             CHAMP if optional else PALE, anchor="rt", tracking=ft.size * 0.02)
        d.ellipse([line_x - w * 0.0050, ry + row * 0.12,
                   line_x + w * 0.0050, ry + row * 0.12 + w * 0.010],
                  fill=GOLD if optional else PALE)
        fh = font(MBOLD, w * 0.0185)
        text(d, (text_x, ry + row * 0.06), title, fh,
             GOLD if optional else WHITE, tracking=fh.size * 0.012)
        fb = font(MREG, w * 0.0122)
        text(d, (text_x, ry + row * 0.46), detail, fb, MUTED)
        if optional:
            pill_w = w * 0.060
            px = w - m - pill_w
            d.rounded_rectangle([px, ry + row * 0.05, px + pill_w, ry + row * 0.27],
                                radius=w * 0.007, outline=GOLD, width=max(1, int(w * 0.0012)))
            label(d, px + pill_w / 2, ry + row * 0.105, "OPTIONAL", w * 0.0065, GOLD,
                  0.18, "mt")

    y += row * len(PROGRAMME) + h * 0.012
    rule(d, m, w - m, y, (216, 181, 90, 110), w * 0.0012)
    y += h * 0.014
    f = font(CORM, w * 0.016)
    text(d, (w / 2, y),
         "Times may shift slightly on the day. The committee will keep everyone together.",
         f, MUTED, anchor="mt")
    y += f.size * 1.9
    footer(im, d, w, h, y)
    assert y + h * 0.07 <= h - m, "programme page overflows"
    return im


def fees_page(w, h):
    im = vgrad(w, h, [(0, INK), (0.5, FOREST), (1, INK)])
    d = ImageDraw.Draw(im)
    m = w * 0.08
    y = h * 0.055

    label(d, m, y, "ENTRANCE, TRAVEL & INFO", w * 0.012, GOLD, 0.30)
    y += w * 0.028
    f = font(CORM, w * 0.048)
    text(d, (m, y), "Everything you need for the day.", f, CREAM)
    y += f.size * 1.25
    rule(d, m, w - m, y, (216, 181, 90, 120), w * 0.0012)
    y += h * 0.020

    # fee table
    label(d, m, y, "FEE STRUCTURE", w * 0.010, PALE, 0.30)
    y += w * 0.020
    fees = [
        ("Adult entrance", "US$5"),
        ("Kids entrance", "US$4"),
        ("Braai pack (optional)", "US$5\u201310"),
        ("Drinks", "US$2"),
        ("Local transport", "US$2"),
        ("Total (adult, approx.)", "US$20"),
    ]
    for i, (name, amount) in enumerate(fees):
        ry = y + i * h * 0.045
        total = i == len(fees) - 1
        if total:
            d.rounded_rectangle([m, ry - h * 0.004, w - m, ry + h * 0.038],
                                radius=w * 0.008, fill=GOLD)
        fb = font(MBOLD if total else MREG, w * 0.0135)
        fa = font(MBOLD, w * 0.0145)
        text(d, (m + w * 0.012, ry + h * 0.012), name, fb,
             FOREST if total else CREAM)
        text(d, (w - m - w * 0.012, ry + h * 0.012), amount, fa,
             FOREST if total else GOLD, anchor="rt")
        if i < len(fees) - 1:
            rule(d, m, w - m, ry + h * 0.040, (216, 181, 90, 60), 1)
    y += h * 0.045 * len(fees) + h * 0.018

    # payment
    ph = h * 0.180
    d.rounded_rectangle([m, y, w - m, y + ph], radius=w * 0.012,
                        outline=GOLD, width=max(2, int(w * 0.0025)))
    label(d, m + w * 0.022, y + h * 0.016, "HOW TO PAY", w * 0.011, GOLD, 0.30)
    f = font(MBOLD, w * 0.0165)
    text(d, (m + w * 0.022, y + h * 0.038), "EcoCash to President Bomba, Chief Treasurer.",
         f, WHITE)
    f = font(MREG, w * 0.0125)
    y2 = para(d, "Send proof of payment to any committee contact so your place is counted.",
              f, CREAM, m + w * 0.022, y + h * 0.062, w - 2 * m - w * 0.044)
    f = font(CORM, w * 0.017)
    text(d, (m + w * 0.022, y2 + h * 0.006),
         "Financial commitment goes a long way into making this happen.", f, CHAMP)
    y += ph + h * 0.020

    # travel + notes
    label(d, m, y, "TRAVEL TOGETHER", w * 0.010, PALE, 0.30)
    y += w * 0.018
    f = font(MREG, w * 0.0125)
    y = para(d, "Group ride from The Temple at 12:15 PM to Kingfisher Park. "
                "US$2 per person, paid early. Tell the committee you are in.",
             f, CREAM, m, y, w - 2 * m)
    y += h * 0.014

    label(d, m, y, "GOOD TO KNOW", w * 0.010, PALE, 0.30)
    y += w * 0.018
    notes = [
        "Food & braai: bring your own food, or buy a braai pack on the day.",
        "Games: our games are free for all. Kingfisher's games are optional and paid by you.",
        "Kids special: a mascot and a jumping castle. Kids entrance is US$4.",
        "Families: spouses and children are welcome. Entrance, refreshments and transport are per person.",
        "Accommodation: ask the committee for affordable bed-and-breakfast options.",
        "Temple worship: 30 November \u2013 4 December, at your own convenience, open to all.",
    ]
    for note in notes:
        f = font(MREG, w * 0.0118)
        d.ellipse([m, y + w * 0.004, m + w * 0.006, y + w * 0.010], fill=GOLD)
        y = para(d, note, f, CREAM, m + w * 0.018, y, w - 2 * m - w * 0.018,
                 leading=1.35)
        y += h * 0.004

    y += h * 0.010
    footer(im, d, w, h, y)
    assert y + h * 0.07 <= h - m, "fees page overflows"
    return im


def plan_page(w, h):
    im = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(im)
    m = w * 0.08
    y = h * 0.055

    label(d, m, y, "PLAN YOUR DAY", w * 0.012, GOLD, 0.30)
    y += w * 0.028
    f = font(CORM, w * 0.048)
    text(d, (m, y), "Three places. One family.", f, CREAM)
    y += f.size * 1.25
    rule(d, m, w - m, y, (216, 181, 90, 120), w * 0.0012)
    y += h * 0.020

    stops = [
        ("01", "MARONDERA", "Chikonoganda's memorial service",
         "9:00\u201310:00 AM \u00b7 for those willing to go"),
        ("02", "THE TEMPLE", "Meet-up, photos and prayer",
         "11:00 AM \u00b7 Harare"),
        ("03", "KINGFISHER PARK", "Sharing, braai, games and closing",
         "Golden Stairs Rd (Mazowe Rd), just before Gateway School"),
    ]
    for num, name, what, when in stops:
        box_h = h * 0.095
        d.rounded_rectangle([m, y, w - m, y + box_h], radius=w * 0.010,
                            fill=(19, 55, 39), outline=(42, 92, 67),
                            width=max(1, int(w * 0.0012)))
        f = font(ARCHIVO, w * 0.030)
        text(d, (m + w * 0.020, y + box_h / 2), num, f, GOLD, anchor="lm")
        f = font(MBOLD, w * 0.0155)
        text(d, (m + w * 0.060, y + box_h * 0.24), name, f, WHITE,
             tracking=f.size * 0.06)
        f = font(MREG, w * 0.0125)
        text(d, (m + w * 0.060, y + box_h * 0.48), what, f, CREAM)
        f = font(MBOLD, w * 0.0110)
        text(d, (m + w * 0.060, y + box_h * 0.70), when, f, PALE)
        y += box_h + h * 0.014

    y += h * 0.006
    label(d, m, y, "WHAT TO BRING", w * 0.010, PALE, 0.30)
    y += w * 0.018
    f = font(MREG, w * 0.0122)
    y = para(d, "Your family, photographs, comfortable shoes, and food for the braai if you "
                "prefer your own. Cash for entrance, drinks, games and the braai pack.",
             f, CREAM, m, y, w - 2 * m)
    y += h * 0.016

    label(d, m, y, "RSVP & PROOF OF PAYMENT", w * 0.010, PALE, 0.30)
    y += w * 0.020
    for name, phone in EVENT["contacts"]:
        f = font(MBOLD, w * 0.0135)
        text(d, (m, y), name, f, WHITE)
        text(d, (w - m, y), phone, f, GOLD, anchor="rt")
        y += f.size * 1.55

    y += h * 0.010
    d.rounded_rectangle([m, y, w - m, y + h * 0.075], radius=w * 0.010,
                        fill=GOLD)
    f = font(MBOLD, w * 0.0125)
    text(d, (w / 2, y + h * 0.016), "SCAN, SHARE, AND BRING A COMRADE",
         f, FOREST, anchor="mt", tracking=f.size * 0.16)
    f = font(CORM, w * 0.016)
    text(d, (w / 2, y + h * 0.040),
         "Every share brings someone home.  #HZMReunion2026", f, FOREST, anchor="mt")
    y += h * 0.075 + h * 0.014

    footer(im, d, w, h, y)
    assert y + h * 0.07 <= h - m, "plan page overflows"
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    W, H = 3508, 4961  # A3 portrait at 300 dpi
    p = poster(W, H)
    png = os.path.join(OUT, "program-poster-a3-3508x4961.png")
    p.save(png, "PNG", optimize=True)
    p.save(os.path.join(OUT, "HZM-Reunion-2026-Programme-Poster-A3.pdf"), "PDF",
           resolution=300.0)
    print("wrote", png, p.size)

    pages = [cover(*A4), programme_page(*A4), fees_page(*A4), plan_page(*A4)]
    for i, page in enumerate(pages, 1):
        page.save(os.path.join(OUT, f"program-brochure-p{i}-a4-2480x3508.png"),
                  "PNG", optimize=True)
    pages[0].save(os.path.join(OUT, "HZM-Reunion-2026-Programme-Brochure-A4.pdf"),
                  "PDF", resolution=300.0, save_all=True, append_images=pages[1:])
    print("wrote brochure,", len(pages), "pages", A4)


if __name__ == "__main__":
    main()
