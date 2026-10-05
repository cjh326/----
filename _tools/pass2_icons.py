# -*- coding: utf-8 -*-
"""第二批：生成 SVG 图标系统并追加到 base.css；把全站 emoji 换成 <i class="ic i-x">。幂等。"""
import os, re, time, urllib.parse

ROOT = r"E:/DESK/工具/工具网站"
SKIP = {"_tools", "assets", ".git", ".workbuddy", "node_modules"}
CSS = os.path.join(ROOT, "assets", "css", "base.css")
PART = os.path.join(ROOT, "assets", "css", "_consent_icons.css.part")

ICONS = {
 "i-mortgage": "<path d='M3 10.6 12 3.5l9 7.1'/><path d='M5.5 9.6V20h13V9.6'/><path d='M10 20v-5h4v5'/>",
 "i-loan":     "<path d='M3 10 12 4l9 6'/><path d='M5 10v8M9.3 10v8M14.7 10v8M19 10v8'/><path d='M3 19.5h18'/>",
 "i-car":      "<path d='M4 15.5v-3l2-3.4A2 2 0 0 1 7.8 8h8.4a2 2 0 0 1 1.8 1.1l2 3.4v3'/><path d='M4 15.5h16'/><path d='M6.5 15.5v2.5M17.5 15.5v2.5'/><path d='M7 12h10'/>",
 "i-card":     "<rect x='3' y='5.5' width='18' height='13' rx='2'/><path d='M3 10h18'/><path d='M7 14.5h3'/>",
 "i-growth":   "<path d='M3 17 9 11l4 4 8-8'/><path d='M15 7h6v6'/>",
 "i-refi":     "<path d='M20 11.5a8 8 0 0 0-13.9-4.6L4 9'/><path d='M4 4.5V9h4.5'/><path d='M4 12.5a8 8 0 0 0 13.9 4.6L20 15'/><path d='M20 19.5V15h-4.5'/>",
 "i-retire":   "<circle cx='12' cy='12' r='4'/><path d='M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6'/>",
 "i-target":   "<circle cx='12' cy='12' r='8.5'/><circle cx='12' cy='12' r='4.4'/><circle cx='12' cy='12' r='.9'/>",
 "i-shield":   "<path d='M12 3.2 19 6.1v6c0 4.3-2.9 7.8-7 9.2-4.1-1.4-7-4.9-7-9.2v-6z'/>",
 "i-money":    "<path d='M12 2.6v18.8'/><path d='M16.6 6.9c0-1.7-2.1-3-4.6-3s-4.6 1.3-4.6 3 2.1 3 4.6 3 4.6 1.3 4.6 3-2.1 3-4.6 3-4.6-1.3-4.6-3'/>",
 "i-clock":    "<circle cx='12' cy='12' r='8.5'/><path d='M12 7.4V12l3.1 2'/>",
 "i-globe":    "<circle cx='12' cy='12' r='8.5'/><path d='M3.5 12h17'/><path d='M12 3.5c2.3 2.5 3.5 5.3 3.5 8.5S14.3 18 12 20.5c-2.3-2.5-3.5-5.3-3.5-8.5S9.7 6 12 3.5z'/>",
 "i-receipt":  "<path d='M6 3h12v18l-3-1.8-3 1.8-3-1.8-3 1.8z'/><path d='M9.2 8.2h5.6M9.2 12h5.6'/>",
 "i-profit":   "<path d='M4 19.5V4.5M4 19.5h16'/><path d='M7.6 15.4 11 11l3 2.6 4.4-6'/>",
 "i-flame":    "<path d='M12 3.4c3 3.4 5 6.1 5 9.1a5 5 0 0 1-10 0c0-1.6.6-3 1.7-4.3.3 1.1 1 1.9 1.8 2.2 0-2.7.7-5.2 1.5-7z'/>",
 "i-scale":    "<path d='M12 3.2v17.3'/><path d='M6.5 20.5h11'/><path d='M4 6.8h16'/><path d='M8 6.8 5 13h6z'/><path d='M16 6.8 13 13h6z'/>",
 "i-apple":    "<path d='M12 8.6c-1.8-2-5-1.7-5 1.5 0 2.9 2.1 6.6 4.1 8.1.5.4 1.3.4 1.8 0 2-1.5 4.1-5.2 4.1-8.1 0-3.2-3.2-3.5-5-1.5z'/><path d='M12 8.6c0-2.1 1-3.6 2.9-4.4'/>",
 "i-percent":  "<path d='M18.6 5.4 5.4 18.6'/><circle cx='7.6' cy='7.6' r='2.3'/><circle cx='16.4' cy='16.4' r='2.3'/>",
 "i-tag":      "<path d='M3.5 12.6V5.4A1.9 1.9 0 0 1 5.4 3.5h7.2l8.9 8.9-9.1 9.1z'/><circle cx='7.7' cy='7.7' r='1.4'/>",
 "i-cake":     "<path d='M4 20.6h16'/><path d='M5 20.6v-5.8a1.6 1.6 0 0 1 1.6-1.6h10.8A1.6 1.6 0 0 1 19 14.8v5.8'/><path d='M8.2 13.2V9.9M12 13.2V9.9M15.8 13.2V9.9'/><circle cx='8.2' cy='7.9' r='1.4'/><circle cx='12' cy='7.9' r='1.4'/><circle cx='15.8' cy='7.9' r='1.4'/>",
 "i-calendar": "<rect x='3.5' y='5' width='17' height='15.6' rx='2'/><path d='M3.5 9.6h17'/><path d='M8 3v4M16 3v4'/>",
 "i-ruler":    "<path d='M14.6 3.4 3.4 14.6l6 6 11.2-11.2z'/><path d='M8.1 9.9l1.9 1.9M11 7l1.9 1.9M5.2 12.8l1.9 1.9'/>",
 "i-calc":     "<rect x='4.5' y='2.8' width='15' height='18.4' rx='2'/><path d='M8 7.4h8'/><path d='M8.6 12h.01M12 12h.01M15.4 12h.01M8.6 15.8h.01M12 15.8h.01M15.4 15.8h.01'/>",
}

EMOJI_MAP = [
 ("🏖️","i-retire"),("🏖","i-retire"),("🛡️","i-shield"),("🛡","i-shield"),
 ("⚖️","i-scale"),("⚖","i-scale"),("🏷️","i-tag"),("🏷","i-tag"),
 ("🏠","i-mortgage"),("🏦","i-loan"),("🚗","i-car"),("💳","i-card"),("💹","i-growth"),
 ("🔄","i-refi"),("🎯","i-target"),("💰","i-money"),("⏰","i-clock"),("🌍","i-globe"),
 ("🧾","i-receipt"),("📈","i-profit"),("💵","i-profit"),("🔥","i-flame"),("🍎","i-apple"),
 ("➗","i-percent"),("🎂","i-cake"),("📅","i-calendar"),("📐","i-ruler"),("🧮","i-calc"),
]

def datauri(inner):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
           "stroke='#000' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>"
           + inner + "</svg>")
    q = urllib.parse.quote(svg, safe="'()*!~:/,;=_+-.")
    return 'url("data:image/svg+xml,' + q + '")'

def rw(p, s, mode="w"):
    for k in range(6):
        try:
            with open(p, mode, encoding=None if "b" in mode else "utf-8") as f:
                f.write(s)
            return
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError("cannot write " + p)

# ---- 1) base.css：追加 consent/trust/icon 样式（幂等，靠标记） ----
css = open(CSS, "rb").read().decode("utf-8")
if "sth-consent" not in css:
    part = open(PART, "rb").read().decode("utf-8")
    iconcss = ["\n/* ---------- Icon geometry (generated) ---------- */"]
    for cls, inner in ICONS.items():
        iconcss.append(".%s{--ic:%s}" % (cls, datauri(inner)))
    css = css.rstrip() + "\n\n" + part.strip() + "\n" + "\n".join(iconcss) + "\n"
    rw(CSS, css, "w")
    print("base.css updated, +%d bytes" % (len(css)))
else:
    print("base.css already patched")

os.remove(PART)

# ---- 2) emoji -> <i class="ic i-x"> ----
stats = {"pages": 0, "repl": 0}
files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP]
    for fn in filenames:
        if fn.lower().endswith(".html"):
            files.append(os.path.join(dirpath, fn))
files.sort()

for p in files:
    s = orig = open(p, "rb").read().decode("utf-8")
    stats["pages"] += 1
    for emo, cls in EMOJI_MAP:
        rep = '<i class="ic %s" aria-hidden="true"></i>' % cls
        n = s.count(emo)
        if n:
            s = s.replace(emo, rep)
            stats["repl"] += n
    if s != orig:
        rw(p, s, "w")

print("STATS:", stats)
leftover = 0
for emo, _ in EMOJI_MAP:
    for p in files:
        leftover += open(p, "rb").read().decode("utf-8", "ignore").count(emo)
print("LEFTOVER EMOJI:", leftover)
print("BASE.CSS SIZE:", os.path.getsize(CSS))
