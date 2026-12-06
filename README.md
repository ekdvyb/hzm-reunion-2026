# Harare Zimbabwe Mission Reunion 2026

The campaign site and full marketing pack for the **Harare Zimbabwe Mission
Reunion 2026** — Saturday 5 December 2026. Optional Chikonoganda's memorial
service in Marondera 9:00–10:00 AM, The Temple at 11:00 AM, finishing at
Kingfisher Park at 5:00 PM.

**Live site:** <https://hzm-reunion-2026.vercel.app>

---

## The event

> Calling every comrade. Come and be together again.

- **Date:** Saturday 5 December 2026
- **9:00–10:00 AM:** Chikonoganda's memorial service, Marondera — for those willing to go
- **11:00 AM:** Meet at The Temple, Harare
- **12:15 PM:** Travel together to Kingfisher Park, if you are willing
- **5:00 PM:** Finish at Kingfisher Park
- **Entrance:** US$5 per adult · kids free · braai pack US$5–10 · drinks US$2 · local transport US$2
- **Payment:** EcoCash to President Bomba, Chief Treasurer — send proof to a committee contact
- **Families:** children welcome; mascot and jumping castle for the kids
- **RSVP:** Samantha Chauya 0779 227 983 · Griffiths Mukwaira 0776 451 344 · Elvis Kwaramba 0772 527 284

---

## What is in this repository

| Path | What it is |
|---|---|
| `index.html` | Memories landing page with reunion reel, upscaled photos, thank-you credits and campaign links |
| `invitation.html` | Original invitation microsite, preserved as the campaign archive |
| `assets/` | Logo, campaign images, upscaled memories gallery, downloadable photo ZIP and reunion highlights reel |
| `Reunion  2026/*.jpg` | Original reunion photo source set |
| `THANK-YOU-NOTICE.md` | Committee thank-you notice source text |
| `reunion-2026.ics` | Calendar file with two reminders |
| `marketing/base/` | Original 21-post ad pack and 8K cover master |
| `marketing/campaign/print/` | Programme poster (A3), programme brochure (A4), poster, invitations, ticket, badge, table sign, sticker |
| `marketing/campaign/digital/` | 19 platform-sized stills — profiles, covers, banners, merch, wallpaper |
| `marketing/campaign/video/` | 7 silent MP4s, 1 WebM, 2 GIF previews |
| `marketing/campaign/brand/` | Logo suite, monograms, avatar, favicon, 6-page brand guide |
| `marketing/campaign/mediakit/` | 4-page media kit |
| `marketing/campaign/press/` | Press release and thank-you notice (PDF, PNG, Markdown) |
| `marketing/campaign/content-calendar.*` | 40 ready-to-post captions for 5 Nov – 6 Dec 2026 |
| `marketing/campaign/MANIFEST.txt` | Every campaign file with size and SHA-256 |
| `marketing/_work/generate_program.py` | Source for the programme poster and brochure |
| `marketing/_work/generate_thank_you.py` | Source for the thank-you notice artwork |

The memories landing page links to the original invitation and campaign pack,
including the brand guide, media kit and press release. The original campaign
page and materials remain available as an archive.

**Full pack download:**
<https://github.com/ekdvyb/hzm-reunion-2026/releases/latest/download/HZM-Reunion-2026-adverts.zip>

**All repository pictures (275 images):**
<https://github.com/ekdvyb/hzm-reunion-2026/releases/latest/download/HZM-Reunion-2026-All-Repo-Pictures.zip>

---

## Run it locally

No build step, no dependencies.

```bash
python3 -m http.server 8080
# open http://localhost:8080
```

Or open `index.html` directly in a browser. The page is fully static.

---

## Deploy

The repository is ready for Vercel as a static site. Import the repo at
<https://vercel.com/new>, leave the framework preset as **Other**, and deploy.
No build command or output directory is required.

`vercel.json` adds long-lived caching for `assets/` and basic security headers.

The landing page and campaign archive use the live domain for their Open Graph
and canonical URLs: `https://hzm-reunion-2026.vercel.app/`.

---

## Design

| Token | Hex |
|---|---|
| Ink | `#07160F` |
| Forest | `#0D2B1F` |
| Gold | `#E5AB3E` |
| Champagne | `#F7E3AE` |
| Cream | `#F7F2E4` |
| Copper | `#B87A2A` |

Type: **Archivo Black** for display, **Cormorant Garamond** for headlines,
**Montserrat** for body and UI.

All artwork is drawn natively at final size from the original cover direction.
The 8K cover master is an enhanced version of the embedded 2520 × 3564 JPEG in
the source PDF, not invented detail.

---

## Notes

- Nothing in the pack claims free admission, and no unverified superlatives are
  used.
- The children's mascot and jumping castle are included as confirmed by the
  committee brief.
- The campaign calendar assumes CAT (UTC+2) and a 5 November – 6 December 2026
  publishing window.

---

## Contacts

| Name | Phone |
|---|---|
| Samantha Chauya | 0779 227 983 |
| Griffiths Mukwaira | 0776 451 344 |
| Elvis Kwaramba | 0772 527 284 |

#HZMReunion2026 · #ComeAndBeTogetherAgain · #HarareZimbabweMission
