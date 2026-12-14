# Real-Space (`real-space.org`) Static Website

Static archive and maintainable source repository for the **Real-Space** electronic structure group portal (`PARSEC`, `NanoGW`, Martins norm-conserving pseudopotentials, publications, developers, and books), migrated from the legacy WordPress site at `real-space.org` to a zero-dependency static site built for **GitHub Pages**.

## Repository Structure

- `build.py` — Pure Python 3 (standard library only) static site generator; outputs to `dist/`.
- `src/` — Stylesheet (`styles.css`) and client-side interactivity (`site.js` for publication filtering/BibTeX copy and pseudopotential search).
- `data/` — Structured JSON & BibTeX content:
  - `pages.json` — Home, Downloads, Pseudopotentials, Books, and Acknowledgements content.
  - `developers.json` — Core developers list, affiliations, homepages, and portrait paths.
  - `publications.bib` — 102 publications in BibTeX format (single source of truth for the Publications page and `.bib` download).
- `assets/` — Brand/institutional logos, page images, and developer portraits.
- `.github/workflows/deploy.yml` — GitHub Actions workflow that builds `dist/` and deploys to GitHub Pages on every push to `main`.

## Local Preview

Requires only Python 3 (no Node.js, Ruby, or Hugo needed):

```bash
python3 build.py
python3 -m http.server -d dist 8000
```

Then open <http://localhost:8000/> in your browser.

## Updating Content

- **Add a publication**: Paste a BibTeX entry into `data/publications.bib` and push (or run `python3 build.py` locally).
- **Update developers**: Edit `data/developers.json` and place any new portrait under `assets/images/developers/`.
- **Edit page text / links**: Update `data/pages.json`.
- **Link pseudopotential library**: Once testing is complete, paste the external download URL into `pseudopotentials.library_url` in `data/pages.json` (and update `library_note` if desired) and push.

Every push to `main` automatically rebuilds and publishes the site.

## Deploying to GitHub Organization & Cutting Over `real-space.org`

### 1. Push to your GitHub Organization (e.g. `PARSEC-real-space-code`)

```bash
git init -b main
git add .
git commit -m "Migrate real-space.org to static GitHub Pages site"
git remote add origin https://github.com/<your-org>/<your-repo>.git
git push -u origin main
```

### 2. Enable GitHub Pages

1. In the GitHub repository, open **Settings → Pages**.
2. Under **Build and deployment → Source**, select **GitHub Actions**.
3. Wait for the `Deploy static site to GitHub Pages` workflow to finish, then preview the site at `https://<your-org>.github.io/<your-repo>/`.

### 3. Switch the `real-space.org` Domain in Hover (when ready)

Once the preview looks good, update DNS records in **Hover** (replacing the old A record):

- **Apex domain (`@`) — 4 `A` records** pointing to GitHub Pages:
  - `185.199.108.153`
  - `185.199.109.153`
  - `185.199.110.153`
  - `185.199.111.153`
- **`www` subdomain — `CNAME` record**:
  - `www` → `<your-org>.github.io`

Then in GitHub repository **Settings → Pages → Custom domain**, enter `real-space.org`, save (or commit a `CNAME` file containing `real-space.org` inside `dist/` via `build.py`), and enable **Enforce HTTPS** once DNS propagation completes.
