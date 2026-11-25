# HZM Reunion 2026 — t-shirt mockups

Preview-only images. Do not print from these; use the production artwork in
`../print-png/` and `../svg/` instead.

## `garment/` — exact proofs

64 images: all 16 designs, front and back, on cream and forest shirts. Names are
`NN-name-front-cream.png`, `NN-name-back-forest.png`, and so on. These show the
real print files from `../print-png/` composited onto the campaign shirt
silhouette, so the artwork, wording and placement match what the printer gets.

## `00-contact-cream.png`, `00-contact-forest.png`

Four-by-four grids of the 16 front prints on each shirt colour. Start here to
choose a design, then open the matching `garment/` file to inspect front and
back together.

## `on-model/` — illustrative

Two drawn figures wearing the shirts: design 01 (crest, cream) and design 03
(sunburst, forest). The chest print is the real front artwork; the person, pose
and background are illustrations, not proofs. Never use these to judge
typography, fit or exact colours — use `garment/` for that.

Regenerate the garment previews and contact sheets with:

```bash
cd ../../adverts/_work && python3 campaign_tshirt_mockups.py
```
