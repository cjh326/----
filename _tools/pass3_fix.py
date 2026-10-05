# -*- coding: utf-8 -*-
"""第三批修复：
   1) 在 <script> 内把 <i class="ic ..."> 的双引号转义，避免截断 JS 字符串
   2) 剩余 emoji：⚠/⚙ -> SVG 图标；国旗 -> 国家代码（Windows 不渲染国旗字形）
   3) 向 base.css 追加 i-warn / i-gear 图标
   幂等。"""
import os, re, time, urllib.parse

ROOT = r"E:/DESK/工具/工具网站"
SKIP = {"_tools", "assets", ".git", ".workbuddy", "node_modules"}
CSS = os.path.join(ROOT, "assets", "css", "base.css")

SCRIPT_RE = re.compile(r'<script(?![^>]*\bsrc=)(?![^>]*application/(?:ld\+json|json))[^>]*>([\s\S]*?)</script>')

NEW_ICONS = {
 "i-warn": "<path d='M12 3.6 21.4 20H2.6z'/><path d='M12 9.8v4.4'/><path d='M12 17.4h.01'/>",
 "i-gear": "<circle cx='12' cy='12' r='3.1'/><path d='M12 3.2v2.1M12 18.7v2.1M4.8 7.6l1.8 1M17.4 15.4l1.8 1M4.8 16.4l1.8-1M17.4 8.6l1.8-1'/>",
}
FLAG = {"🇺🇸": "US", "🇬🇧": "UK", "🇨🇦": "CA", "🇩🇪": "DE", "🇦🇺": "AU", "🇯🇵": "JP", "🇳🇿": "NZ"}

def datauri(inner):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
           "stroke='#000' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>" + inner + "</svg>")
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe="'()*!~:/,;=_+-.") + '")'

def rw(p, s):
    for k in range(6):
        try:
            with open(p, "w", encoding="utf-8") as f:
                f.write(s)
            return
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError(p)

# --- base.css: 追加两个图标 ---
css = open(CSS, "rb").read().decode("utf-8")
if ".i-warn{" not in css:
    add = "".join(".%s{--ic:%s}\n" % (k, datauri(v)) for k, v in NEW_ICONS.items())
    css = css.rstrip() + "\n" + add
    rw(CSS, css)
    print("base.css + i-warn/i-gear")

files = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith(".html"):
            files.append(os.path.join(dp, f))
files.sort()

def script_ranges(s):
    return [(m.start(1), m.end(1)) for m in SCRIPT_RE.finditer(s)]

st = {"escaped": 0, "warn": 0, "gear": 0, "flag": 0}
for p in files:
    s = orig = open(p, "rb").read().decode("utf-8")

    # 1) 转义 script 内的图标双引号
    def fix_block(m):
        global st
        blk = m.group(1)
        n = re.subn(r'<i class="(ic [^"]+)" aria-hidden="true"></i>',
                    r'<i class=\\"\1\\" aria-hidden=\\"true\\"></i>', blk)
        if n[1]:
            st["escaped"] += n[1]
            return m.group(0).replace(blk, n[0])
        return m.group(0)
    s = SCRIPT_RE.sub(fix_block, s)

    # 2/3/4) 剩余 emoji（按是否在 script 内选择是否转义）
    ranges = script_ranges(s)
    def replace_emoji(s, emo, markup_plain, markup_esc):
        nonlocal_marker = None
        out = []
        i = 0
        for m in re.finditer(re.escape(emo), s):
            a, b = m.start(), m.end()
            inside = any(a >= ra and b <= rb for ra, rb in ranges)
            out.append(s[i:a])
            out.append(markup_esc if inside else markup_plain)
            i = b
        out.append(s[i:])
        return "".join(out), len([1 for m in re.finditer(re.escape(emo), s)])

    for emo, cls in (("⚠️", "i-warn"), ("⚠", "i-warn"), ("⚙", "i-gear")):
        plain = '<i class="ic %s" aria-hidden="true"></i>' % cls
        esc = '<i class=\\"ic %s\\" aria-hidden=\\"true\\"></i>' % cls
        s, n = replace_emoji(s, emo, plain, esc)
        if n:
            st[{"i-warn": "warn", "i-gear": "gear"}[cls]] += n

    for emo, code in FLAG.items():
        s, n = replace_emoji(s, emo, code, code)
        if n:
            st["flag"] += n

    if s != orig:
        rw(p, s)

print("STATS:", st)
# 复核
left = 0
for p in files:
    t = open(p, "rb").read().decode("utf-8", "ignore")
    left += len(re.findall("[\U0001F000-\U0001FAFF\U00002600-\U000027BF]", t))
print("REMAIN EMOJI:", left)
