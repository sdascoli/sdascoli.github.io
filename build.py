#!/usr/bin/env python3
"""Render the site from data/*.json into static HTML. Stdlib only: `python3 build.py`."""
import hashlib
import html
import json
import math
import random
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SITE = json.loads((ROOT / "data/site.json").read_text())
DATA = json.loads((ROOT / "data/publications.json").read_text())
TOPICS = DATA["topics"]
PUBS = DATA["publications"]
FEATURED = sorted((p for p in PUBS if "featured" in p), key=lambda p: p["featured"]["order"])
OTHERS = sorted((p for p in PUBS if "featured" not in p), key=lambda p: p.get("date", str(p["year"])), reverse=True)
UPDATED = date.today()
e = html.escape

ACCENTS = {
    "spectrum": ("#4f8cff", "#ff8a3d"),
    "ember": ("#ff5a1f", "#ffc24b"),
    "volt": ("#2f6bff", "#3fd5ff"),
    "orchid": ("#b44bff", "#ff5fa8"),
}
DEVICE = {"EEG": "eeg", "MEG": "meg", "iEEG": "ieeg", "fMRI": "fmri", "fNIRS": "fnirs"}
OLD_SLUGS = {"d-2021-transformed": "transformed"}

ICONS = {
    "arrow": '<path d="M7 17 17 7M8 7h9v9"/>',
    "paper": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    "demo": '<circle cx="12" cy="12" r="9"/><path d="m10 8.5 5 3.5-5 3.5z"/>',
    "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
    "weights": '<path d="M12 2.5 20.5 7v10L12 21.5 3.5 17V7z"/><path d="M3.5 7 12 11.5 20.5 7M12 11.5v10"/>',
    "data": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13M4.5 12c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8"/>',
    "blog": '<path d="M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    "talk": '<rect x="9" y="2.5" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5v4"/>',
    "slides": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M12 16v4M8 21h8M7 12l3-3 2 2 4-4"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>',
    "cv": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M12 11v6M9.5 14.5 12 17l2.5-2.5"/>',
    "copy": '<rect x="8.5" y="8.5" width="12" height="12" rx="2"/><path d="M15.5 8.5V5.5a2 2 0 0 0-2-2h-8a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h3"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20.5 20.5-4.5-4.5"/>',
    "sun": '<circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.2M12 19.8V22M2 12h2.2M19.8 12H22M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>',
    "moon": '<path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11z"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h10"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "down": '<path d="M12 5v14M6 13l6 6 6-6"/>',
    "play": '<path d="M8 5.5v13l11-6.5z"/>',
    "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
}
BRANDS = {
    "github": ('0 0 16 16', 'M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z'),
    "x": ('0 0 24 24', 'M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z'),
    "linkedin": ('0 0 24 24', 'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.125 2.062 2.062 0 0 1 0 4.125zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z'),
    "bluesky": ('0 0 24 24', 'M12 10.8c-1.087-2.114-4.046-6.053-6.798-7.995C2.566.944 1.561 1.266.902 1.565.139 1.908 0 3.08 0 3.768c0 .69.378 5.65.624 6.479.815 2.736 3.713 3.66 6.383 3.364-3.912.58-7.387 2.005-2.83 7.078 5.013 5.19 6.87-1.113 7.823-4.308.953 3.195 2.05 9.271 7.733 4.308 4.267-4.308 1.172-6.498-2.74-7.078 2.67.297 5.568-.628 6.383-3.364.246-.828.624-5.79.624-6.478 0-.69-.139-1.861-.902-2.206-.659-.298-1.664-.62-4.3 1.24C16.046 4.748 13.087 8.687 12 10.8z'),
    "scholar": ('0 0 24 24', 'M5.242 13.769 0 9.5 12 0l12 9.5-5.242 4.269C17.548 11.249 14.978 9.5 12 9.5c-2.977 0-5.548 1.748-6.758 4.269zM12 10a7 7 0 1 0 0 14 7 7 0 0 0 0-14z'),
}


def icon(name, cls="i"):
    if name in BRANDS:
        vb, d = BRANDS[name]
        return f'<svg class="{cls} brand" viewBox="{vb}" aria-hidden="true"><path d="{d}"/></svg>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def clean_name(n):
    n = re.sub(r"\s*\([^)]*\)", "", n).strip()
    return re.sub(r"\.\s+-", ".-", n)


def abbr(n):
    toks = clean_name(n).split()
    if len(toks) < 2:
        return n
    given, i = [toks[0]], 1
    while i < len(toks) - 1 and (len(toks[i]) <= 2 or toks[i].endswith(".")):
        given.append(toks[i]); i += 1
    ini = []
    for g in given:
        parts = [p for p in re.split(r"-", g) if p]
        ini.append("-".join(p[0] + "." for p in parts) if not g.endswith(".") or "-" in g else g)
    return " ".join(ini) + " " + " ".join(toks[i:])


def is_me(n):
    return "Ascoli" in n


def fmt_author(n, short=True, star=False):
    s = e(abbr(n) if short else clean_name(n)) + ("<sup>*</sup>" if star else "")
    return f'<b class="me">{s}</b>' if is_me(n) else s


def authors_short(p, k=3):
    au, co = p["authors"], p.get("colead", 0)
    idx = list(range(min(k, len(au))))
    me = next((i for i, a in enumerate(au) if is_me(a)), None)
    if me is not None and me not in idx:
        idx.append(me)
    if len(au) - 1 not in idx and len(au) > k:
        idx.append(len(au) - 1)
    out, prev = [], -1
    for i in idx:
        if i != prev + 1:
            out.append('<span class="gap">…</span>')
        out.append(fmt_author(au[i], star=i < co))
        prev = i
    return ", ".join(out)


def authors_full(p):
    co = p.get("colead", 0)
    s = ", ".join(fmt_author(a, short=False, star=i < co) for i, a in enumerate(p["authors"]))
    return s + (' <span class="muted">(* co-led)</span>' if co else "")


def bibtex(p):
    first = clean_name(p["authors"][0]).split()[-1].lower()
    first = re.sub(r"[^a-z]", "", first.replace("é", "e").replace("è", "e"))
    word = re.sub(r"[^a-z]", "", (p.get("short") or p["title"]).split()[0].lower())
    key = p.get("bibkey") or f"{first}{p['year']}{word}"
    authors = " and ".join(clean_name(a) for a in p["authors"])
    fields = [("title", p.get("bibtitle") or p["title"]), ("author", authors)]
    v = p["venue"]
    if p.get("arxiv"):
        fields.append(("journal", f"arXiv preprint arXiv:{p['arxiv']}") if "arXiv" in v else ("booktitle", v))
    elif "arXiv:" in v:
        fields.append(("journal", f"arXiv preprint {v}"))
    else:
        fields.append(("note", v))
    fields.append(("year", str(p["year"])))
    url = next((l["url"] for l in p["links"] if l.get("kind") == "paper"), None)
    if url:
        fields.append(("url", url))
    typ = p.get("bibtype") or ("article" if p.get("arxiv") and "arXiv" in v else "inproceedings")
    body = ",\n".join(f"  {k:<7}= {{{val}}}" for k, val in fields)
    return f"@{typ}{{{key},\n{body}\n}}"


def glyph(seed_text, hue):
    """A small deterministic 'brain signature' trace, unique per paper."""
    rnd = random.Random(int(hashlib.md5(seed_text.encode()).hexdigest()[:8], 16))
    w, h, n = 300, 40, 90
    f = [rnd.uniform(0.6, 2.2), rnd.uniform(2.5, 6), rnd.uniform(7, 13)]
    a = [rnd.uniform(0.35, 0.7), rnd.uniform(0.15, 0.35), rnd.uniform(0.05, 0.15)]
    ph = [rnd.uniform(0, 6.28) for _ in f]
    spike = rnd.uniform(0.25, 0.8)
    pts = []
    for i in range(n):
        x = i / (n - 1)
        y = sum(ai * math.sin(2 * math.pi * fi * x + pi) for ai, fi, pi in zip(a, f, ph))
        y += 1.1 * math.exp(-((x - spike) / 0.025) ** 2) - 0.6 * math.exp(-((x - spike - 0.05) / 0.03) ** 2)
        y += rnd.uniform(-0.06, 0.06)
        pts.append((x * w, h / 2 - y * h / 4.2))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    sx, sy = pts[int(spike * (n - 1))]
    return (f'<svg class="glyph" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true" style="--h:{hue}">'
            f'<path class="glyph-base" d="M0 {h/2} H{w}"/><path class="glyph-line" pathLength="100" d="{d}"/>'
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="2.4"/></svg>')


def link_pills(links, cls="pill"):
    out = []
    for l in links:
        kind = l.get("kind", "paper")
        ext = l["url"].startswith("http")
        attrs = ' target="_blank" rel="noopener"' if ext else ""
        out.append(f'<a class="{cls}" href="{e(l["url"])}"{attrs}>{icon(kind if kind in ICONS else "paper")}'
                   f'<span>{e(l["label"])}</span></a>')
    return "".join(out)


def split_title(p):
    t, s = p["title"], p.get("short")
    if s and t.lower().startswith(s.lower() + ":"):
        return s, t[len(s) + 1:].strip()
    if s:
        return s, t
    return t, ""


# ---------- sections ----------

def hero():
    s = SITE
    socials = "".join(f'<a class="social" href="{e(l["url"])}" target="_blank" rel="noopener me" aria-label="{e(l["label"])}" '
                      f'title="{e(l["label"])}">{icon(l["icon"])}</a>' for l in s["links"])
    latest = FEATURED[0]
    return f"""
<header class="hero" id="top">
  <canvas class="signals" aria-hidden="true"></canvas>
  <div class="hero-inner wrap">
    <div class="hero-copy">
      <p class="overline" data-reveal><span class="live"></span>{e(s["role"])} <span class="sep">/</span> {e(s["org"])} <span class="sep">/</span> {e(s["location"])}</p>
      <h1 class="hero-name" data-reveal>Stéphane <em>d'Ascoli</em></h1>
      <p class="tagline" data-reveal aria-label="{e(s["tagline"])}"><span class="decode" data-text="{e(s["tagline"])}">{e(s["tagline"])}</span></p>
      <p class="decode-status mono" aria-hidden="true" data-reveal><span class="cursor"></span><span class="status-text">decoding from 21 channels</span><span class="cer"></span></p>
      <p class="hero-bio" data-reveal>{e(s["bio"][0])}</p>
      <div class="hero-actions" data-reveal>
        <a class="btn btn-primary" href="#work">{icon("down")}<span>Selected work</span></a>
        <a class="btn" href="#publications"><span>All publications</span></a>
        <a class="btn" href="{e(s["cv"])}" target="_blank" rel="noopener">{icon("cv")}<span>CV</span></a>
      </div>
      <div class="socials" data-reveal>{socials}</div>
    </div>
    <aside class="hero-side" data-reveal>
      <figure class="portrait">
        <div class="portrait-ring" aria-hidden="true"></div>
        <img src="assets/img/portrait.webp" alt="Portrait of Stéphane d'Ascoli" width="720" height="721" fetchpriority="high">
      </figure>
      <a class="news" href="#work">
        <span class="news-tag mono">New</span>
        <span class="news-text"><b>Universal Brain Model</b> &amp; <b>Brain Perception Decoder</b> are out</span>
        {icon("arrow")}
      </a>
    </aside>
  </div>
  <a class="scroll-cue mono" href="#work" aria-label="Scroll to selected work"><span>scroll</span><i></i></a>
</header>"""


def keyboard_demo(p):
    d = p["featured"]["demo"]
    rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
    keys = "".join('<div class="kb-row">' + "".join(f'<span class="key" data-k="{c}">{c}</span>' for c in r) + "</div>" for r in rows)
    keys += '<div class="kb-row"><span class="key space" data-k=" "></span></div>'
    return f"""<div class="kbd-demo" data-typed="{e(d["typed"])}" data-decoded="{e(d["decoded"])}" role="img"
      aria-label="Animation: a sentence typed on a keyboard and the sentence decoded from MEG brain activity">
      <svg class="kbd-trace" viewBox="0 0 600 70" preserveAspectRatio="none" aria-hidden="true"><path d=""/></svg>
      <div class="kbd-lines mono">
        <div><span class="lbl">typed</span><span class="typed"></span><span class="caret"></span></div>
        <div><span class="lbl">decoded</span><span class="decoded"></span></div>
      </div>
      <div class="kb">{keys}</div>
      <span class="kbd-chip mono">MEG · non-invasive</span>
    </div>"""


def featured_card(p, span):
    f = p["featured"]
    a1, a2 = ACCENTS[f["accent"]]
    name, sub = split_title(p)
    if p["id"] == "brain2qwerty":
        sub = "Decoding typed sentences from non-invasive brain recordings"
    main_link = next((l["url"] for l in p["links"] if l.get("kind") == "demo"), p["links"][0]["url"])
    if f["visual"] == "keyboard":
        visual = keyboard_demo(p)
    elif f.get("video"):
        v = f["video"]
        vw, vh = (x.strip() for x in v["ratio"].split("/"))
        visual = (f'<a class="fcard-visual plate dark video" href="{e(main_link)}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">'
                  f'<video muted loop playsinline preload="none" poster="{v["poster"]}" width="{vw}" height="{vh}" data-autoplay>'
                  f'<source src="{v["src"]}" type="video/mp4"><source src="{v["src"][:-4]}.webm" type="video/webm"></video></a>')
    else:
        vw, vh = (x.strip() for x in f["visual_ratio"].split("/"))
        visual = (f'<a class="fcard-visual plate" href="{e(main_link)}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">'
                  f'<img src="{f["visual"]}" alt="" width="{vw}" height="{vh}" loading="lazy" decoding="async"></a>')
    tags = "".join(f'<li class="tag {("dev-" + DEVICE[t]) if t in DEVICE else ""}">{e(t)}</li>' for t in f["tags"])
    stats = "".join(f'<div class="stat"><b>{e(s["value"])}</b><span>{e(s["label"])}</span></div>' for s in f["stats"])
    comp = ""
    if p.get("companions"):
        comp = '<ul class="companions">' + "".join(
            f'<li><a href="{e(c["url"])}" target="_blank" rel="noopener" title="{e(c["title"])}"><span class="mono">{e(c["note"].split(" · ")[0])}</span>'
            f'<span class="ct">{e(c["note"].split(" · ")[1])}</span>{icon("arrow")}</a></li>' for c in p["companions"]) + "</ul>"
    links = [l for l in p["links"] if not (p.get("companions") and l.get("kind") == "paper")]
    return f"""
<article class="fcard span-{span} acc-{f["accent"]}" id="pub-{p["id"]}" style="--a1:{a1};--a2:{a2}" data-reveal>
  <div class="fcard-visual-wrap">{visual}</div>
  <div class="fcard-body">
    <div class="fcard-meta mono"><span class="kicker">{e(f["kicker"])}</span><span>{p["year"]} · {e(p["venue"])}</span></div>
    <h3 class="fcard-title">{e(name)}</h3>
    {f'<p class="fcard-sub">{e(sub)}</p>' if sub else ''}
    <p class="fcard-pitch">{e(f["pitch"])}</p>
    <ul class="tags">{tags}</ul>
    <div class="stats">{stats}</div>
    {comp}
    <p class="fcard-authors">{authors_short(p, k=4)}</p>
    <div class="pills">{link_pills(links)}</div>
  </div>
</article>"""


def featured():
    spans = [7, 5, 5, 7]
    cards = "".join(featured_card(p, s) for p, s in zip(FEATURED, spans))
    return f"""
<section class="section" id="work">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <span class="num mono">01</span>
      <h2>Selected <em>work</em></h2>
      <p class="lede">Four recent projects with my colleagues in the Brain &amp; AI team at Meta FAIR: models that read, predict and decode the human brain.</p>
    </div>
    <div class="bento">{cards}</div>
  </div>
</section>"""


def pub_card(p):
    t = TOPICS[p["topic"]]
    img = p.get("image")
    badge = f'<span class="badge">{e(p["badge"])}</span>' if p.get("badge") else ""
    search = " ".join([p["title"], p.get("short", ""), p["venue"], t["label"], " ".join(p["authors"]), str(p["year"])]).lower()
    figure = (f'<figure class="pcard-fig plate"><img src="assets/img/pubs/{img}.webp" alt="" loading="lazy" decoding="async"></figure>'
              if img else "")
    short = f'<span class="pcard-short">{e(p["short"])}</span>' if p.get("short") else ""
    return f"""
<article class="pcard" id="pub-{p["id"]}" data-topic="{p["topic"]}" data-search="{e(search)}" style="--h:{t["hue"]}">
  <button class="pcard-head" aria-expanded="false" aria-controls="more-{p["id"]}">
    <span class="pcard-top mono"><span class="dot"></span>{e(t["label"])}</span>
    {glyph(p["id"], t["hue"])}
    {short}
    <span class="pcard-title">{e(p["title"])}</span>
    <span class="pcard-venue mono">{e(p["venue"])}{badge}</span>
    <span class="pcard-authors">{authors_short(p)}</span>
    <span class="pcard-toggle" aria-hidden="true">{icon("plus")}</span>
  </button>
  <div class="pcard-more" id="more-{p["id"]}" role="region">
    <div class="pcard-more-inner">
      <div class="pcard-detail{' has-fig' if img else ''}">
        {figure}
        <div class="pcard-text">
          <p class="abstract">{e(p["abstract"])}</p>
          <p class="authors-full">{authors_full(p)}</p>
          <div class="pills">{link_pills(p["links"])}<button class="pill pill-ghost copy-bib" type="button">{icon("copy")}<span>BibTeX</span></button></div>
          <pre class="bib" hidden>{e(bibtex(p))}</pre>
        </div>
      </div>
    </div>
  </div>
</article>"""


def publications():
    counts = {}
    for p in OTHERS:
        counts[p["topic"]] = counts.get(p["topic"], 0) + 1
    chips = f'<button class="chip active" data-filter="all" aria-pressed="true">All <span>{len(OTHERS)}</span></button>'
    chips += "".join(f'<button class="chip" data-filter="{k}" aria-pressed="false" style="--h:{v["hue"]}"><i></i>{e(v["label"])} <span>{counts[k]}</span></button>'
                     for k, v in TOPICS.items() if counts.get(k))
    years = {}
    for p in OTHERS:
        years.setdefault(p["year"], []).append(p)
    groups = "".join(f"""
    <div class="year-group" data-year="{y}">
      <div class="year-rail"><span class="year">{y}</span></div>
      <div class="pub-grid">{''.join(pub_card(p) for p in ps)}</div>
    </div>""" for y, ps in sorted(years.items(), reverse=True))
    first, last = min(years), max(years)
    return f"""
<section class="section" id="publications">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <span class="num mono">02</span>
      <h2>More <em>publications</em></h2>
      <p class="lede">{len(OTHERS)} more papers, {first}–{last}: from the statistical physics of deep learning and symbolic regression to NeuroAI. Click a card to expand it. Full record on <a href="https://scholar.google.com/citations?user=2GcqQgYAAAAJ&amp;hl=en" target="_blank" rel="noopener">Google Scholar</a>.</p>
    </div>
    <div class="toolbar" data-reveal>
      <div class="chips" role="group" aria-label="Filter by topic">{chips}</div>
      <label class="search">{icon("search")}<input type="search" placeholder="Search papers, authors, venues…" aria-label="Search publications"><kbd>/</kbd></label>
    </div>
    <div class="pubs">{groups}
      <p class="empty" hidden>No paper matches this search.</p>
    </div>
  </div>
</section>"""


def about():
    s = SITE
    tl = "".join(f'<li data-reveal><span class="when mono">{e(t["when"])}</span><span class="what">{e(t["what"])}</span><span class="where">{e(t["where"])}</span></li>' for t in s["timeline"])
    return f"""
<section class="section" id="about">
  <div class="wrap about">
    <div class="section-head" data-reveal>
      <span class="num mono">03</span>
      <h2>Path</h2>
    </div>
    <div class="about-grid">
      <div class="about-text" data-reveal>
        <p class="big">{e(s["bio"][1])}</p>
        <p>Outside work, I love communicating about science (I wrote a few books for the general public), playing the clarinet and travelling very far on my bicycle.</p>
        <div class="pills"><a class="pill" href="{e(s["cv"])}" target="_blank" rel="noopener">{icon("cv")}<span>Download CV</span></a>
        <a class="pill" href="{e(s["thesis"])}" target="_blank" rel="noopener">{icon("paper")}<span>PhD thesis</span></a></div>
      </div>
      <ol class="timeline">{tl}</ol>
    </div>
  </div>
</section>"""


def outreach():
    s = SITE
    books = []
    for b in s["books"]:
        cover = (f'<img src="{b["cover"]}" alt="Cover of {e(b["title"])}" loading="lazy" decoding="async">' if b.get("cover") else
                 f'<div class="cover-made" style="--c:{b.get("hue", "#333")}"><svg viewBox="0 0 100 100" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width=".8">'
                 f'<ellipse cx="50" cy="50" rx="38" ry="13"/><ellipse cx="50" cy="50" rx="38" ry="13" transform="rotate(60 50 50)"/>'
                 f'<ellipse cx="50" cy="50" rx="38" ry="13" transform="rotate(120 50 50)"/></g><circle cx="50" cy="50" r="4" fill="currentColor"/></svg>'
                 f'<span class="cm-title">{e(b["title"])}</span><span class="cm-pub mono">{e(b["publisher"])}</span></div>')
        extra = f' · <a href="{e(b["extra"]["url"])}" target="_blank" rel="noopener">{e(b["extra"]["label"])}</a>' if b.get("extra") else ""
        books.append(f'<article class="book" data-reveal><a class="cover" href="{e(b["url"])}" target="_blank" rel="noopener">{cover}</a>'
                     f'<h4><a href="{e(b["url"])}" target="_blank" rel="noopener">{e(b["title"])}</a></h4>'
                     f'<p class="muted">{e(b["note"])}</p><p class="mono small">{b["year"]} · {e(b["publisher"])}{extra}</p></article>')
    media = "".join(f'<li data-reveal><a href="{e(m["url"])}" target="_blank" rel="noopener"><span class="kind mono">{e(m["kind"])}</span>'
                    f'<span class="mt">{e(m["title"])}</span><span class="mw">{e(m["where"])}</span><span class="my mono">{m["year"]}</span>{icon("arrow")}</a></li>'
                    for m in s["media"])
    return f"""
<section class="section" id="outreach">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <span class="num mono">04</span>
      <h2>Science for <em>everyone</em></h2>
      <p class="lede">Books, podcasts and videos for the general public, mostly in French.</p>
    </div>
    <div class="books">{''.join(books)}</div>
    <ul class="media-list">{media}</ul>
  </div>
</section>"""


def yt(v):
    return (f'<figure class="yt-item"><button class="yt" type="button" data-id="{v["id"]}" aria-label="Play video: {e(v["title"])}" '
            f'style="background-image:url(assets/img/yt/{v["id"]}.webp)"><span class="yt-play">{icon("play")}</span></button>'
            f'<figcaption>{e(v["title"])}</figcaption></figure>')


def life():
    m, t = SITE["music"], SITE["travel"]
    music = "".join(yt(v) for v in m["videos"])
    travel = "".join(yt(v) for v in t["videos"])
    return f"""
<section class="section" id="life">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <span class="num mono">05</span>
      <h2>Off the <em>clock</em></h2>
    </div>
    <div class="life-grid">
      <div class="life-card travel" data-reveal>
        <div class="route" aria-hidden="true"><span class="mono">0°13′ S</span><i></i><span class="mono">53°09′ S</span></div>
        <div>
          <p class="mono kicker">{icon("pin")} {e(t["when"])}</p>
          <h3>{e(t["title"])}</h3>
          <p>{e(t["text"])}</p>
          <a class="pill" href="{e(t["story"])}" target="_blank" rel="noopener">{icon("arrow")}<span>Follow the trip on Polarsteps</span></a>
        </div>
        <div class="yt-grid three">{travel}</div>
      </div>
      <div class="life-card music" data-reveal>
        <p class="mono kicker">Clarinet</p>
        <h3>Music</h3>
        <p>{e(m["intro"])}</p>
        <div class="yt-grid">{music}</div>
      </div>
    </div>
  </div>
</section>"""


def footer():
    s = SITE
    socials = "".join(f'<a class="social" href="{e(l["url"])}" target="_blank" rel="noopener me" aria-label="{e(l["label"])}">{icon(l["icon"])}</a>' for l in s["links"])
    return f"""
<footer class="footer">
  <svg class="footer-wave" viewBox="0 0 1200 60" preserveAspectRatio="none" aria-hidden="true"><path d=""/></svg>
  <div class="wrap footer-inner">
    <div>
      <p class="footer-name">Stéphane d'Ascoli</p>
      <a class="footer-mail" href="mailto:stephane.dascoli@gmail.com">stephane.dascoli@gmail.com {icon("arrow")}</a>
    </div>
    <div class="footer-side">
      <div class="socials">{socials}</div>
      <p class="mono small muted">© {UPDATED.year} Stéphane d'Ascoli · Updated {UPDATED.strftime("%B %Y")}</p>
    </div>
  </div>
</footer>"""


def nav():
    return f"""
<a class="skip" href="#work">Skip to content</a>
<nav class="nav" aria-label="Main">
  <div class="wrap nav-inner">
    <a class="logo" href="#top" aria-label="Stéphane d'Ascoli, home"><span class="logo-mark">S<em>d</em>A</span><span class="logo-pulse"></span></a>
    <div class="nav-links" id="nav-links">
      <a href="#work">Work</a><a href="#publications">Publications</a><a href="#about">Path</a><a href="#outreach">Outreach</a><a href="#life">Life</a>
      <a class="nav-cv" href="{e(SITE["cv"])}" target="_blank" rel="noopener">CV</a>
    </div>
    <div class="nav-tools">
      <button class="icon-btn theme-toggle" type="button" aria-label="Toggle dark mode">{icon("sun", "i sun")}{icon("moon", "i moon")}</button>
      <button class="icon-btn menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav-links">{icon("menu")}</button>
    </div>
  </div>
</nav>"""


def head(title, desc, canonical):
    s = SITE
    ld = {"@context": "https://schema.org", "@type": "Person", "name": s["name"], "url": s["url"], "jobTitle": s["role"],
          "worksFor": {"@type": "Organization", "name": "Meta FAIR"}, "image": s["url"] + "assets/img/portrait.jpg",
          "sameAs": [l["url"] for l in s["links"] if l["url"].startswith("http")],
          "alumniOf": ["École Normale Supérieure", "EPFL"]}
    return f"""<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#07080b" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f4f1ea" media="(prefers-color-scheme: light)">
<meta property="og:type" content="website"><meta property="og:url" content="{canonical}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{s["url"]}assets/img/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@stephanedascoli">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="assets/img/portrait.jpg">
<link rel="preload" href="assets/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/site.css?v={UPDATED.isoformat()}">
<script>document.documentElement.classList.replace('no-js','js');try{{var t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>"""


def page():
    desc = ("Stéphane d'Ascoli is a Research Scientist at Meta FAIR (Brain & AI, Paris), building AI models that read, "
            "predict and decode human brain activity: TRIBE v2, Brain2Qwerty, Universal Brain Model, Brain Perception Decoder.")
    return (head("Stéphane d'Ascoli · Research Scientist, Meta FAIR", desc, SITE["url"]) + "\n<body>" + nav() + hero()
            + "<main>" + featured() + publications() + about() + outreach() + life() + "</main>" + footer()
            + f'\n<script src="assets/js/site.js?v={UPDATED.isoformat()}" defer></script>\n</body>\n</html>\n')


def not_found():
    return (head("Lost signal · Stéphane d'Ascoli", "Page not found.", SITE["url"] + "404.html").replace('href="assets/', 'href="/assets/')
            + """
<body class="lost"><main class="lost-main wrap">
<p class="mono overline"><span class="live"></span>404 · signal lost</p>
<h1 class="hero-name">This page was <em>not decoded</em>.</h1>
<p class="hero-bio">The page you are looking for has moved, or never existed.</p>
<div class="hero-actions"><a class="btn btn-primary" href="/">Back to the homepage</a></div>
</main></body></html>
""")


def redirect(target):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting…</title>'
            f'<link rel="canonical" href="{SITE["url"]}{target}"><meta http-equiv="refresh" content="0; url=/{target}">'
            f'<meta name="robots" content="noindex"></head><body><a href="/{target}">Redirecting…</a></body></html>\n')


def main():
    (ROOT / "index.html").write_text(page())
    (ROOT / "404.html").write_text(not_found())
    ids = {p["id"] for p in PUBS}
    for d in (ROOT / "publication").iterdir():
        if not d.is_dir():
            continue
        slug = OLD_SLUGS.get(d.name, d.name)
        target = f"#pub-{slug}" if slug in ids else "#publications"
        (d / "index.html").write_text(redirect(target))
    (ROOT / "publication/index.html").write_text(redirect("#publications"))
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{SITE["url"]}</loc><lastmod>{UPDATED.isoformat()}</lastmod></url>\n</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}sitemap.xml\n")
    print(f"built index.html: {len(FEATURED)} featured, {len(OTHERS)} publications")


if __name__ == "__main__":
    main()
