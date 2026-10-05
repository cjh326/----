# -*- coding: utf-8 -*-
"""Read-only site audit: SEO + overseas UX. Writes nothing to the site."""
import os, re, json, collections, sys

ROOT = r"E:/DESK/工具/工具网站"
SKIP = {"_tools", ".git", ".workbuddy", "_backup", "node_modules"}

def rd(p):
    for k in range(5):
        try:
            return open(p, "rb").read().decode("utf-8", "ignore")
        except OSError:
            import time; time.sleep(0.2 * (k + 1))
    return ""

files = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith(".html"):
            files.append(os.path.join(dp, f))
files.sort()

TITLE_RE = re.compile(r"<title[^>]*>([\s\S]*?)</title>", re.I)
DESC_RE = re.compile(r'<meta\s+name=["\']description["\']\s+content=["\']([\s\S]*?)["\']', re.I)
CANON_RE = re.compile(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)["\']', re.I)
ROBOTS_RE = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\']([^"\']+)["\']', re.I)
H1_RE = re.compile(r"<h1[^>]*>([\s\S]*?)</h1>", re.I)
H2_RE = re.compile(r"<h2[^>]*>([\s\S]*?)</h2>", re.I)
LD_RE = re.compile(r'<script[^>]*application/ld\+json[^>]*>([\s\S]*?)</script>', re.I)
IMG_RE = re.compile(r"<img\b[^>]*>", re.I)
LINK_RE = re.compile(r'(?:href|src)=["\']([^"\']+)["\']', re.I)
SCRIPT_INLINE = re.compile(r"<script(?![^>]*\bsrc=)(?![^>]*application/(?:ld\+json|json))[^>]*>([\s\S]*?)</script>", re.I)
CSS_INLINE = re.compile(r"<style[^>]*>([\s\S]*?)</style>", re.I)

rows = []
ld_types = collections.Counter()
ext_hosts = collections.Counter()
titles = collections.Counter()
descs = collections.Counter()
canon_all = []
ld_bad = []

for p in files:
    rel = os.path.relpath(p, ROOT).replace("\\", "/")
    s = rd(p)
    depth = rel.count("/")
    m = TITLE_RE.search(s); title = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    if title: titles[title] += 1
    m = DESC_RE.search(s); desc = m.group(1).strip() if m else ""
    if desc: descs[desc] += 1
    m = CANON_RE.search(s); canon = m.group(1) if m else ""
    canon_all.append((rel, canon))
    m = ROBOTS_RE.search(s); robots = m.group(1) if m else ""
    h1s = [re.sub(r"<[^>]+>", "", x).strip() for x in H1_RE.findall(s)]
    h1s = [x for x in h1s if x]
    h2n = len(H2_RE.findall(s))
    # JSON-LD
    tset = []
    for blk in LD_RE.findall(s):
        try:
            d = json.loads(blk)
        except Exception as e:
            ld_bad.append((rel, str(e)[:60])); continue
        items = d if isinstance(d, list) else [d]
        for it in items:
            if isinstance(it, dict):
                t = it.get("@type", "")
                tset.append(t if isinstance(t, str) else "/".join(t))
                for g in it.get("@graph", []) if isinstance(it.get("@graph"), list) else []:
                    if isinstance(g, dict):
                        tset.append(g.get("@type", ""))
    for t in tset: ld_types[t] += 1
    # resources
    imgs = IMG_RE.findall(s)
    noalt = sum(1 for i in imgs if not re.search(r'\balt=', i, re.I))
    lazyload = sum(1 for i in imgs if "loading=" in i.lower())
    ext = []
    for u in LINK_RE.findall(s):
        if u.startswith("https://") or u.startswith("http://"):
            host = u.split("//", 1)[1].split("/", 1)[0]
            ext.append(host); ext_hosts[host] += 1
    css_bytes = sum(len(x) for x in CSS_INLINE.findall(s))
    js_n = len(SCRIPT_INLINE.findall(s))
    # visible text word count (strip script/style/tags)
    body = re.sub(r"<script[\s\S]*?</script>", " ", s, flags=re.I)
    body = re.sub(r"<style[\s\S]*?</style>", " ", body, flags=re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    words = len(re.findall(r"[A-Za-z][A-Za-z'\-]+", body))
    rows.append(dict(
        rel=rel, depth=depth, kb=round(len(s.encode("utf-8"))/1024, 1),
        title=title, tlen=len(title), desc=desc, dlen=len(desc),
        canon=canon, robots=robots, h1n=len(h1s), h1=h1s[0] if h1s else "",
        h2n=h2n, ld=tset, imgs=len(imgs), noalt=noalt, lazy=lazyload,
        css_kb=round(css_bytes/1024, 1), js_n=js_n, words=words,
        base_css=("assets/css/base.css" in s or "../assets/css/base.css" in s or "../../assets/css/base.css" in s),
        consent=("consent.js" in s),
        trust=('class="trustline' in s),
        viewport=('name="viewport"' in s),
        ext_ext=list(set(ext)),
    ))

out = []
W = out.append
W("### totals")
W("pages=%d" % len(rows))
W("### titles: len distribution")
tl = [r["tlen"] for r in rows]
W("min=%d max=%d avg=%.1f  over60=%d over70=%d" % (min(tl), max(tl), sum(tl)/len(tl), sum(1 for x in tl if x > 60), sum(1 for x in tl if x > 70)))
W("### descriptions")
W("missing=%d  dup=%d  over160=%d  under70=%d" % (
    sum(1 for r in rows if not r["desc"]),
    sum(c-1 for c in descs.values() if c > 1),
    sum(1 for r in rows if r["dlen"] > 160),
    sum(1 for r in rows if 0 < r["dlen"] < 70)))
W("### canonical")
W("missing=%d" % sum(1 for _, c in canon_all if not c))
W("### h1")
W("zero=%d multi=%d" % (sum(1 for r in rows if r["h1n"] == 0), sum(1 for r in rows if r["h1n"] > 1)))
W("### robots meta")
W(str(dict(collections.Counter(r["robots"] or "(none)" for r in rows))))
W("### ld types")
for k, v in ld_types.most_common(): W("  %s = %d" % (k, v))
W("### ld parse errors: %d" % len(ld_bad))
for x in ld_bad[:10]: W("   ", x)
W("### external hosts")
for k, v in ext_hosts.most_common(): W("  %s = %d pages" % (k, v))
W("### support flags")
for f in ["base_css", "consent", "trust", "viewport"]:
    W("  %s: %d/%d" % (f, sum(1 for r in rows if r[f]), len(rows)))
W("### images")
W("total=%d noalt=%d lazy=%d" % (sum(r["imgs"] for r in rows), sum(r["noalt"] for r in rows), sum(r["lazy"] for r in rows)))
W("### inline CSS weight")
tot = sum(r["css_kb"] for r in rows)
W("total=%.0fKB avg=%.1fKB max=%.1fKB (page: %s)" % (tot, tot/len(rows), max(r["css_kb"] for r in rows), max(rows, key=lambda r: r["css_kb"])["rel"]))
W("### page weight")
W("avg=%.1fKB max=%.1fKB(%s)" % (sum(r["kb"] for r in rows)/len(rows), max(r["kb"] for r in rows), max(rows, key=lambda r: r["kb"])["rel"]))
W("### thin content (words<250)")
thin = sorted([r for r in rows if r["words"] < 250], key=lambda r: r["words"])
W("count=%d" % len(thin))
for r in thin[:20]: W("  %4d words  %s" % (r["words"], r["rel"]))
W("### word counts buckets")
b = collections.Counter()
for r in rows:
    w = r["words"]
    b["<200" if w < 200 else "<400" if w < 400 else "<800" if w < 800 else ">=800"] += 1
W(str(b))
W("### pages NOT linking base.css / consent / trust")
for r in rows:
    miss = [f for f in ["base_css", "consent", "trust"] if not r[f]]
    if miss: W("  %-58s missing=%s" % (r["rel"], ",".join(miss)))

print("\n".join(out))
