# How this profile works

GitHub shows `README.md` from this repo on the profile at https://github.com/jshiz. The idea is one control panel: the header is the panel door, every live site is a breaker, the games are the low voltage side and the contribution count is a totalizer.

## Files

- `README.md` is the profile.
- `assets/panel.svg` and `assets/panel-mobile.svg` are the header. The main switch throws and the pilot lights come on once. People who ask for reduced motion get the finished panel with no movement.
- `assets/ckt-*.webp` are the breaker cards, real screenshots of the live sites taken 2026-12-10.
- `assets/games.webp` and `assets/games-mobile.webp` are the games panel.
- `assets/meter.svg` and `assets/meter-mobile.svg` are the totalizer. They are redrawn by the workflow below.
- `PROFILE.md` has the sidebar text and pin list to copy into GitHub settings.

All text in the pictures is outlined to shapes, so nothing loads fonts, scripts or outside files.

## The meter reads itself

`.github/workflows/meter.yml` runs once a day and can be run by hand under Actions, Read the meter, Run workflow. It runs `scripts/refresh_meter.py`, which uses only the Python standard library and the built in Actions token. It asks GitHub for the contribution total of the last 12 months, redraws the two meter pictures with the new number and date, and commits them. If the read fails, nothing is written and the last good picture stays.

Two things to know:

- The repo needs Settings, Actions, General, Workflow permissions set to allow the commit. The workflow asks for `contents: write` itself, so the default usually works.
- GitHub pauses scheduled workflows in repos with no activity for 60 days. The daily meter commit keeps this one awake.

Run it locally with `python scripts/refresh_meter.py`, or `python scripts/refresh_meter.py --redraw` to redraw from `data/meter.json` without reading GitHub.

## Rebuilding the artwork

Only needed to change the design or retake screenshots. `scripts/build_art.py` (needs fontTools and Pillow) writes the header SVGs, `data/glyphs.json` and the card sources. `scripts/render_cards.cjs` (needs playwright-core and Chrome) turns the card sources into PNG, and `python scripts/build_art.py --webp <folder>` saves them as WebP. The fonts and source pictures are not kept in this repo; the top of `build_art.py` lists what it expects.

Fonts used for the outlines, all under the Open Font License: Barlow Condensed, JetBrains Mono, Space Mono and Permanent Marker. The W7 mark is drawn from the Mhosoq letter shapes.

## Adding a site

Add a row to `SITES` in `scripts/build_art.py`, put a 1280 wide screenshot in the shots folder, rebuild, then add the card and the list line to `README.md`.
