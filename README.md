# real-space-website

Website for the PARSEC and NanoGW real-space electronic structure codes. Hosted on GitHub Pages at https://real-space.org/.

## Repository Structure

```text
.
├── build.py                # Static site generator
├── data/
│   ├── pages.json          # Page text & links
│   ├── developers.json
│   └── publications.bib
├── src/
│   ├── styles.css
│   └── site.js             # Nav, search & BibTeX copy
├── assets/
│   └── images/             # Banners & page images
│       ├── developers/
│       └── logos/
├── .github/workflows/
│   └── deploy.yml          # Build & deploy to GitHub Pages
└── .gitignore
```

## How It Works

- [`build.py`](build.py) generates the HTML pages and shared layout from `data/` and copies `src/` and `assets/images/` into the generated `dist/` directory.
- [`src/styles.css`](src/styles.css) provides the styles, and [`src/site.js`](src/site.js) handles interactive controls.
- Pushing to `main` triggers [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml), which runs `python3 build.py` and deploys `dist/` to GitHub Pages.
- `real-space.org` is configured in GitHub Pages settings and pointed to GitHub Pages via Hover DNS.

## Common Updates

Edit files directly on GitHub or push to `main`. GitHub Actions rebuilds `dist/` and redeploys automatically.

- Add a publication by pasting a BibTeX entry into [`data/publications.bib`](data/publications.bib).
- Add or update a developer by uploading a portrait to `assets/images/developers/` and editing [`data/developers.json`](data/developers.json).
- Edit page text or links in [`data/pages.json`](data/pages.json), including `pseudopotentials.library_url` once the pseudopotential library link is ready.
- Change layout, navigation, or styling in [`build.py`](build.py), [`src/styles.css`](src/styles.css), or [`src/site.js`](src/site.js).

## Local Preview

Build the site into `dist/` and run a local HTTP server:

```bash
python3 build.py
python3 -m http.server -d dist 8000
```

Then open `http://localhost:8000/` in your browser.
