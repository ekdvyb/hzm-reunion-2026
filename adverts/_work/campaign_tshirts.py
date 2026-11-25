#!/usr/bin/env python3
"""Print-ready t-shirt artwork for the HZM Reunion 2026 campaign.

Scenes are defined once as simple primitives and rendered to an SVG master and
a transparent 300-dpi PNG. Layouts borrow their motifs and copy from adverts/.
"""
import base64
import html
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import generate as g

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tshirt-designs"
FONTS = OUT / "fonts"
ARCHIVO = str(FONTS / "ArchivoBlack.ttf")
CORM = str(FONTS / "CormorantGaramond.ttf")
MREG = str(FONTS / "Montserrat.ttf")
MBOLD = str(FONTS / "Montserrat-Bold.ttf")
MONOGRAM_GOLD = str(ROOT / "adverts/campaign/brand/monogram-gold-1600.png")
LOGO_GOLD = str(ROOT / "adverts/campaign/brand/logo-stacked-gold-1600x1150.png")

INK = (7, 22, 15)
FOREST = (13, 43, 31)
GOLD = (229, 171, 62)
CHAMP = (247, 227, 174)
CREAM = (247, 242, 228)
COPPER = (184, 122, 42)

W, H = 3600, 4200
EVENT = g.EVENT

_FAMILY = {ARCHIVO: "Archivo Black", CORM: "Cormorant Garamond",
           MREG: "Montserrat", MBOLD: "Montserrat"}
_FACES = ((ARCHIVO, "Archivo Black", 400), (CORM, "Cormorant Garamond", 400),
          (MREG, "Montserrat", 400), (MBOLD, "Montserrat", 700))


def _mark_box(path, cx, cy, size):
    with Image.open(path) as src:
        h = size * src.height / src.width
    return cx - size / 2, cy - h / 2, size, h


def font(path, size):
    return ImageFont.truetype(path, max(1, int(size)))


def text_width(d, s, f, tracking=0):
    return sum(d.textlength(c, font=f) for c in s) + tracking * max(0, len(s) - 1)


def fit_font(d, s, path, max_width, weight=1.0):
    size = max(1, int(max_width * weight))
    f = font(path, size)
    while text_width(d, s, f) > max_width and size > 1:
        size = max(1, int(size * 0.9))
        f = font(path, size)
    return f


def mark_base64(path):
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")


def _hex(c):
    return "#%02X%02X%02X" % c[:3]


class Scene:
    def __init__(self):
        self.items = []

    def text(self, value, x, y, size, color, path=ARCHIVO, anchor="mm", tracking=0):
        self.items.append(dict(kind="text", text=value, x=x, y=y, size=size,
                               color=color, font=path, anchor=anchor,
                               tracking=tracking))
        return self

    def line(self, x1, y1, x2, y2, color=GOLD, width=6):
        self.items.append(dict(kind="line", x=x1, x1=x1, y1=y1, x2=x2, y2=y2,
                               color=color, width=width))
        return self

    def rect(self, x, y, x2, y2, color=GOLD, width=6, fill=None, radius=0):
        self.items.append(dict(kind="rect", x=x, y=y, x2=x2, y2=y2, color=color,
                               width=width, fill=fill, radius=radius))
        return self

    def circle(self, cx, cy, r, color=GOLD, width=6, fill=None):
        self.items.append(dict(kind="circle", x=cx, cx=cx, cy=cy, r=r, color=color,
                               width=width, fill=fill))
        return self

    def polygon(self, points, color=GOLD, fill=None, width=6):
        self.items.append(dict(kind="polygon", x=points[0][0], points=points,
                               color=color, fill=fill, width=width))
        return self

    def mark(self, cx, cy, size, path=MONOGRAM_GOLD):
        self.items.append(dict(kind="mark", x=cx, cx=cx, cy=cy, size=size, path=path))
        return self


def _draw_text(d, it):
    f = font(it["font"], it["size"])
    s = it["text"]
    if not it["tracking"]:
        d.text((it["x"], it["y"]), s, font=f, fill=it["color"], anchor=it["anchor"])
        return
    total = text_width(d, s, f, it["tracking"])
    x = {"l": it["x"], "m": it["x"] - total / 2, "r": it["x"] - total}[it["anchor"][0]]
    y = it["y"]
    for ch in s:
        d.text((x, y), ch, font=f, fill=it["color"], anchor="l" + it["anchor"][1])
        x += d.textlength(ch, font=f) + it["tracking"]


def render_png(scene, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for it in scene.items:
        k = it["kind"]
        if k == "text":
            _draw_text(d, it)
        elif k == "line":
            d.line([(it["x1"], it["y1"]), (it["x2"], it["y2"])],
                   fill=it["color"], width=it["width"])
        elif k == "rect":
            box = [it["x"], it["y"], it["x2"], it["y2"]]
            if it["radius"]:
                d.rounded_rectangle(box, radius=it["radius"], fill=it["fill"],
                                    outline=it["color"], width=it["width"])
            else:
                d.rectangle(box, fill=it["fill"], outline=it["color"], width=it["width"])
        elif k == "circle":
            box = [it["cx"] - it["r"], it["cy"] - it["r"],
                   it["cx"] + it["r"], it["cy"] + it["r"]]
            d.ellipse(box, fill=it["fill"], outline=it["color"], width=it["width"])
        elif k == "polygon":
            if it["fill"]:
                d.polygon(it["points"], fill=it["fill"])
            else:
                d.line(it["points"] + [it["points"][0]], fill=it["color"],
                       width=it["width"], joint="curve")
        elif k == "mark":
            x, y, w, h = _mark_box(it["path"], it["cx"], it["cy"], it["size"])
            mark = Image.open(it["path"]).convert("RGBA")
            mark = mark.resize((int(w), int(h)), Image.LANCZOS)
            im.alpha_composite(mark, (int(x), int(y)))
            d = ImageDraw.Draw(im)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "PNG", optimize=True, dpi=(300, 300))


def render_svg(scene, path):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" '
           f'xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    used = {it["font"] for it in scene.items if it["kind"] == "text"}
    faces = "".join(
        f'@font-face{{font-family:"{family}";font-weight:{weight};'
        f'src:url(data:font/ttf;base64,{mark_base64(path)}) format("truetype");}}'
        for path, family, weight in _FACES if path in used)
    if faces:
        out.append(f"<style>{faces}</style>")
    for it in scene.items:
        k = it["kind"]
        c = _hex(it["color"]) if "color" in it else None
        if k == "text":
            anchor = {"l": "start", "m": "middle", "r": "end"}[it["anchor"][0]]
            baseline = {"l": "hanging", "m": "central", "t": "hanging"}[it["anchor"][1]]
            weight = 700 if it["font"] == MBOLD else 400
            out.append(f'<text x="{it["x"]}" y="{it["y"]}" fill="{c}" '
                       f'font-family="{_FAMILY[it["font"]]}" font-weight="{weight}" '
                       f'font-size="{it["size"]}" text-anchor="{anchor}" '
                       f'dominant-baseline="{baseline}" '
                       f'letter-spacing="{it["tracking"]}">{html.escape(it["text"])}</text>')
        elif k == "line":
            out.append(f'<line x1="{it["x1"]}" y1="{it["y1"]}" x2="{it["x2"]}" '
                       f'y2="{it["y2"]}" stroke="{c}" stroke-width="{it["width"]}"/>')
        elif k == "rect":
            fill = _hex(it["fill"]) if it["fill"] else "none"
            r = f' rx="{it["radius"]}"' if it["radius"] else ""
            out.append(f'<rect x="{it["x"]}" y="{it["y"]}" width="{it["x2"]-it["x"]}" '
                       f'height="{it["y2"]-it["y"]}" fill="{fill}" stroke="{c}" '
                       f'stroke-width="{it["width"]}"{r}/>')
        elif k == "circle":
            fill = _hex(it["fill"]) if it["fill"] else "none"
            out.append(f'<circle cx="{it["cx"]}" cy="{it["cy"]}" r="{it["r"]}" '
                       f'fill="{fill}" stroke="{c}" stroke-width="{it["width"]}"/>')
        elif k == "polygon":
            fill = _hex(it["fill"]) if it["fill"] else "none"
            pts = " ".join(f"{x},{y}" for x, y in it["points"])
            stroke = "none" if it["fill"] else c
            out.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" '
                       f'stroke-width="{it["width"]}"/>')
        elif k == "mark":
            x, y, w, h = _mark_box(it["path"], it["cx"], it["cy"], it["size"])
            out.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
                       f'xlink:href="data:image/png;base64,'
                       f'{mark_base64(it["path"])}"/>')
    out.append("</svg>")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Path(path).write_text("\n".join(out), encoding="utf-8")


# ------------------------------------------------------------------ layouts
_D = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def _t(s, value, cx, cy, size, color=GOLD, path=ARCHIVO, tracking=0, maxw=3000):
    f = fit_font(_D, value, path, maxw, size / maxw)
    s.text(value, cx, cy, f.size, color, path, "mm", tracking)
    return s


def _rule(s, y, x1=500, x2=3100, color=COPPER, width=6):
    return s.line(x1, y, x2, y, color, width)


def _rays(s, cx, cy, r0, r1, n=48, color=GOLD, width=4):
    for i in range(n):
        a = 2 * math.pi * i / n
        s.line(cx + r0 * math.cos(a), cy + r0 * math.sin(a),
               cx + r1 * math.cos(a), cy + r1 * math.sin(a), color, width)
    return s


def _hills(s, y, amp, color, phase=0.0):
    pts = [(x, y + amp * math.sin(x / 430 + phase))
           for x in range(240, 3361, 120)]
    return s.polygon(pts, color=color, fill=color)


def _ring(s, cx, cy, r, color=GOLD):
    s.circle(cx, cy, r, color, max(8, int(r * 0.04)))
    s.circle(cx, cy, r * 0.9, CHAMP, max(3, int(r * 0.012)))
    _t(s, "HZM", cx, cy - r * 0.06, r * 0.52, color, ARCHIVO, r * 0.01)
    _rule(s, cy + r * 0.32, cx - r * 0.42, cx + r * 0.42, CHAMP, max(4, int(r * 0.02)))
    _t(s, "2026", cx, cy + r * 0.55, r * 0.18, CREAM, MBOLD, r * 0.02, maxw=r * 1.2)
    return s


def _frame(s, inset, color=GOLD):
    s.rect(inset, inset, W - inset, H - inset, color, 10)
    s.rect(inset + 70, inset + 70, W - inset - 70, H - inset - 70, COPPER, 3)
    return s


def _crest(s, side):
    if side == "front":
        s.mark(1800, 1500, 1500, LOGO_GOLD)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 2600, 150, CHAMP, MBOLD, 18)
        _rule(s, 2760)
        _t(s, "REUNION", 1800, 3050, 320, GOLD)
    else:
        _ring(s, 1800, 1500, 430)
        _t(s, "2026", 1800, 2450, 900, GOLD)
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 3100, 120, CHAMP, MREG, 14)
    return s


def _big_date(s, side):
    if side == "front":
        _t(s, "SATURDAY", 1800, 1050, 230, CHAMP, MBOLD, 28)
        _t(s, "5 DECEMBER", 1800, 1900, 420, GOLD)
        _t(s, "2026", 1800, 2800, 1000, GOLD)
        _rule(s, 3400)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 3600, 130, CHAMP, MREG, 12)
    else:
        _t(s, "COME AND BE TOGETHER AGAIN", 1800, 1800, 260, GOLD, CORM, 6)
        _ring(s, 1800, 3000, 380)
    return s


def _sunburst(s, side):
    if side == "front":
        _rays(s, 1800, 1600, 360, 1500, 60, GOLD, 5)
        s.circle(1800, 1600, 330, GOLD, 12, GOLD)
        _t(s, "HZM", 1800, 1600, 210, FOREST)
        _t(s, "REUNION", 1800, 2800, 360, CHAMP)
        _t(s, "2026", 1800, 3250, 240, GOLD, MBOLD, 40)
    else:
        _ring(s, 1800, 1700, 620)
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 2800, 150, CHAMP, MREG, 12)
    return s


def _hills_design(s, side):
    if side == "front":
        _t(s, "HARARE", 1800, 1150, 430, GOLD, CORM, 20)
        _t(s, "REUNION 2026", 1800, 1700, 260, CHAMP, MBOLD, 18)
        _hills(s, 2450, 110, FOREST, 0.5)
        _hills(s, 2700, 130, COPPER, 1.9)
        _hills(s, 3000, 150, GOLD, 3.1)
        _rule(s, 3400, 500, 3100, CHAMP, 8)
    else:
        _t(s, "THE TEMPLE", 1800, 1500, 330, GOLD, CORM, 16)
        _t(s, "KINGFISHER PARK", 1800, 2100, 300, CHAMP, CORM, 16)
        _t(s, "HARARE", 1800, 2650, 180, GOLD, MBOLD, 30)
        _rule(s, 2950)
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 3250, 130, CHAMP, MREG, 12)
    return s


def _monogram(s, side):
    if side == "front":
        _ring(s, 1800, 1900, 940)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 3300, 160, CHAMP, MREG, 16)
        _t(s, "REUNION", 1800, 3650, 150, GOLD, MBOLD, 24)
    else:
        _ring(s, 1800, 1200, 230)
        _t(s, "REUNION", 1800, 2600, 460, GOLD)
        _t(s, "2026", 1800, 3150, 280, CHAMP, MBOLD, 36)
    return s


def _comrade(s, side):
    if side == "front":
        for i, word in enumerate(("CALLING", "EVERY", "COMRADE")):
            _t(s, word, 1800, 1250 + i * 620, 470, GOLD if i % 2 == 0 else CHAMP,
               ARCHIVO, 10)
        _rule(s, 3350)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 3650, 130, CHAMP, MREG, 14)
    else:
        _t(s, "COME AND BE TOGETHER AGAIN", 1800, 1800, 250, GOLD, CORM, 8)
        _t(s, "#ComeAndBeTogetherAgain", 1800, 2900, 110, CHAMP, MREG, 6)
    return s


def _tagline(s, side):
    if side == "front":
        _t(s, "COME AND BE", 1800, 1300, 330, CHAMP, CORM, 16)
        _t(s, "TOGETHER", 1800, 2100, 520, GOLD)
        _t(s, "AGAIN", 1800, 2800, 330, CHAMP, CORM, 16)
        _rule(s, 3200)
        _t(s, "2026", 1800, 3600, 260, GOLD, MBOLD, 32)
    else:
        s.mark(1800, 1600, 1400, LOGO_GOLD)
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 3000, 150, CHAMP, MREG, 12)
    return s


def _travel(s, side):
    if side == "front":
        s.circle(1800, 1100, 120, GOLD, 12, GOLD)
        s.line(1800, 1220, 1800, 2700, CHAMP, 10)
        s.circle(1800, 2820, 120, GOLD, 12, GOLD)
        _t(s, "THE TEMPLE", 1800, 700, 250, GOLD, CORM, 14)
        _t(s, "KINGFISHER PARK", 1800, 3250, 260, GOLD, CORM, 14)
        _t(s, "HARARE", 1800, 3650, 120, CHAMP, MREG, 20)
    else:
        _t(s, "TRAVEL TOGETHER", 1800, 1600, 300, GOLD, CORM, 12)
        _rule(s, 2100)
        _t(s, "THE TEMPLE", 1800, 2550, 180, CHAMP, MBOLD, 20)
        _t(s, "KINGFISHER PARK", 1800, 2950, 180, CHAMP, MBOLD, 20)
    return s


def _gold_frame(s, side):
    _frame(s, 260)
    if side == "front":
        s.mark(1800, 1600, 1300, LOGO_GOLD)
        _rule(s, 2850, 620, 2980)
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 3200, 150, CHAMP, MREG, 12)
    else:
        _ring(s, 1800, 1600, 600)
        _t(s, "REUNION", 1800, 2800, 350, GOLD)
        _t(s, "2026", 1800, 3250, 200, CHAMP, MBOLD, 30)
    return s


def _save_date(s, side):
    if side == "front":
        _t(s, "SATURDAY", 1800, 1000, 220, CHAMP, MBOLD, 28)
        _t(s, "5 DECEMBER", 1800, 1800, 400, GOLD)
        _t(s, "2026", 1800, 2750, 940, GOLD)
        _rule(s, 3450)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 3750, 120, CHAMP, MREG, 12)
    else:
        _t(s, "REUNION", 1800, 1500, 380, GOLD)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 2150, 170, CHAMP, MREG, 14)
        _ring(s, 1800, 3150, 380)
    return s


def _family(s, side):
    if side == "front":
        for cx, r in ((1250, 260), (1800, 340), (2350, 260)):
            s.circle(cx, 1700, r, GOLD, 14)
            s.circle(cx, 1700 - r * 0.35, r * 0.22, CHAMP, 6, CHAMP)
        _t(s, "FAMILIES", 1800, 2500, 330, GOLD, CORM, 18)
        _t(s, "KIDS", 1800, 3000, 220, CHAMP, MBOLD, 28)
        _rule(s, 3350)
        _t(s, "REUNION 2026", 1800, 3650, 150, GOLD, MREG, 14)
    else:
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 1700, 200, GOLD, MBOLD, 16)
        _t(s, "KINGFISHER PARK", 1800, 2400, 250, CHAMP, CORM, 16)
        _t(s, "HARARE", 1800, 3000, 160, GOLD, MREG, 24)
    return s


def _mixtape(s, side):
    if side == "front":
        s.rect(520, 1050, 3080, 2950, GOLD, 14, radius=120)
        for cx in (1150, 2450):
            s.circle(cx, 1900, 330, CHAMP, 12)
            s.circle(cx, 1900, 110, GOLD, 10)
        s.rect(900, 2450, 2700, 2700, COPPER, 6)
        _t(s, "HZM", 1800, 2570, 160, CHAMP, ARCHIVO, 20)
        _t(s, "REUNION 2026", 1800, 3350, 260, GOLD, MBOLD, 18)
    else:
        _t(s, "COME AND BE TOGETHER AGAIN", 1800, 1750, 250, GOLD, CORM, 8)
        _t(s, "#HZMReunion2026", 1800, 2800, 120, CHAMP, MREG, 6)
    return s


def _sunrise(s, side):
    if side == "front":
        for r in (700, 1100, 1500, 1900):
            s.circle(1800, 3500, r, GOLD, 8)
        s.circle(1800, 3500, 340, GOLD, 0, GOLD)
        _t(s, "2026", 1800, 1600, 520, CREAM)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 2500, 150, CHAMP, MREG, 14)
    else:
        _ring(s, 1800, 1600, 520)
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 2700, 150, CHAMP, MREG, 12)
        _t(s, "#HZMReunion2026", 1800, 3200, 110, GOLD, MREG, 6)
    return s


def _lattice(s, side):
    if side == "front":
        for row in range(3):
            for col in range(3):
                cx, cy = 900 + col * 900, 1150 + row * 950
                s.circle(cx, cy, 210, GOLD if (row + col) % 2 == 0 else COPPER, 12)
                _t(s, "HZM", cx, cy, 100, CHAMP, ARCHIVO, 10, maxw=300)
        _t(s, "2026", 1800, 3900, 180, GOLD, MBOLD, 30)
    else:
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 1500, 200, CHAMP, MREG, 14)
        _t(s, "REUNION", 1800, 2300, 420, GOLD)
        _t(s, "2026", 1800, 2950, 260, CHAMP, MBOLD, 30)
    return s


def _minimal(s, side):
    if side == "front":
        s.mark(1800, 1300, 700, LOGO_GOLD)
    else:
        _t(s, "REUNION", 1800, 1700, 480, GOLD)
        _t(s, "HARARE ZIMBABWE MISSION", 1800, 2450, 200, CHAMP, MREG, 14)
        _rule(s, 2800)
        _t(s, "2026", 1800, 3250, 340, GOLD, MBOLD, 36)
    return s


def _itinerary(s, side):
    if side == "front":
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 950, 170, CHAMP, MREG, 14)
        _rule(s, 1200)
        for i, (a, b) in enumerate((("THE TEMPLE", "10:00 AM"),
                                    ("KINGFISHER PARK", "HARARE"))):
            _t(s, a, 1800, 1700 + i * 900, 300, GOLD, CORM, 14)
            _t(s, b, 1800, 2100 + i * 900, 170, CHAMP, MBOLD, 18)
        _rule(s, 3600)
    else:
        s.mark(1800, 1500, 1200, LOGO_GOLD)
        _t(s, "SATURDAY 5 DECEMBER 2026", 1800, 3050, 150, CHAMP, MREG, 12)
        _t(s, "#HarareZimbabweMission", 1800, 3500, 100, GOLD, MREG, 6)
    return s


DESIGNS = (
    dict(id=1, name="crest", advert="02-feed-classic-square"),
    dict(id=2, name="big-date", advert="10-feed-big-date"),
    dict(id=3, name="sunburst", advert="01-feed-hero-sunburst"),
    dict(id=4, name="hills", advert="06-feed-hills"),
    dict(id=5, name="monogram", advert="20-profile"),
    dict(id=6, name="comrade", advert="11-feed-quote"),
    dict(id=7, name="tagline", advert="05-feed-typographic"),
    dict(id=8, name="temple-park", advert="07-feed-travel"),
    dict(id=9, name="gold-frame", advert="04-feed-gold-frame"),
    dict(id=10, name="save-the-date", advert="03-feed-save-the-date"),
    dict(id=11, name="family", advert="08-feed-kids"),
    dict(id=12, name="mixtape", advert="campaign/digital/mixtape-cover"),
    dict(id=13, name="sunrise", advert="campaign/video/04-sunrise-loop"),
    dict(id=14, name="lattice", advert="campaign/brand/monogram-gold"),
    dict(id=15, name="minimal-chest", advert="20-profile"),
    dict(id=16, name="itinerary", advert="12-feed-venue + 14-story-details"),
)

_BUILDERS = {1: _crest, 2: _big_date, 3: _sunburst, 4: _hills_design,
             5: _monogram, 6: _comrade, 7: _tagline, 8: _travel,
             9: _gold_frame, 10: _save_date, 11: _family, 12: _mixtape,
             13: _sunrise, 14: _lattice, 15: _minimal, 16: _itinerary}


def build_scene(design_id, side):
    if side not in ("front", "back"):
        raise ValueError("side must be front or back")
    return _BUILDERS[design_id](Scene(), side)


def _contact_sheet():
    cw, ch, label = 460, 537, 46
    pad = 20
    sheet = Image.new("RGB", (4 * (cw + pad) + pad, 8 * (ch + label + pad) + pad),
                      INK)
    d = ImageDraw.Draw(sheet)
    f = font(MREG, 26)
    for i, design in enumerate(DESIGNS):
        bg = CREAM if i % 2 == 0 else FOREST
        ink = FOREST if i % 2 == 0 else CREAM
        for j, side in enumerate(("front", "back")):
            col, row = i % 4, (i // 4) * 2 + j
            x = pad + col * (cw + pad)
            y = pad + row * (ch + label + pad)
            cell = Image.new("RGBA", (cw, ch), bg + (255,))
            stem = f"{design['id']:02d}-{design['name']}-{side}"
            art = Image.open(OUT / "print-png" / (stem + ".png")).convert("RGBA")
            art.thumbnail((cw - 30, ch - 30), Image.LANCZOS)
            cell.alpha_composite(art, ((cw - art.width) // 2, (ch - art.height) // 2))
            sheet.paste(cell.convert("RGB"), (x, y))
            d.text((x + 6, y + ch + 8), f"{stem}  ·  {design['advert']}",
                   font=f, fill=ink)
    sheet.save(OUT / "00-contact-sheet.png", "PNG", optimize=True, dpi=(150, 150))


def main():
    (OUT / "svg").mkdir(parents=True, exist_ok=True)
    (OUT / "print-png").mkdir(parents=True, exist_ok=True)
    for design in DESIGNS:
        for side in ("front", "back"):
            stem = f"{design['id']:02d}-{design['name']}-{side}"
            scene = build_scene(design["id"], side)
            render_png(scene, str(OUT / "print-png" / (stem + ".png")))
            render_svg(scene, str(OUT / "svg" / (stem + ".svg")))
            print("wrote", stem)
    _contact_sheet()
    print("wrote 00-contact-sheet.png")
