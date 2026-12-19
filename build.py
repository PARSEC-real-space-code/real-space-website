#!/usr/bin/env python3
"""Static site generator for real-space.org using Python 3 standard library only."""

import hashlib
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"
SRC_DIR = ROOT / "src"
DIST_DIR = ROOT / "dist"

NAV_ITEMS = [
    ("home", "Home", ""),
    ("developers", "Developers", "developers/"),
    ("publications", "Publications", "publications/"),
    ("downloads", "Downloads", "downloads/"),
    ("pseudopotentials", "Pseudopotentials", "pseudopotentials/"),
    ("books", "Books", "books/"),
]

# (Z, symbol, name, grid_row, grid_col)
PERIODIC_TABLE = [
    (1, "H", "Hydrogen", 1, 1),
    (2, "He", "Helium", 1, 18),
    (3, "Li", "Lithium", 2, 1),
    (4, "Be", "Beryllium", 2, 2),
    (5, "B", "Boron", 2, 13),
    (6, "C", "Carbon", 2, 14),
    (7, "N", "Nitrogen", 2, 15),
    (8, "O", "Oxygen", 2, 16),
    (9, "F", "Fluorine", 2, 17),
    (10, "Ne", "Neon", 2, 18),
    (11, "Na", "Sodium", 3, 1),
    (12, "Mg", "Magnesium", 3, 2),
    (13, "Al", "Aluminum", 3, 13),
    (14, "Si", "Silicon", 3, 14),
    (15, "P", "Phosphorus", 3, 15),
    (16, "S", "Sulfur", 3, 16),
    (17, "Cl", "Chlorine", 3, 17),
    (18, "Ar", "Argon", 3, 18),
    (19, "K", "Potassium", 4, 1),
    (20, "Ca", "Calcium", 4, 2),
    (21, "Sc", "Scandium", 4, 3),
    (22, "Ti", "Titanium", 4, 4),
    (23, "V", "Vanadium", 4, 5),
    (24, "Cr", "Chromium", 4, 6),
    (25, "Mn", "Manganese", 4, 7),
    (26, "Fe", "Iron", 4, 8),
    (27, "Co", "Cobalt", 4, 9),
    (28, "Ni", "Nickel", 4, 10),
    (29, "Cu", "Copper", 4, 11),
    (30, "Zn", "Zinc", 4, 12),
    (31, "Ga", "Gallium", 4, 13),
    (32, "Ge", "Germanium", 4, 14),
    (33, "As", "Arsenic", 4, 15),
    (34, "Se", "Selenium", 4, 16),
    (35, "Br", "Bromine", 4, 17),
    (36, "Kr", "Krypton", 4, 18),
    (37, "Rb", "Rubidium", 5, 1),
    (38, "Sr", "Strontium", 5, 2),
    (39, "Y", "Yttrium", 5, 3),
    (40, "Zr", "Zirconium", 5, 4),
    (41, "Nb", "Niobium", 5, 5),
    (42, "Mo", "Molybdenum", 5, 6),
    (43, "Tc", "Technetium", 5, 7),
    (44, "Ru", "Ruthenium", 5, 8),
    (45, "Rh", "Rhodium", 5, 9),
    (46, "Pd", "Palladium", 5, 10),
    (47, "Ag", "Silver", 5, 11),
    (48, "Cd", "Cadmium", 5, 12),
    (49, "In", "Indium", 5, 13),
    (50, "Sn", "Tin", 5, 14),
    (51, "Sb", "Antimony", 5, 15),
    (52, "Te", "Tellurium", 5, 16),
    (53, "I", "Iodine", 5, 17),
    (54, "Xe", "Xenon", 5, 18),
    (55, "Cs", "Cesium", 6, 1),
    (56, "Ba", "Barium", 6, 2),
    (57, "La", "Lanthanum", 6, 3),
    (72, "Hf", "Hafnium", 6, 4),
    (73, "Ta", "Tantalum", 6, 5),
    (74, "W", "Tungsten", 6, 6),
    (75, "Re", "Rhenium", 6, 7),
    (76, "Os", "Osmium", 6, 8),
    (77, "Ir", "Iridium", 6, 9),
    (78, "Pt", "Platinum", 6, 10),
    (79, "Au", "Gold", 6, 11),
    (80, "Hg", "Mercury", 6, 12),
    (81, "Tl", "Thallium", 6, 13),
    (82, "Pb", "Lead", 6, 14),
    (83, "Bi", "Bismuth", 6, 15),
    (84, "Po", "Polonium", 6, 16),
    (85, "At", "Astatine", 6, 17),
    (86, "Rn", "Radon", 6, 18),
    (87, "Fr", "Francium", 7, 1),
    (88, "Ra", "Radium", 7, 2),
    (89, "Ac", "Actinium", 7, 3),
    (104, "Rf", "Rutherfordium", 7, 4),
    (105, "Db", "Dubnium", 7, 5),
    (106, "Sg", "Seaborgium", 7, 6),
    (107, "Bh", "Bohrium", 7, 7),
    (108, "Hs", "Hassium", 7, 8),
    (109, "Mt", "Meitnerium", 7, 9),
    (110, "Ds", "Darmstadtium", 7, 10),
    (111, "Rg", "Roentgenium", 7, 11),
    (112, "Cn", "Copernicium", 7, 12),
    (113, "Nh", "Nihonium", 7, 13),
    (114, "Fl", "Flerovium", 7, 14),
    (115, "Mc", "Moscovium", 7, 15),
    (116, "Lv", "Livermorium", 7, 16),
    (117, "Ts", "Tennessine", 7, 17),
    (118, "Og", "Oganesson", 7, 18),
    # Lanthanides (Ce-Lu)
    (58, "Ce", "Cerium", 9, 4),
    (59, "Pr", "Praseodymium", 9, 5),
    (60, "Nd", "Neodymium", 9, 6),
    (61, "Pm", "Promethium", 9, 7),
    (62, "Sm", "Samarium", 9, 8),
    (63, "Eu", "Europium", 9, 9),
    (64, "Gd", "Gadolinium", 9, 10),
    (65, "Tb", "Terbium", 9, 11),
    (66, "Dy", "Dysprosium", 9, 12),
    (67, "Ho", "Holmium", 9, 13),
    (68, "Er", "Erbium", 9, 14),
    (69, "Tm", "Thulium", 9, 15),
    (70, "Yb", "Ytterbium", 9, 16),
    (71, "Lu", "Lutetium", 9, 17),
    # Actinides (Th-Lr)
    (90, "Th", "Thorium", 10, 4),
    (91, "Pa", "Protactinium", 10, 5),
    (92, "U", "Uranium", 10, 6),
    (93, "Np", "Neptunium", 10, 7),
    (94, "Pu", "Plutonium", 10, 8),
    (95, "Am", "Americium", 10, 9),
    (96, "Cm", "Curium", 10, 10),
    (97, "Bk", "Berkelium", 10, 11),
    (98, "Cf", "Californium", 10, 12),
    (99, "Es", "Einsteinium", 10, 13),
    (100, "Fm", "Fermium", 10, 14),
    (101, "Md", "Mendelevium", 10, 15),
    (102, "No", "Nobelium", 10, 16),
    (103, "Lr", "Lawrencium", 10, 17),
]


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def asset_version(path: Path) -> str:
    """Return a short content hash for cache-busting static asset URLs."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def rel_path(prefix: str, target: str) -> str:
    """Build relative URL from current depth prefix ('.' or '..')."""
    if not target:
        return f"{prefix}/" if prefix == "." else f"{prefix}/"
    return f"{prefix}/{target}"


def _parse_author_chunk(chunk: str) -> list[str]:
    """Parse one author chunk into 'First Last' names (handling 'Last, First' or comma lists)."""
    parts = [p.strip() for p in chunk.split(",") if p.strip()]
    if len(parts) == 2 and "." not in parts[0] and len(parts[0].split()) == 1:
        return [f"{parts[1]} {parts[0]}"]
    return parts


def format_authors(raw: str) -> str:
    """Format BibTeX author strings as 'A', 'A and B', or 'A, B, and C'."""
    text = raw.strip()
    if not text:
        return ""
    authors: list[str] = []
    for chunk in re.split(r",?\s+and\s+", text):
        if chunk.strip():
            authors.extend(_parse_author_chunk(chunk))
    if not authors:
        return text
    if len(authors) == 1:
        return authors[0]
    if len(authors) == 2:
        return f"{authors[0]} and {authors[1]}"
    return f"{', '.join(authors[:-1])}, and {authors[-1]}"


def format_title_html(raw_title: str) -> str:
    """Render simple BibTeX inline math subscripts/superscripts as safe HTML."""
    collapsed = re.sub(r"\s+", " ", raw_title).strip()
    tokens = re.split(r"(\$[^$]+\$)", collapsed)
    out: list[str] = []
    sub_sup_re = re.compile(r"([_^])(?:\{([^}]+)\}|([A-Za-z0-9+\-]))")

    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("$") and tok.endswith("$") and len(tok) >= 3:
            inner = tok[1:-1]
            if "\\" in inner:
                out.append(esc(inner.replace("{", "").replace("}", "")))
                continue
            pos = 0
            parts: list[str] = []
            for m in sub_sup_re.finditer(inner):
                if m.start() > pos:
                    lit = inner[pos : m.start()].replace("{", "").replace("}", "")
                    parts.append(esc(lit))
                tag = "sub" if m.group(1) == "_" else "sup"
                val = m.group(2) if m.group(2) is not None else m.group(3)
                parts.append(f"<{tag}>{esc(val)}</{tag}>")
                pos = m.end()
            if pos < len(inner):
                lit = inner[pos:].replace("{", "").replace("}", "")
                parts.append(esc(lit))
            out.append("".join(parts))
        else:
            out.append(esc(tok.replace("{", "").replace("}", "")))
    return "".join(out)


_PUB_TYPE_LABELS = {
    "article": "Journal Article",
    "inproceedings": "Conference Paper",
    "conference": "Conference Paper",
    "book": "Book",
    "incollection": "Book Chapter",
    "inbook": "Book Chapter",
    "phdthesis": "Thesis",
    "mastersthesis": "Thesis",
}


def _clean_bib_value(val: str) -> str:
    """Strip protective BibTeX braces and collapse internal whitespace."""
    cleaned = val.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", cleaned).strip()


def _parse_bib_fields(body: str) -> dict[str, str]:
    """Parse `key = value` pairs inside a BibTeX entry body using brace/quote depth."""
    fields: dict[str, str] = {}
    i, n = 0, len(body)
    while i < n:
        while i < n and body[i] in " \t\r\n,":
            i += 1
        if i >= n:
            break
        key_start = i
        while i < n and (body[i].isalnum() or body[i] in "_-"):
            i += 1
        key = body[key_start:i].strip().lower()
        while i < n and body[i].isspace():
            i += 1
        if i >= n or body[i] != "=":
            while i < n and body[i] != ",":
                i += 1
            continue
        i += 1  # skip '='
        while i < n and body[i].isspace():
            i += 1
        if i >= n:
            break

        # Parse single or `#`-concatenated value tokens up to top-level ','
        parts: list[str] = []
        while i < n:
            while i < n and body[i].isspace():
                i += 1
            if i >= n or body[i] == ",":
                break
            ch = body[i]
            if ch == "{":
                depth = 1
                i += 1
                start = i
                while i < n and depth > 0:
                    if body[i] == "{":
                        depth += 1
                    elif body[i] == "}":
                        depth -= 1
                    i += 1
                parts.append(body[start : i - 1])
            elif ch == '"':
                i += 1
                start = i
                depth = 0
                while i < n:
                    if body[i] == "\\" and i + 1 < n:
                        i += 2
                        continue
                    if body[i] == "{":
                        depth += 1
                    elif body[i] == "}" and depth > 0:
                        depth -= 1
                    elif body[i] == '"' and depth == 0:
                        break
                    i += 1
                parts.append(body[start:i])
                if i < n and body[i] == '"':
                    i += 1
            else:
                start = i
                while i < n and body[i] not in ",#\r\n":
                    i += 1
                parts.append(body[start:i].strip())

            while i < n and body[i].isspace():
                i += 1
            if i < n and body[i] == "#":
                i += 1
                continue
            break

        if key:
            fields[key] = " ".join(p for p in parts if p).strip()
    return fields


def _format_venue(fields: dict[str, str], year: int | None) -> tuple[str, str]:
    """Build PRL-style citation venue: 'Journal <strong>vol</strong>, first_page (year)'."""
    container = fields.get("journal") or fields.get("booktitle") or fields.get("publisher") or ""
    volume = fields.get("volume", "").strip()
    raw_pages = fields.get("pages", "").strip()
    first_page = re.split(r"[-–—]+", raw_pages, maxsplit=1)[0].strip() if raw_pages else ""
    yr_str = str(year) if year is not None else fields.get("year", "").strip()

    text_head = " ".join(p for p in (container, volume) if p)
    html_head_parts = []
    if container:
        html_head_parts.append(esc(container))
    if volume:
        html_head_parts.append(f"<strong>{esc(volume)}</strong>")
    html_head = " ".join(html_head_parts)

    venue_text = f"{text_head}, {first_page}" if (text_head and first_page) else (text_head or first_page)
    venue_html = f"{html_head}, {esc(first_page)}" if (html_head and first_page) else (html_head or esc(first_page))

    if yr_str:
        venue_text = f"{venue_text} ({yr_str})" if venue_text else f"({yr_str})"
        venue_html = f"{venue_html} ({esc(yr_str)})" if venue_html else f"({esc(yr_str)})"

    return venue_text, venue_html


def parse_bibtex_file(path: Path) -> list[dict]:
    """Parse all BibTeX entries from a .bib file in reverse-chronological order."""
    text = path.read_text(encoding="utf-8")
    entries: list[dict] = []
    seen_ids: set[str] = set()
    i, n = 0, len(text)

    while i < n:
        at_idx = text.find("@", i)
        if at_idx == -1:
            break
        m = re.match(r"@([A-Za-z]+)\s*([{(])", text[at_idx:])
        if not m:
            i = at_idx + 1
            continue

        entry_type = m.group(1).lower()
        open_ch = m.group(2)
        close_ch = "}" if open_ch == "{" else ")"
        pos = at_idx + m.end()
        depth = 1
        while pos < n and depth > 0:
            c = text[pos]
            if c == open_ch:
                depth += 1
            elif c == close_ch:
                depth -= 1
            pos += 1

        raw_entry = text[at_idx:pos].strip()
        i = pos

        if entry_type in {"comment", "preamble", "string"}:
            continue

        inner = raw_entry[m.end() : -1]
        comma_idx = inner.find(",")
        if comma_idx == -1:
            continue

        cite_key = inner[:comma_idx].strip()
        fields = _parse_bib_fields(inner[comma_idx + 1 :])

        raw_title = re.sub(r"\s+", " ", fields.get("title", "")).strip()
        title = _clean_bib_value(raw_title)
        title_html = format_title_html(raw_title)
        authors = _clean_bib_value(fields.get("author", ""))
        yr_m = re.search(r"\b(\d{4})\b", fields.get("year", "") or fields.get("date", ""))
        year = int(yr_m.group(1)) if yr_m else None

        url = _clean_bib_value(fields.get("url", ""))
        if not url and fields.get("doi"):
            doi_val = _clean_bib_value(fields["doi"])
            url = doi_val if doi_val.startswith("http") else f"https://doi.org/{doi_val}"

        clean_fields = {k: _clean_bib_value(v) for k, v in fields.items()}
        venue, venue_html = _format_venue(clean_fields, year)

        base_id = re.sub(r"[^A-Za-z0-9_-]+", "_", cite_key).strip("_") or f"pub_{len(entries) + 1}"
        pub_id = base_id
        suffix = 2
        while pub_id in seen_ids:
            pub_id = f"{base_id}_{suffix}"
            suffix += 1
        seen_ids.add(pub_id)

        entries.append(
            {
                "id": pub_id,
                "title": title,
                "title_html": title_html,
                "authors": authors,
                "pub_type": _PUB_TYPE_LABELS.get(entry_type, "Publication"),
                "venue": venue,
                "venue_html": venue_html,
                "year": year,
                "url": url,
                "bibtex": raw_entry,
                "_order": len(entries),
            }
        )

    entries.sort(key=lambda e: (-(e["year"] or 0), e["_order"]))
    return entries


def layout(
    *,
    title: str,
    description: str,
    active: str,
    prefix: str,
    body_html: str,
) -> str:
    css_ver = asset_version(SRC_DIR / "styles.css")
    js_ver = asset_version(SRC_DIR / "site.js")

    nav_links = []
    for key, label, target in NAV_ITEMS:
        cls = ' class="active"' if key == active else ""
        href = f"{prefix}/{target}"
        nav_links.append(f'<a href="{esc(href)}"{cls}>{esc(label)}</a>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)} | Real-Space</title>
  <meta name="description" content="{esc(description)}" />
  <link rel="icon" type="image/png" href="{esc(prefix)}/assets/images/logos/favicon.png" />
  <link rel="stylesheet" href="{esc(prefix)}/assets/styles.css?v={css_ver}" />
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand-link" href="{esc(prefix)}/">
        <img class="brand-logo" src="{esc(prefix)}/assets/images/logos/real-space-logo-gray.png" alt="Real-Space" />
      </a>
      <button class="nav-toggle" type="button" aria-label="Toggle navigation" aria-expanded="false">Menu</button>
      <nav class="site-nav" aria-label="Primary navigation">
        {"".join(nav_links)}
      </nav>
    </div>
  </header>
  <main>
{body_html}
  </main>
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <img style="height:40px;width:auto;margin-bottom:0.85rem;" src="{esc(prefix)}/assets/images/logos/real-space-logo-orange.png" alt="Real-Space" />
          <p style="margin:0;font-size:0.92rem;max-width:340px;">
            Real-space numerical electronic structure methods and open-source software (PARSEC &amp; NanoGW) for materials and nanoscale systems.
          </p>
        </div>
        <div>
          <h3>Sitemap</h3>
          <ul class="footer-links">
            <li><a href="{esc(prefix)}/">Home</a></li>
            <li><a href="{esc(prefix)}/developers/">Developers</a></li>
            <li><a href="{esc(prefix)}/publications/">Publications</a></li>
            <li><a href="{esc(prefix)}/downloads/">Downloads</a></li>
            <li><a href="{esc(prefix)}/pseudopotentials/">Pseudopotentials</a></li>
            <li><a href="{esc(prefix)}/books/">Books</a></li>
            <li><a href="{esc(prefix)}/acknowledgements/">Acknowledgements</a></li>
          </ul>
        </div>
        <div>
          <h3>Affiliations &amp; Code</h3>
          <ul class="footer-links">
            <li><a href="https://www.oden.utexas.edu" target="_blank" rel="noopener noreferrer">Oden Institute (UT Austin)</a></li>
            <li><a href="https://www.utexas.edu" target="_blank" rel="noopener noreferrer">The University of Texas at Austin</a></li>
            <li><a href="https://github.com/PARSEC-real-space-code/PARSEC" target="_blank" rel="noopener noreferrer">PARSEC on GitHub</a></li>
            <li><a href="https://github.com/PARSEC-real-space-code/NanoGW" target="_blank" rel="noopener noreferrer">NanoGW on GitHub</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>Real-Space Electronic Structure Group &mdash; real-space.org</span>
      </div>
    </div>
  </footer>
  <script src="{esc(prefix)}/assets/site.js?v={js_ver}" defer></script>
</body>
</html>
"""


def build_home(pages: dict, pub_count: int) -> str:
    home = pages["home"]
    paras_html = "\n".join(f"<p>{esc(p)}</p>" for p in home["paragraphs"])
    sponsors_html = []
    for sp in home["sponsors"]:
        img = f'<img src="./{esc(sp["image"])}" alt="{esc(sp["name"])}" />'
        if sp["url"]:
            sponsors_html.append(
                f'<a class="sponsor-item" href="{esc(sp["url"])}" target="_blank" rel="noopener noreferrer" title="{esc(sp["name"])}">{img}</a>'
            )
        else:
            sponsors_html.append(f'<div class="sponsor-item" title="{esc(sp["name"])}">{img}</div>')

    body = f"""    <section class="hero-banner">
      <div class="container">
        <h1>Welcome to PARSEC</h1>
        <p>A real-space electronic structure code</p>
      </div>
    </section>

    <section class="hero">
      <div class="container hero-grid">
        <div>
          <h2>{esc(home["title"])}</h2>
          <div class="title-accent"></div>
          {paras_html}
        </div>
        <div class="hero-visual">
          <img src="./{esc(home["hero_image"])}" alt="Real-space electronic structure calculation visualization" />
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2 class="section-title">Explore Real-Space</h2>
        <div class="title-accent"></div>
        <div class="card-grid">
          <a class="card card-link" href="./downloads/">
            <div class="card-head">
              <h3>Software Packages</h3>
              <span class="card-arrow" aria-hidden="true">&rarr;</span>
            </div>
            <p>Download PARSEC (real-space DFT) and NanoGW (TDDFT, GW, and Bethe-Salpeter calculations) under open-source licensing.</p>
          </a>
          <a class="card card-link" href="./pseudopotentials/">
            <div class="card-head">
              <h3>Pseudopotential Library</h3>
              <span class="card-arrow" aria-hidden="true">&rarr;</span>
            </div>
            <p>Norm-conserving Martins pseudopotentials for PARSEC (updated library undergoing testing).</p>
          </a>
          <a class="card card-link" href="./publications/">
            <div class="card-head">
              <h3>Publications</h3>
              <span class="card-arrow" aria-hidden="true">&rarr;</span>
            </div>
            <p>Browse and search {pub_count} peer-reviewed publications with instant BibTeX export.</p>
          </a>
          <a class="card card-link" href="./developers/">
            <div class="card-head">
              <h3>Developers</h3>
              <span class="card-arrow" aria-hidden="true">&rarr;</span>
            </div>
            <p>Meet the core researchers and developers behind PARSEC and real-space electronic structure software.</p>
          </a>
          <a class="card card-link" href="./books/">
            <div class="card-head">
              <h3>Books</h3>
              <span class="card-arrow" aria-hidden="true">&rarr;</span>
            </div>
            <p>Explore textbooks on real-space quantum mechanics with MATLAB codes and related monographs.</p>
          </a>
          <a class="card card-link" href="./acknowledgements/">
            <div class="card-head">
              <h3>Acknowledgements</h3>
              <span class="card-arrow" aria-hidden="true">&rarr;</span>
            </div>
            <p>View PARSEC contributors, third-party numerical packages, and supporting research funding agencies.</p>
          </a>
        </div>
      </div>
    </section>

    <section class="section section-muted">
      <div class="container">
        <div class="sponsors-row">
          {"".join(sponsors_html)}
        </div>
      </div>
    </section>"""

    return layout(
        title="Home",
        description="Real-space numerical electronic structure methods, PARSEC, and NanoGW.",
        active="home",
        prefix=".",
        body_html=body,
    )


def build_developers(developers: list[dict]) -> str:
    cards = []
    for d in developers:
        cards.append(
            f"""        <article class="dev-card">
          <div class="dev-photo-wrap">
            <img src="../{esc(d["image"])}" alt="{esc(d["name"])}" loading="lazy" />
          </div>
          <div class="dev-body">
            <h2>{esc(d["name"])}</h2>
            <p>{esc(d["affiliation"])}</p>
            <a class="btn btn-secondary btn-sm" href="{esc(d["homepage"])}" target="_blank" rel="noopener noreferrer">Home page</a>
          </div>
        </article>"""
        )

    body = f"""    <section class="page-header">
      <div class="container">
        <h1>Developers</h1>
        <p>Core researchers and developers of PARSEC and real-space electronic structure software.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="dev-grid">
{"".join(cards)}
        </div>
        <div class="card" style="margin-top:2rem;">
          <h3>PARSEC Contributors &amp; Acknowledgements</h3>
          <p>View the list of additional contributors, packages, and research funding agencies supporting PARSEC.</p>
          <div><a class="btn btn-primary btn-sm" href="../acknowledgements/">View Acknowledgements</a></div>
        </div>
      </div>
    </section>"""

    return layout(
        title="Developers",
        description="Developers of PARSEC and real-space electronic structure codes.",
        active="developers",
        prefix="..",
        body_html=body,
    )


def build_publications(publications: list[dict]) -> str:
    years = sorted({p["year"] for p in publications if p.get("year")}, reverse=True)
    types = sorted({p["pub_type"] for p in publications if p.get("pub_type")})

    year_opts = ['<option value="">All Years</option>'] + [
        f'<option value="{y}">{y}</option>' for y in years
    ]
    type_filter_html = ""
    if len(types) > 1:
        type_opts = ['<option value="">All Types</option>'] + [
            f'<option value="{esc(t)}">{esc(t)}</option>' for t in types
        ]
        type_filter_html = (
            '\n          <select id="pub-type" aria-label="Filter by publication type">\n'
            f'            {"".join(type_opts)}\n'
            "          </select>"
        )

    items_html = []
    for p in publications:
        disp_authors = format_authors(p["authors"])
        search_blob = " ".join(
            [
                p["title"],
                re.sub(r"[$_]", "", p["title"]),
                p["authors"],
                disp_authors,
                p["venue"],
                str(p.get("year") or ""),
                p["bibtex"],
            ]
        ).lower()
        bib_id = f"bib-{p['id']}"
        url_btn = ""
        if p.get("url"):
            url_btn = f'<a class="btn btn-secondary btn-sm" href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">Link</a>'

        items_html.append(
            f"""        <article class="pub-item" data-year="{esc(p.get('year') or '')}" data-type="{esc(p['pub_type'])}" data-search="{esc(search_blob)}">
          <h2 class="pub-title">{p['title_html']}</h2>
          <p class="pub-authors">{esc(disp_authors)}</p>
          <p class="pub-venue">{p['venue_html']}</p>
          <div class="pub-actions">
            <button type="button" class="btn btn-secondary btn-sm" data-bib-toggle="{esc(bib_id)}" aria-expanded="false">BibTeX</button>
            {url_btn}
          </div>
          <div class="bib-box" id="{esc(bib_id)}" hidden>
            <pre>{esc(p['bibtex'])}</pre>
          </div>
        </article>"""
        )

    body = f"""    <section class="page-header">
      <div class="container">
        <h1>Publications</h1>
        <p>Peer-reviewed publications using and developing PARSEC, NanoGW, and real-space methods.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="pub-toolbar">
          <input id="pub-search" type="search" placeholder="Search title, author, journal, or year..." aria-label="Search publications" />
          <select id="pub-year" aria-label="Filter by year">
            {"".join(year_opts)}
          </select>{type_filter_html}
          <a class="btn btn-primary btn-sm" href="../assets/publications.bib" download="real-space-publications.bib">Download All (.bib)</a>
        </div>
        <div class="pub-count" id="pub-count">Showing {len(publications)} of {len(publications)} publications</div>
        <div class="pub-list">
{"".join(items_html)}
        </div>
      </div>
    </section>"""

    return layout(
        title="Publications",
        description="Publications and BibTeX entries for PARSEC and real-space electronic structure calculations.",
        active="publications",
        prefix="..",
        body_html=body,
    )


def build_downloads(pages: dict) -> str:
    dl = pages["downloads"]
    parsec = dl["parsec"]
    nanogw = dl["nanogw"]

    parsec_cites = "\n".join(f"<li>{esc(c)}</li>" for c in parsec["citations"])
    nanogw_caps = "\n".join(f"<li>{esc(c)}</li>" for c in nanogw["capabilities"])
    nanogw_notes = "\n".join(f"<p>{esc(n)}</p>" for n in nanogw["notes"])
    nanogw_cites = "\n".join(f"<li>{esc(c)}</li>" for c in nanogw["citations"])

    body = f"""    <section class="page-header">
      <div class="container">
        <h1>Downloads</h1>
        <p>Open-source software packages developed by the Real-Space group: PARSEC and NanoGW.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <article class="software-card">
          <img class="software-logo" src="../{esc(parsec['logo'])}" alt="PARSEC logo" />
          <p>{esc(parsec['intro'])}</p>
          <p>{esc(parsec['version_note'])}</p>
          <div class="hero-actions" style="margin:1.25rem 0 1.5rem;">
            <a class="btn btn-primary" href="{esc(parsec['links']['github'])}" target="_blank" rel="noopener noreferrer">PARSEC on GitHub</a>
            <a class="btn btn-secondary" href="{esc(parsec['links']['gitlab'])}" target="_blank" rel="noopener noreferrer">PARSEC v1.4 (GitLab)</a>
            <a class="btn btn-secondary" href="{esc(parsec['links']['user_guide'])}" target="_blank" rel="noopener noreferrer">User&rsquo;s Guide (PDF)</a>
            <a class="btn btn-secondary" href="{esc(parsec['links']['gpl'])}" target="_blank" rel="noopener noreferrer">GNU GPL License</a>
          </div>
          <h3 style="color:var(--navy);margin-bottom:0.5rem;">How to Cite PARSEC</h3>
          <p style="margin-bottom:0.5rem;">If you publish work using our code, please cite some of the following articles:</p>
          <ol class="citation-list">
            {parsec_cites}
          </ol>
          <p style="margin-top:1rem;margin-bottom:0;"><a href="../acknowledgements/">View PARSEC Contributors &amp; Acknowledgements &rarr;</a></p>
        </article>

        <article class="software-card">
          <img class="software-logo" src="../{esc(nanogw['logo'])}" alt="NanoGW logo" />
          <p>{esc(nanogw['intro'])}</p>
          <h3 style="color:var(--navy);margin-bottom:0.5rem;">What NanoGW Can Do</h3>
          <p style="margin-bottom:0.5rem;">This package can perform the following calculations:</p>
          <ol class="citation-list">
            {nanogw_caps}
          </ol>
          {nanogw_notes}
          <h3 style="color:var(--navy);margin-bottom:0.5rem;">Required Input for NanoGW</h3>
          <p>{esc(nanogw['required_input'])}</p>
          <h3 style="color:var(--navy);margin-bottom:0.5rem;">How to Cite NanoGW</h3>
          <p style="margin-bottom:0.5rem;">If you find NanoGW useful and use it for your publication, please cite:</p>
          <ol class="citation-list">
            {nanogw_cites}
          </ol>
          <div class="hero-actions" style="margin-top:1.25rem;">
            <a class="btn btn-primary" href="{esc(nanogw['links']['github'])}" target="_blank" rel="noopener noreferrer">NanoGW on GitHub</a>
          </div>
        </article>
      </div>
    </section>"""

    return layout(
        title="Downloads",
        description="Download PARSEC and NanoGW real-space electronic structure software.",
        active="downloads",
        prefix="..",
        body_html=body,
    )


def build_pseudopotentials(pages: dict) -> str:
    pp_info = pages["pseudopotentials"]
    library_url = (pp_info.get("library_url") or "").strip()

    if library_url:
        card_status = f"""          <div class="hero-actions" style="margin-top:1rem;">
            <a class="btn btn-primary btn-sm" href="{esc(library_url)}" target="_blank" rel="noopener noreferrer">Access Pseudopotential Library</a>
          </div>"""
        header_sub = "Norm-conserving Martins pseudopotential library formatted directly for PARSEC (94 elements)."
    else:
        card_status = """          <div style="margin-top:0.85rem;">
            <span class="badge">Under Testing &mdash; Link Coming Soon</span>
          </div>"""
        header_sub = "Norm-conserving Martins pseudopotentials formatted for PARSEC."

    cells_html = []
    testing_elements = []
    for z, sym, name, row, col in PERIODIC_TABLE:
        style = f'style="grid-row:{row};grid-column:{col};"'
        if 1 <= z <= 94:
            testing_elements.append((z, sym, name))
            if library_url:
                cells_html.append(
                    f'<a class="pt-cell available" {style} href="{esc(library_url)}" target="_blank" rel="noopener noreferrer" '
                    f'data-symbol="{esc(sym)}" data-name="{esc(name)}" title="{esc(name)} ({sym}) — Access Pseudopotential Library">'
                    f'<span class="pt-num">{z}</span>'
                    f'<span class="pt-sym">{esc(sym)}</span>'
                    f'<span class="pt-name">{esc(name)}</span>'
                    f"</a>"
                )
            else:
                cells_html.append(
                    f'<div class="pt-cell pt-testing" {style} data-symbol="{esc(sym)}" data-name="{esc(name)}" '
                    f'title="{esc(name)} ({sym}) — Coming soon">'
                    f'<span class="pt-num">{z}</span>'
                    f'<span class="pt-sym">{esc(sym)}</span>'
                    f'<span class="pt-name">{esc(name)}</span>'
                    f"</div>"
                )
        else:
            cells_html.append(
                f'<div class="pt-cell" {style} data-symbol="{esc(sym)}" data-name="{esc(name)}" '
                f'title="{esc(name)} ({sym})">'
                f'<span class="pt-num">{z}</span>'
                f'<span class="pt-sym">{esc(sym)}</span>'
                f'<span class="pt-name">{esc(name)}</span>'
                f"</div>"
            )

    cells_html.append('<div class="pt-gap" style="grid-row:8;"></div>')

    # Alphabetical list for easy mobile / filtered access
    list_items = []
    for _, sym, el_name in sorted(testing_elements, key=lambda item: item[1]):
        if library_url:
            list_items.append(
                f'<a class="pt-list-item" href="{esc(library_url)}" target="_blank" rel="noopener noreferrer" '
                f'data-symbol="{esc(sym)}" data-name="{esc(el_name)}">'
                f'<span><strong>{esc(sym)}</strong> &mdash; {esc(el_name)}</span>'
                f'<span style="color:var(--text-muted);font-size:0.8rem;">Link</span>'
                f"</a>"
            )
        else:
            list_items.append(
                f'<div class="pt-list-item" data-symbol="{esc(sym)}" data-name="{esc(el_name)}">'
                f'<span><strong>{esc(sym)}</strong> &mdash; {esc(el_name)}</span>'
                f'<span style="color:var(--text-muted);font-size:0.8rem;">Coming soon</span>'
                f"</div>"
            )

    body = f"""    <section class="page-header">
      <div class="container">
        <h1>Pseudopotentials</h1>
        <p>{esc(header_sub)}</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="card" style="margin-bottom:1.75rem;">
          <p style="color:var(--text);margin-bottom:0.75rem;">
            {esc(pp_info["description"])} Details of his construction method can be found
            <a href="{esc(pp_info["martins_url"])}" target="_blank" rel="noopener noreferrer">here</a>.
          </p>
          <p style="color:var(--text);margin-bottom:0;">{esc(pp_info["library_note"])}</p>
{card_status}
        </div>

        <div class="pt-controls">
          <input id="pp-search" type="search" placeholder="Filter element by symbol or name (e.g. Si, Silicon)..." aria-label="Filter pseudopotential elements" />
          <button id="pp-toggle-list" type="button" class="btn btn-secondary btn-sm">Show Alphabetical List</button>
        </div>

        <div id="pp-grid-wrap" class="pt-scroll">
          <div class="pt-grid" role="region" aria-label="Periodic Table of Elements">
            {"".join(cells_html)}
          </div>
        </div>

        <div id="pp-list-wrap" hidden>
          <div class="pt-list-grid">
            {"".join(list_items)}
          </div>
        </div>
      </div>
    </section>"""

    return layout(
        title="Pseudopotentials",
        description="Norm-conserving pseudopotentials formatted for PARSEC.",
        active="pseudopotentials",
        prefix="..",
        body_html=body,
    )


def build_books(pages: dict) -> str:
    b = pages["books"]
    paras = "\n".join(f"<p><em>{esc(p)}</em></p>" for p in b["amazon_paragraphs"])
    bullets = "\n".join(f"<li><em>{esc(item)}</em></li>" for item in b["amazon_bullets"])
    others = "\n".join(f"<li>{esc(o)}</li>" for o in b["other_books"])

    body = f"""    <section class="page-header page-header-books">
      <div class="container">
        <h1>Books</h1>
        <p>Textbooks and monographs on real-space quantum mechanics and electronic structure.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="software-card">
          <div class="book-layout">
            <div>
              <img class="book-cover" src="../{esc(b['cover_image'])}" alt="{esc(b['title'])}" />
              <div class="hero-actions" style="margin-top:1.25rem;flex-direction:column;align-items:stretch;">
                <a class="btn btn-primary" href="{esc(b['amazon_url'])}" target="_blank" rel="noopener noreferrer">Available on Amazon</a>
                <a class="btn btn-secondary" href="{esc(b['code_url'])}" target="_blank" rel="noopener noreferrer">MATLAB Code on GitHub</a>
              </div>
            </div>
            <div>
              <h2 class="section-title">{esc(b['title'])}</h2>
              <div class="title-accent"></div>
              <p><strong>From Amazon:</strong></p>
              <p><em>{esc(b['amazon_tagline'])}</em></p>
              {paras}
              <ul>
                {bullets}
              </ul>
              <p><em>{esc(b['amazon_closing'])}</em></p>
              <p><strong>{esc(b['approach_note'])}</strong></p>
              <p><strong>Downloadable Code:</strong> {esc(b['code_note'])}</p>
            </div>
          </div>
        </div>

        <div class="card">
          <h3>Other Books of Interest</h3>
          <ul class="citation-list" style="margin-bottom:0;">
            {others}
          </ul>
        </div>
      </div>
    </section>"""

    return layout(
        title="Books",
        description="Introductory Quantum Mechanics with MatLab and related electronic structure books.",
        active="books",
        prefix="..",
        body_html=body,
    )


def build_acknowledgements(pages: dict) -> str:
    ack = pages["acknowledgements"]
    contribs = "\n".join(f"<li>{esc(c)}</li>" for c in ack["contributors"])
    others = "\n".join(f"<li>{esc(c)}</li>" for c in ack["other_contributors"])
    support = "\n".join(f"<li>{esc(s)}</li>" for s in ack["research_supported_by"])

    body = f"""    <section class="page-header">
      <div class="container">
        <h1>Acknowledgements</h1>
        <p>Contributors, third-party packages, and funding agencies that made PARSEC possible.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="software-card">
          <h2 class="section-title">Contributors</h2>
          <div class="title-accent"></div>
          <p>{esc(ack['intro'])}</p>
          <ul class="citation-list">
            {contribs}
          </ul>
          <h3 style="color:var(--navy);margin-top:1.5rem;">Other Contributors</h3>
          <ul class="citation-list">
            {others}
          </ul>
          <p>{esc(ack['history_note'])}</p>
          <div style="display:flex;flex-wrap:wrap;gap:2rem;align-items:center;margin-top:1.5rem;">
            <div style="flex:1 1 260px;">
              <h3 style="color:var(--navy);margin-top:0;">Research Supported By</h3>
              <ul class="citation-list" style="margin-bottom:0;">
                {support}
              </ul>
            </div>
            <div>
              <img src="../{esc(ack['image'])}" alt="Real-space research graphic" style="border-radius:8px;border:1px solid var(--border);" />
            </div>
          </div>
        </div>
      </div>
    </section>"""

    return layout(
        title="Acknowledgements",
        description="Contributors and research funding acknowledgements for PARSEC.",
        active="",
        prefix="..",
        body_html=body,
    )


def build_404() -> str:
    body = """    <section class="page-header">
      <div class="container">
        <h1>Page Not Found</h1>
        <p>The requested page could not be found on real-space.org.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="card">
          <h3>Looking for PARSEC, NanoGW, or Pseudopotentials?</h3>
          <p>Use the links below to navigate the Real-Space portal.</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="./">Return Home</a>
            <a class="btn btn-secondary" href="./downloads/">Downloads</a>
            <a class="btn btn-secondary" href="./pseudopotentials/">Pseudopotentials</a>
            <a class="btn btn-secondary" href="./publications/">Publications</a>
          </div>
        </div>
      </div>
    </section>"""

    return layout(
        title="404 Not Found",
        description="Page not found.",
        active="",
        prefix=".",
        body_html=body,
    )


def write_page(rel_file: str, content: str) -> None:
    out = DIST_DIR / rel_file
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main() -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    pages = json.loads((DATA_DIR / "pages.json").read_text(encoding="utf-8"))
    developers = json.loads((DATA_DIR / "developers.json").read_text(encoding="utf-8"))
    publications = parse_bibtex_file(DATA_DIR / "publications.bib")

    # Copy static assets
    shutil.copytree(ASSETS_DIR / "images", DIST_DIR / "assets" / "images")
    shutil.copy2(SRC_DIR / "styles.css", DIST_DIR / "assets" / "styles.css")
    shutil.copy2(SRC_DIR / "site.js", DIST_DIR / "assets" / "site.js")
    shutil.copy2(DATA_DIR / "publications.bib", DIST_DIR / "assets" / "publications.bib")

    # Disable Jekyll on GitHub Pages
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # Render pages
    write_page("index.html", build_home(pages, len(publications)))
    write_page("developers/index.html", build_developers(developers))
    write_page("publications/index.html", build_publications(publications))
    write_page("downloads/index.html", build_downloads(pages))
    write_page("pseudopotentials/index.html", build_pseudopotentials(pages))
    write_page("books/index.html", build_books(pages))
    write_page("acknowledgements/index.html", build_acknowledgements(pages))
    write_page("404.html", build_404())

    print(f"Built static site in {DIST_DIR} ({len(publications)} pubs, {len(developers)} devs).")


if __name__ == "__main__":
    main()
