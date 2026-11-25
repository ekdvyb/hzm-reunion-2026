#!/usr/bin/env python3
"""Preview the finished t-shirt artwork on a garment, using the house shirt."""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

import campaign_digital as cd
import campaign_kit as k
import campaign_tshirts as ct
import generate as g

# The legacy kit points at fonts on its original machine; use the bundled ones.
for mod in (k, g):
    for name, path in (("ARCHIVO", ct.ARCHIVO), ("CORM", ct.CORM),
                       ("CORM_SB", ct.CORM), ("PLAY", ct.CORM),
                       ("MREG", ct.MREG), ("MBOLD", ct.MBOLD),
                       ("MBLACK", ct.ARCHIVO)):
        if hasattr(mod, name):
            setattr(mod, name, path)

_tee_mask = cd._tee_mask

W, H = 2000, 2400
ART_W, ART_H = 820, 957
MOCK_OUT = ct.OUT / "mockups"
_BASES = {}

_FABRIC = {True: [(0, (250, 244, 229)), (0.5, (239, 229, 209)),
                  (1, (222, 209, 183))],
           False: [(0, (26, 74, 51)), (0.45, (13, 48, 34)),
                   (1, (8, 30, 21))]}


def _base(cream):
    if cream not in _BASES:
        im = cd.tshirt(W, H, cream)
        mask, _ = _tee_mask(W, H)
        patch = Image.new("L", (W, H), 0)
        ImageDraw.Draw(patch).rectangle([W * .22, H * .31, W * .78, H * .64], fill=255)
        im.paste(cd._fabric(W, H, _FABRIC[cream]), (0, 0),
                 ImageChops.multiply(patch, mask))
        _BASES[cream] = im.convert("RGBA")
    return _BASES[cream].copy()


def render_mockup(design_id, side, cream):
    design = next(d for d in ct.DESIGNS if d["id"] == design_id)
    stem = f"{design_id:02d}-{design['name']}-{side}"
    im = _base(cream)
    with Image.open(ct.OUT / "print-png" / (stem + ".png")) as src:
        art = src.convert("RGBA").resize((ART_W, ART_H), Image.LANCZOS)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(art, (int((W - ART_W) / 2),
                                int(H * (.47 if side == "front" else .46) - ART_H / 2)))
    mask, _ = _tee_mask(W, H)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    im.alpha_composite(layer)
    return im


def contact_sheet(cream):
    cw, ch, pad, label = 440, 528, 20, 44
    sheet = Image.new("RGB", (4 * (cw + pad) + pad, 4 * (ch + label + pad) + pad),
                      ct.FOREST if cream else ct.CREAM)
    draw = ImageDraw.Draw(sheet)
    font = ct.font(ct.MREG, 26)
    colour = "cream" if cream else "forest"
    for i, d in enumerate(ct.DESIGNS):
        x = pad + (i % 4) * (cw + pad)
        y = pad + (i // 4) * (ch + label + pad)
        thumb = render_mockup(d["id"], "front", cream)
        thumb.thumbnail((cw, ch), Image.LANCZOS)
        sheet.paste(thumb.convert("RGB"), (x, y))
        draw.text((x + 4, y + ch + 8), f"{d['id']:02d} {d['name']} · {colour}",
                  font=font, fill=ct.CREAM if cream else ct.FOREST)
    return sheet


def main():
    (MOCK_OUT / "garment").mkdir(parents=True, exist_ok=True)
    for d in ct.DESIGNS:
        for side in ("front", "back"):
            for colour, cream in (("cream", True), ("forest", False)):
                stem = f"{d['id']:02d}-{d['name']}-{side}-{colour}"
                render_mockup(d["id"], side, cream).save(
                    MOCK_OUT / "garment" / (stem + ".png"), "PNG", optimize=True)
    for colour, cream in (("cream", True), ("forest", False)):
        contact_sheet(cream).save(MOCK_OUT / f"00-contact-{colour}.png",
                                  "PNG", optimize=True, dpi=(150, 150))
    print("wrote 64 garment previews and 2 contact sheets")


if __name__ == "__main__":
    main()
