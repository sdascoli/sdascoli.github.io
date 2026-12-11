# sdascoli.github.io

Personal website of Stéphane d'Ascoli. Plain HTML/CSS/JS, no framework; GitHub Pages serves the repo root as is.

## Edit

- `data/publications.json`: papers. A paper with a `featured` block becomes a large card (order, accent, visual, pitch, stats); every other paper becomes a compact expandable card, grouped by year and filtered by `topic`.
- `data/site.json`: bio, links, timeline, books, talks, music and travel.
- `assets/css/site.css`, `assets/js/site.js`: design and interactions.

Then rebuild and preview:

```bash
python3 build.py            # writes index.html, 404.html, sitemap.xml, robots.txt, old-URL redirects
python3 -m http.server 8000 # open http://localhost:8000
```

Images live in `assets/img/` (WebP), fonts are self-hosted subsets in `assets/fonts/`.
