# -*- coding: utf-8 -*-
"""Pass 1: remove the never-styled .skip-link anchor from every page,
and add the missing --stb-* tokens + a single unified page width to base.css.

Binary read/write only (keeps LF). Retries on Windows file locks. Idempotent.
"""
import os, time

ROOT = r"E:/DESK/工具/工具网站"
SKIP = {"_tools", ".git", ".workbuddy", "_backup"}
BASE = os.path.join(ROOT, "assets", "css", "base.css")

def rd(p):
    for k in range(6):
        try:
            return open(p, "rb").read().decode("utf-8")
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError("cannot read " + p)

def wr(p, s):
    for k in range(6):
        try:
            with open(p, "wb") as f:
                f.write(s.encode("utf-8"))
            return
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError("cannot write " + p)

# ---------------------------------------------------------------- base.css
BASE_BLOCK = """/* ==========================================================================
   Smart Tool Hub — base layer
   Injected after each page's own inline <style>, so it wins on ties.
   ========================================================================== */

/* ---------- Design tokens ------------------------------------------------
   These --stb-* variables were referenced by the blocks below (consent bar,
   trust line, primary button gradient) but were never defined anywhere, so
   every one of those declarations silently resolved to nothing: the consent
   card had no background or border and "Accept all" lost its brand gradient.
   Defined once, here, for the whole site. Values match the unified palette. */
:root{
  --stb-brand:#4f46e5;
  --stb-brand-2:#7c3aed;
  --stb-brand-3:#4f46e5;
  --stb-ink:#1e2a44;
  --stb-ink-2:#5b6b80;
  --stb-muted:#5b6b80;
  --stb-line:#e5e9f2;
  --stb-card:#ffffff;
  --stb-page-w:980px;
}

/* ---------- One page width for the whole site ----------------------------
   Every outer frame (nav.hubbar, .hub-article, .hub-faq, .trustline,
   .related) is already 980px. The main content block was not — it measured
   860 / 920 / 940 / 960 / 1000 / 1080 / 1120 / 1180 across pages, so its
   edges visibly jumped when navigating (on mortgage pages the body was a
   full 200px wider than the nav above it). An ID rule outranks each page's
   .wrap / .container / .card class, so this one block aligns all 60 pages. */
#main{
  max-width:var(--stb-page-w);
  width:100%;
  margin-left:auto;
  margin-right:auto;
  box-sizing:border-box;
}

"""

css = rd(BASE)
if "--stb-page-w" in css:
    print("base.css: already patched, skipping")
else:
    css = BASE_BLOCK + css.lstrip("\n")
    wr(BASE, css)
    print("base.css: tokens + unified width added")

# ---------------------------------------------------------------- pages
removed_total = 0
touched = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith(".html"):
            continue
        p = os.path.join(dp, f)
        s = rd(p)
        if "skip-link" not in s:
            continue
        kept, removed = [], 0
        for ln in s.split("\n"):
            t = ln.strip()
            if "skip-link" in t:
                # only drop when the whole line is exactly the anchor element
                if t.startswith("<a") and t.endswith("</a>"):
                    removed += 1
                    continue
                print("  !! NOT isolated, left alone:", os.path.relpath(p, ROOT), repr(t[:90]))
            kept.append(ln)
        if removed:
            wr(p, "\n".join(kept))
            removed_total += removed
            touched.append(os.path.relpath(p, ROOT).replace("\\", "/"))

print("skip-link removed: %d from %d files" % (removed_total, len(touched)))

# ---------------------------------------------------------------- verify
left = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith(".html") and "skip-link" in rd(os.path.join(dp, f)):
            left.append(os.path.relpath(os.path.join(dp, f), ROOT))
print("remaining skip-link pages:", len(left), left[:5])
