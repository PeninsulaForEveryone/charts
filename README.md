# Peninsula for Everyone charts

Code, inputs and data behind the charts published by [Peninsula for Everyone](https://peninsulaforeveryone.org/),
the San Mateo County chapter of YIMBY Action. Each dated folder is one post or analysis. `style.py` holds the shared look.

## Posts

| Post | Folder |
|---|---|
| How Burlingame is dodging California's transit housing law | [`2026-12-14-burlingame-sb-79`](2026-12-14-burlingame-sb-79) |

## Running a post's charts

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd <post folder>
../.venv/bin/python charts/charts.py --social
```

Fonts (Oswald and Inter, both open-licensed from Google Fonts) download into `fonts/` on the first run.

## Look

Charts follow the Peninsula for Everyone logo (`assets/logo.png`):

- **Page:** white, with the logo's orange, cyan and blue as a stripe across the top.
- **Type:** Oswald for titles (a condensed sans close to the logo's lettering), Inter for everything else.
- **Watermark:** the logo and `peninsulaforeveryone.org`, bottom right, next to the sources.
- **Data colors**, always assigned in this order:

  | Slot | Color | Use |
  |---|---|---|
  | 1 | Blue `#0072BB` (logo blue) | the main series |
  | 2 | Orange `#F46137` (logo orange) | the bar or line the title is about |
  | 3 | Teal `#00908A` (a darker step of the logo cyan) | a third series |
  | — | Gray `#D5DCE3` | bars that aren't the point of the chart |

  The 3 data colors pass every check in the data-viz palette validator for a white background: lightness, chroma,
  separation under simulated color blindness, separation in normal vision, and at least 3:1 contrast. The logo's bright
  cyan `#02F4EB` has 1.4:1 contrast with white, too light to read as data, so it appears only in the stripe and logo.
  Blue and teal are hard to tell apart side by side, which is why orange always sits between them.

Sizes: `blog` 1200×1800 (2:3), `social` 1080×1350 (4:5), and a 1200×630 `og-image.png` link preview per post.

## Conventions

- Every chart must make sense shared on its own, and say it with the marks, not with prose: one short, plain title
  and no subtitle; units in the value labels; direct labels on the marks (instead of legends or a sentence explaining
  the colors); a short footer with sources and the one caveat that matters. Full method goes in the post's README.
- Never invent a number. Hand-entered numbers live in a post's `data/` CSVs or `model/` scripts next to their citations.
- Each post folder has `README.md` (inputs, method, limitations), `data/` (committed CSVs the charts read), `model/`
  (estimates), `charts/charts.py` and `output/` (PNGs). Charts re-render from `data/` without raw downloads, which stay
  out of git (`raw/`).
- Tag each post folder's commit with the folder name (for example `2026-12-14-burlingame-sb-79`) so a published post can
  link to the exact code behind it.
