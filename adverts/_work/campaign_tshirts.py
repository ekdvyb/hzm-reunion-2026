#!/usr/bin/env python3
"""Print-ready t-shirt artwork for the HZM Reunion 2026 campaign.

Scenes are defined once as simple primitives and rendered to an SVG master and
a transparent 300-dpi PNG. Layouts borrow their motifs and copy from adverts/.
"""
import base64
import html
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
            size = it["size"]
            mark = Image.open(it["path"]).convert("RGBA")
            mark = mark.resize((int(size), int(size * mark.height / mark.width)),
                               Image.LANCZOS)
            im.alpha_composite(mark, (int(it["cx"] - mark.width / 2),
                                      int(it["cy"] - mark.height / 2)))
            d = ImageDraw.Draw(im)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "PNG", optimize=True, dpi=(300, 300))


def render_svg(scene, path):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" '
           f'xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    for it in scene.items:
        k = it["kind"]
        c = _hex(it["color"]) if "color" in it else None
        if k == "text":
            anchor = {"l": "start", "m": "middle", "r": "end"}[it["anchor"][0]]
            baseline = {"l": "hanging", "m": "central", "t": "hanging"}[it["anchor"][1]]
            out.append(f'<text x="{it["x"]}" y="{it["y"]}" fill="{c}" '
                       f'font-family="{_FAMILY[it["font"]]}" font-size="{it["size"]}" '
                       f'text-anchor="{anchor}" dominant-baseline="{baseline}" '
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
            x, y = it["cx"] - it["size"] / 2, it["cy"] - it["size"] / 2
            out.append(f'<image x="{x}" y="{y}" width="{it["size"]}" '
                       f'height="{it["size"]}" xlink:href="data:image/png;base64,'
                       f'{mark_base64(it["path"])}"/>')
    out.append("</svg>")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Path(path).write_text("\n".join(out), encoding="utf-8")
