# HZM Reunion 2026 — t-shirt artwork

Production-ready artwork for the reunion t-shirts, derived from the `adverts/`
campaign pack. Start with `00-print-spec.md` for the printer.

Each design has a `front` and a `back` file. Every file exists as a transparent
300-dpi PNG in `print-png/` and an editable SVG master in `svg/`, named
`NN-name-side.ext`.

| # | Design | Source advert / asset |
|---|---|---|
| 01 | Crest | `02-feed-classic-square` |
| 02 | Big date | `10-feed-big-date` |
| 03 | Sunburst | `01-feed-hero-sunburst` |
| 04 | Hills | `06-feed-hills` |
| 05 | Monogram | `20-profile` |
| 06 | Comrade | `11-feed-quote` |
| 07 | Tagline | `05-feed-typographic` |
| 08 | Temple → Park | `07-feed-travel` |
| 09 | Gold frame | `04-feed-gold-frame` |
| 10 | Save the date | `03-feed-save-the-date` |
| 11 | Family | `08-feed-kids` |
| 12 | Mixtape | `campaign/digital/mixtape-cover` |
| 13 | Sunrise | `campaign/video/04-sunrise-loop` |
| 14 | Monogram lattice | `campaign/brand/monogram-gold` |
| 15 | Minimal chest | `20-profile` |
| 16 | Itinerary | `12-feed-venue` + `14-story-details` |

`00-contact-sheet.png` shows all 32 placements. `fonts/` holds the three brand
font families for editing the SVGs. Generator and tests live in
`adverts/_work/campaign_tshirts.py` and `test_campaign_tshirts.py`.
