# HZM Reunion 2026 — t-shirt print specification

**Event:** Harare Zimbabwe Mission Reunion 2026 · Saturday 5 December 2026 ·
The Temple, 10:00 AM, then Kingfisher Park, Harare.

## Files

- `print-png/NN-name-front.png` and `...-back.png` — the production files.
  Transparent RGBA, **3600 × 4200 px**, saved at **300 dpi** = 12 × 14 in.
- `svg/NN-name-front.svg` and `...-back.svg` — editable vector masters with the
  same geometry, text, embedded official marks, and the fonts they use embedded
  as `@font-face`.
- `00-contact-sheet.png` — all 32 placements at a glance, on cream and forest
  swatches. Preview only; do not print from it.
- `fonts/` — Archivo Black, Cormorant Garamond and Montserrat (regular, bold) as
  TTFs, for editing the SVG masters.

## Print instructions

1. Use the PNGs as supplied: transparent background, no white box, no bleed.
2. Print area is 12 × 14 in. If your garment needs a smaller area, scale
   proportionally and keep the artwork centred.
3. Ink colours are solid, not photographic gradients. Convert RGB to CMYK on
   your profile; proof the gold (`#E5AB3E`) on both cream and forest garments.
4. Place front art on the front and back art on the back of the same shirt. The
   numbered pairs match (`01-crest-front.png` ↔ `01-crest-back.png`).
5. Garment colour, ink type and print method are yours to choose. Nothing here
   claims free admission or any unconfirmed event detail.

## Brand palette

| Token | Hex |
|---|---|
| Ink | `#07160F` |
| Forest | `#0D2B1F` |
| Gold | `#E5AB3E` |
| Champagne | `#F7E3AE` |
| Cream | `#F7F2E4` |
| Copper | `#B87A2A` |

## Regeneration

`../adverts/_work/campaign_tshirts.py` builds every file from the campaign
`EVENT` copy and the official logo/monogram PNGs in `adverts/campaign/brand/`:

```bash
cd adverts/_work && python3 campaign_tshirts.py
python3 -m unittest test_campaign_tshirts -v
```
