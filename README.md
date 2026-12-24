# Personal homepage

A static page with no dependencies. All the text lives in `content.py`; `build.py` turns it into `index.html`.

```bash
python3 build.py                 # after any change to content.py, template.html, style.css or figures/
python3 -m http.server 8000      # preview at http://localhost:8000
python3 build.py --check         # is index.html up to date?
```

Commit `index.html` together with the files it was built from: GitHub Pages serves it as it is and builds nothing.

| File | What it holds |
| --- | --- |
| `content.py` | Biography, links, news, publications, ongoing research, projects, education |
| `template.html` | `<head>`, footer and the light/dark switch |
| `style.css` | Layout, type and colours (the dark colours appear twice; change both) |
| `figures/` | Optional small research figures |
| `index.html` | Generated. Do not edit by hand |

## Common edits, all in `content.py`

- **News**: add `{"date": "2027-03", "text": "..."}` to `NEWS`. The section appears with the first entry, newest first.
- **New paper**: copy the entry in `PUBLICATIONS`. `peer_reviewed` decides whether it goes under Publications or
  Preprints; `note` adds a distinction such as Oral or Spotlight; `summary` and `figure` are optional. With co-authors,
  the owner's name is set in bold.
- **Paper accepted**: change `venue` and `date`, and set `peer_reviewed` to `True`.
- **Ongoing work made public**: move it from `ONGOING` to `PUBLICATIONS` with its real title. Until then use a
  descriptive title and one sentence, with no results, venues or model names.
- **CV, Google Scholar, photo**: fill in `cv`, `scholar` or `photo` under `PERSON`; each stays hidden while it is `None`.
- **Footer date**: `UPDATED`.

The build stops with a message if a linked file is missing, a date is malformed or an address is not `https://`.
It also writes the structured data (Person, ScholarlyArticle) and a new `style.css?v=` whenever the styles change.

## Figures

An `svg` figure is inlined, so it follows the colour theme: use the classes `line`, `dashed`, `mark`, `head`, `dot` and
`quiet` from `style.css`, and a `viewBox` 200 wide so text shows at its real size. A `src` figure is an ordinary image.

## Hosting

GitHub Pages, from the `main` branch of `forrest-gan2005/forrest-gan2005.github.io`, with the custom
domain huangshenggan.com (the `CNAME` file; HTTPS is under Settings → Pages). For reference, the DNS
records (Cloudflare, all **DNS only**): four `A` records for `@` → `185.199.108.153`, `185.199.109.153`,
`185.199.110.153`, `185.199.111.153`, and a `CNAME` for `www` → `forrest-gan2005.github.io`.
Optional: redirect `hsgan.com` to `https://huangshenggan.com` with a Cloudflare Redirect Rule.

## Site icons

`favicon.svg` is the source: the "HG" monogram, drawn from Newsreader glyph outlines on the accent colour. The other files
are rasterised from it at fixed sizes and are what browsers, Google Search and phones actually use:

- `favicon.ico`: 16, 32 and 48 px (the 16 and 32 px frames use slightly heavier strokes so they stay legible)
- `apple-touch-icon.png`: 180 px, square; iOS rounds the corners itself
- `icon-192.png`, `icon-512.png` and `icon-maskable-512.png` (letters inside Android's safe zone), listed in `site.webmanifest`

If the monogram or the accent colour changes, edit `favicon.svg` and re-export the PNGs and the ICO at the same sizes,
for example by opening the SVG in a browser at each size and saving a screenshot, or with any SVG-to-PNG tool.
