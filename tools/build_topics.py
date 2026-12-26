#!/usr/bin/env python3
"""Build the topic pages, the topics index and sitemap.xml.

    python3 tools/build_topics.py path/to/seed-topics.json

The JSON is the app's bundled topic export. Only the topics listed in
topics/pilot.json are published. Each page shows the teaser and the
"deeper" explanation with its sources; the simple version, the full
picture and the quiz stay in the app. Re-run after editing pilot.json or
when the app's content changes, and commit the output.
"""
import datetime as dt
import html
import json
import os
import sys

SITE = "https://howthingswork.app"
APP_URL = "https://apps.apple.com/app/id6767944916"
IMAGES = "https://htw-images.syd1.cdn.digitaloceanspaces.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_PAGES = ["", "about.html", "contact.html", "privacy-terms.html"]

e = html.escape

WORDMARK = ('<span class="word">HOW</span><span><span class="brace">{</span>'
            '<span class="slot">things</span><span class="brace">}</span></span><span class="word">WORK</span>')

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{title}</title>
<meta name="description" content="{description}"/>
<meta name="theme-color" content="#fcf9f4"/>
<!-- Smart App Banner: Safari on iOS shows a native install/open prompt -->
<meta name="apple-itunes-app" content="app-id=6767944916"/>
<meta property="og:type" content="{og_type}"/>
<meta property="og:title" content="{og_title}"/>
<meta property="og:description" content="{description}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:site_name" content="How {{things}} Work"/>
{og_image}<meta name="twitter:card" content="{card}"/>
<link rel="canonical" href="{url}"/>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'><text x='2' y='13' font-family='monospace' font-size='14' fill='%23154212'>{{</text></svg>"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link rel="stylesheet" href="/brand.v2.css"/>
<style>
  .topic-hero {{ width: 100%; height: auto; aspect-ratio: 3 / 2; object-fit: cover;
    border-radius: 18px; background: var(--cream-2); margin: 8px 0 28px; display: block; }}
  .app-cta {{ margin: 36px 0 28px; padding: 28px 32px; background: var(--cream-2); border-radius: 18px; }}
  .app-cta p {{ margin: 0 0 16px; }}
  .sources {{ font-size: 14.5px; padding-left: 18px; color: var(--ink-soft); }}
  .sources li {{ margin: 4px 0; }}
  .topic-list {{ list-style: none; padding: 0; margin: 24px 0; border-top: 1px solid var(--hairline-2); }}
  .topic-list li {{ border-bottom: 1px solid var(--hairline); padding: 16px 0; }}
  .topic-list a {{ font-size: 19px; color: var(--ink); }}
  .topic-list p {{ margin: 6px 0 0; font-size: 15px; color: var(--ink-soft); }}
  @media (max-width: 720px) {{ .app-cta {{ padding: 22px; }} }}
</style>
{jsonld}</head>
<body>

<nav class="nav">
  <div class="nav-left">
    <a href="/" class="wm" aria-label="Home">
      {wordmark}
    </a>
    <div class="nav-links">
      <a href="/topics/">Topics</a>
      <a href="/about.html">About</a>
      <a href="/contact.html">Contact</a>
    </div>
  </div>
  <div class="nav-right">
    <span class="free-pill">Free</span>
    <a href="{app}" class="btn btn-ink" target="_blank" rel="noopener">Get the app</a>
  </div>
</nav>

<main>
<section class="page">
"""

FOOT = """</section>
</main>

<footer class="ft" data-site-footer></footer>
<script src="/site.js" defer></script>

</body>
</html>
"""


def describe(text, limit=155):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text if text.endswith(".") else text + "."
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def paragraphs(text):
    return "\n".join(f"  <p>{e(p.strip())}</p>" for p in text.split("\n\n") if p.strip())


def head(**kw):
    kw.setdefault("og_image", "")
    kw.setdefault("jsonld", "")
    kw.setdefault("og_type", "website")
    kw.setdefault("card", "summary")
    return HEAD.format(wordmark=WORDMARK, app=APP_URL, **kw)


def topic_page(t, entry, by_slug, pilot_slugs):
    url = f"{SITE}/topics/{t['slug']}.html"
    title = entry["title"]
    desc = describe(t["teaser"])
    img = f"{IMAGES}/{t['heroImagePath']}" if t.get("heroImagePath") else None
    jsonld = {
        "@context": "https://schema.org", "@type": "Article", "headline": title,
        "description": desc, "dateModified": t["updatedAt"], "mainEntityOfPage": url,
        "publisher": {"@type": "Organization", "name": "How Things Work", "url": SITE},
    }
    if img:
        jsonld["image"] = img
    out = [head(
        title=e(f"{title} — How {{things}} Work"), description=e(desc), url=url,
        og_type="article", og_title=e(title), card="summary_large_image" if img else "summary",
        og_image=f'<meta property="og:image" content="{img}"/>\n' if img else "",
        jsonld='<script type="application/ld+json">' + json.dumps(jsonld).replace("</", "<\\/")
               + "</script>\n")]
    out.append(f'  <div class="page-eyebrow"><a href="/topics/">Topics</a> · {e(entry["short"])}</div>\n')
    out.append(f'  <h1 class="page-title">{e(title)}</h1>\n')
    out.append(f'  <p class="page-lede">{e(desc)}</p>\n')
    if img:
        out.append(f'  <img class="topic-hero" src="{img}" alt="" width="1536" height="1024" '
                   f'decoding="async" fetchpriority="high"/>\n')
    out.append("  <h2>How it works</h2>\n" + paragraphs(t["deeperContent"]) + "\n")
    out.append(
        '  <div class="app-cta">\n'
        f'    <p>The app has a simple version of this, the full picture, and a short quiz to check it stuck. '
        f'It also covers {len(by_slug) // 50 * 50}+ other everyday things. Free on iPhone and iPad.</p>\n'
        f'    <a href="{APP_URL}" class="btn btn-ink" target="_blank" rel="noopener">Get How {{things}} Work</a>\n'
        "  </div>\n")
    related = [s for s in t.get("relatedTopics", []) if s in pilot_slugs and s != t["slug"]]
    if related:
        out.append("  <h2>Related</h2>\n  <ul class=\"sources\">\n")
        for s in related:
            out.append(f'    <li><a class="inline" href="/topics/{s}.html">{e(pilot_slugs[s]["title"])}</a></li>\n')
        out.append("  </ul>\n")
    refs = [r for r in t.get("sourceRefs", []) if r.get("url", "").startswith("https://")]
    if refs:
        out.append("  <h2>Sources</h2>\n  <ul class=\"sources\">\n")
        for r in refs:
            out.append(f'    <li><a class="inline" href="{e(r["url"])}" target="_blank" rel="noopener nofollow">'
                       f'{e(r["title"])}</a> <span class="muted">({e(r["domain"])})</span></li>\n')
        out.append("  </ul>\n")
    out.append(FOOT)
    return "".join(out)


def index_page(entries, by_slug):
    url = f"{SITE}/topics/"
    out = [head(title="How things work: everyday explanations — How {things} Work",
                description="Plain-English explanations of how everyday things work: fridges, "
                            "heat pumps, GPS, Wi-Fi, solar panels and more.",
                url=url, og_title="How things work: everyday explanations")]
    out.append('  <div class="page-eyebrow">Topics</div>\n')
    out.append('  <h1 class="page-title">How everyday things <em>work</em>.</h1>\n')
    out.append('  <p class="page-lede">A few explanations from the app, written for curious people, '
               'not engineers. The app has hundreds more.</p>\n')
    out.append('  <ul class="topic-list">\n')
    for entry in entries:
        t = by_slug[entry["slug"]]
        out.append(f'    <li><a class="inline" href="/topics/{t["slug"]}.html">{e(entry["title"])}</a>'
                   f'<p>{e(describe(t["teaser"], 140))}</p></li>\n')
    out.append("  </ul>\n")
    out.append(FOOT)
    return "".join(out)


def sitemap(entries, by_slug):
    today = dt.date.today().isoformat()
    urls = [(f"{SITE}/{p}", None) for p in STATIC_PAGES] + [(f"{SITE}/topics/", today)]
    urls += [(f"{SITE}/topics/{x['slug']}.html", by_slug[x["slug"]]["updatedAt"][:10]) for x in entries]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, mod in urls:
        lines.append(f"  <url><loc>{loc}</loc>" + (f"<lastmod>{mod}</lastmod>" if mod else "") + "</url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    topics = json.load(open(sys.argv[1]))
    by_slug = {t["slug"]: t for t in topics}
    entries = json.load(open(os.path.join(ROOT, "topics", "pilot.json")))["topics"]
    pilot = {x["slug"]: x for x in entries}
    missing = [s for s in pilot if s not in by_slug or not by_slug[s].get("deeperContent")]
    if missing:
        sys.exit(f"not in the export or no deeper content: {', '.join(missing)}")
    for entry in entries:
        path = os.path.join(ROOT, "topics", f"{entry['slug']}.html")
        with open(path, "w") as f:
            f.write(topic_page(by_slug[entry["slug"]], entry, by_slug, pilot))
    with open(os.path.join(ROOT, "topics", "index.html"), "w") as f:
        f.write(index_page(entries, by_slug))
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write(sitemap(entries, by_slug))
    print(f"wrote {len(entries)} topic pages, topics/index.html and sitemap.xml")


if __name__ == "__main__":
    main()
