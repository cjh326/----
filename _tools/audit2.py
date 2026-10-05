# -*- coding: utf-8 -*-
"""Second-layer audit: a11y, internal linking, mobile, schema gaps, i18n."""
import os, re, json, collections

ROOT = r"E:/DESK/工具/工具网站"
SKIP = {"_tools", ".git", ".workbuddy", "_backup"}

def rd(p):
    return open(p, "rb").read().decode("utf-8", "ignore")

files = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith(".html"):
            files.append(os.path.join(dp, f))
files.sort()

W = []
def w(x): W.append(str(x))

# ---------- sitemap coverage ----------
sm = rd(os.path.join(ROOT, "sitemap.xml"))
locs = re.findall(r"<loc>([^<]+)</loc>", sm)
sm_paths = set()
for l in locs:
    path = l.replace("https://www.toolifyhub.site", "").strip("/")
    sm_paths.add(path if path else ".")
sm_lastmod = len(re.findall(r"<lastmod>", sm))
w("### sitemap: urls=%d lastmod=%d" % (len(locs), sm_lastmod))
# which pages are in sitemap?
page_paths = set()
for p in files:
    rel = os.path.relpath(p, ROOT).replace("\\", "/")
    page_paths.add(os.path.dirname(rel) if os.path.dirname(rel) else ".")
miss_sm = sorted(page_paths - sm_paths)
extra_sm = sorted(sm_paths - page_paths)
w("pages not in sitemap: %s" % (miss_sm or "none"))
w("sitemap entries with no page: %s" % (extra_sm or "none"))

# ---------- robots.txt ----------
w("### robots.txt")
rb = rd(os.path.join(ROOT, "robots.txt"))
for line in rb.splitlines():
    if line.strip(): w("  " + line)

# ---------- per-page a11y / structure / i18n ----------
a11y_rows = []
internal_links = []
for p in files:
    rel = os.path.relpath(p, ROOT).replace("\\", "/")
    s = rd(p)
    aria = len(re.findall(r"aria-[a-z]+=", s))
    labels = len(re.findall(r"<label\b", s))
    label_for = len(re.findall(r"<label[^>]*\bfor=", s))
    inputs = len(re.findall(r"<input\b", s))
    btn = len(re.findall(r"<button\b", s))
    title_attr = len(re.findall(r"\btitle=\"", s))
    skip = 'class="skip-link"' in s
    nav = len(re.findall(r"<nav\b", s))
    header = "<header" in s
    footer = "<footer" in s
    mainid = 'id="main"' in s
    table = len(re.findall(r"<table\b", s))
    details = len(re.findall(r"<details\b", s))
    lang_en = re.search(r'<html[^>]*\blang=["\']([^"\']+)', s)
    lang_en = lang_en.group(1) if lang_en else ""
    # internal links (relative)
    links = []
    for u in re.findall(r'href=["\']([^"\']+)["\']', s):
        if u.startswith(("http", "//", "mailto:", "#", "tel:", "data:")): continue
        links.append(u)
    internal_links.append((rel, len(links)))
    # language switch JS
    langbtn = ('lang-btn' in s, 'art-en' in s, 'art-zh' in s)
    # currency / date hints
    a11y_rows.append(dict(rel=rel, aria=aria, labels=labels, label_for=label_for,
        inputs=inputs, btn=btn, title_attr=title_attr, skip=skip, nav=nav,
        header=header, footer=footer, mainid=mainid, table=table, details=details,
        lang=lang_en, langbtn=langbtn, links=len(links)))

w("### a11y summary")
w("  pages w/o skip-link: %d" % sum(1 for r in a11y_rows if not r["skip"]))
w("  pages w/o <main id=main>: %d" % sum(1 for r in a11y_rows if not r["mainid"]))
w("  pages w/o <nav>: %d" % sum(1 for r in a11y_rows if not r["nav"]))
w("  pages w/o <header>: %d" % sum(1 for r in a11y_rows if not r["header"]))
w("  pages w/o <footer>: %d" % sum(1 for r in a11y_rows if not r["footer"]))
w("  total aria-* attrs: %d across %d pages" % (sum(r["aria"] for r in a11y_rows), len(a11y_rows)))
w("  labels=%d label[for]=%d inputs=%d buttons=%d" % (
    sum(r["labels"] for r in a11y_rows), sum(r["label_for"] for r in a11y_rows),
    sum(r["inputs"] for r in a11y_rows), sum(r["btn"] for r in a11y_rows)))
w("  pages with <table> (mobile risk): %d, max tables/page=%d" % (
    sum(1 for r in a11y_rows if r["table"]), max(r["table"] for r in a11y_rows)))
w("  html lang values: %s" % str(collections.Counter(r["lang"] for r in a11y_rows)))
w("  lang-btn present / art-en / art-zh: %d / %d / %d" % (
    sum(1 for r in a11y_rows if r["langbtn"][0]), sum(1 for r in a11y_rows if r["langbtn"][1]),
    sum(1 for r in a11y_rows if r["langbtn"][2])))

w("### internal links per page (tool + scenario pages)")
il = sorted(internal_links, key=lambda x: x[1])
w("  min=%d max=%d avg=%.1f" % (il[0][1], il[-1][1], sum(x[1] for x in il)/len(il)))
w("  lowest 8: %s" % [(a, b) for a, b in il[:8]])
w("  highest 3: %s" % [(a, b) for a, b in il[-3:]])

# ---------- schema gaps ----------
w("### schema gaps")
need = ["Organization", "Person", "author", "datePublished", "dateModified",
        "SearchAction", "HowTo", "SoftwareApplication", "ImageObject", "aggregateRating"]
for n in need:
    cnt = 0
    for p in files:
        if n in rd(p): cnt += 1
    w("  %-20s in %d pages" % (n, cnt))

# ---------- i18n: chinese leakage in default (en) view ----------
w("### chinese in static markup (outside .art-zh) — sample")
CJK = re.compile(r"[\u4e00-\u9fff]")
leak = []
for p in files:
    rel = os.path.relpath(p, ROOT).replace("\\", "/")
    s = rd(p)
    body = re.sub(r"<script[\s\S]*?</script>", " ", s, flags=re.I)
    body = re.sub(r"<style[\s\S]*?</style>", " ", body, flags=re.I)
    # remove art-zh blocks roughly: they are divs; use a coarse split
    # find the zh article block by class art-zh ... till next art-en or end
    n_all = len(CJK.findall(body))
    leak.append((rel, n_all))
for a, b in sorted(leak, key=lambda x: -x[1])[:12]:
    w("  %4d CJK chars  %s" % (b, a))

# ---------- date / currency localization ----------
w("### localization hints")
for pat, name in [(r"\bMM/DD/YYYY\b", "MM/DD/YYYY"), (r"\bDD/MM/YYYY\b", "DD/MM/YYYY"),
                  (r"\bUSD\b", "USD"), (r"\bEUR\b|\bGBP\b|\bAUD\b|\bCAD\b", "other currencies"),
                  (r"toLocaleDateString", "toLocaleDateString"),
                  (r"toLocaleString", "toLocaleString"),
                  (r"Intl\.NumberFormat", "Intl.NumberFormat"),
                  (r"navigator\.language", "navigator.language")]:
    c = sum(1 for p in files if re.search(pat, rd(p)))
    w("  %-20s %d pages" % (name, c))

print("\n".join(W))
