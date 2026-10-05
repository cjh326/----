# -*- coding: utf-8 -*-
"""第一批：GA 去占位并统一由 consent.js 接管 + 假邮箱替换 + 页脚新增入口 + 工具页信任行。幂等。"""
import os, re, time, sys

ROOT = r"E:/DESK/工具/工具网站"
SKIP = {"_tools", "assets", ".git", ".workbuddy", "node_modules"}
EMAIL_OLD = "support@tools.example.com"
EMAIL_NEW = "chenjinhua326@gmail.com"
GA_ID = "G-DV8VL1EZGJ"

def rw(p, s):
    for k in range(6):
        try:
            with open(p, "wb") as f:
                f.write(s.encode("utf-8"))
            return
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError("cannot write " + p)

RE_BLOCK_A = re.compile(  # index.html 顶部手动插入的 gtag 块
    r"\n?<!-- Google tag \(gtag\.js\) -->\s*<script async src=\"[^\"]*googletagmanager[^\"]*\"></script>\s*"
    r"<script>[\s\S]*?gtag\('config',\s*'G-[A-Z0-9]+'\);\s*</script>",
    re.I)
RE_BLOCK_B = re.compile(  # 页尾占位块（注释 + 两个 script）
    r"\n?<!-- Google Analytics \(GA4\)[\s\S]*?<script async src=\"[^\"]*googletagmanager[^\"]*\"></script>\s*"
    r"<script>window\.dataLayer[\s\S]*?</script>",
    re.I)
RE_ORPHAN = re.compile(
    r"\n?<script async src=\"[^\"]*googletagmanager\.com/gtag/js[^\"]*\"></script>\s*"
    r"<script>window\.dataLayer[\s\S]*?</script>",
    re.I)

TRUST_EN = ('<p class="trustline art-en">Last reviewed: October 5, 2026 &middot; '
            '<a href="{p}methodology/">How we calculate</a> &middot; '
            'Sources: IRS, CFPB, CDC, NIH and others</p>')
TRUST_ZH = ('<p class="trustline art-zh" hidden>最近复核：2026 年 10 月 5 日 &middot; '
            '<a href="{p}methodology/">我们的计算方法</a> &middot; '
            '来源：IRS、CFPB、CDC、NIH 等</p>')

def depth_prefix(rel):
    d = rel.replace("\\", "/").count("/")
    return "../" * d

stats = {"pages": 0, "ga_top": 0, "ga_bottom": 0, "consent": 0, "email": 0,
         "foot": 0, "trust": 0}

files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP]
    for fn in filenames:
        if fn.lower().endswith(".html"):
            files.append(os.path.join(dirpath, fn))
files.sort()

for p in files:
    rel = os.path.relpath(p, ROOT).replace("\\", "/")
    pre = depth_prefix(rel)
    s = orig = open(p, "rb").read().decode("utf-8")
    stats["pages"] += 1

    # 1) 去掉顶部手动 gtag 块
    s2 = RE_BLOCK_A.sub("", s)
    if s2 != s:
        stats["ga_top"] += 1
    s = s2
    # 2) 去掉页尾占位块
    s2 = RE_BLOCK_B.sub("", s)
    if s2 != s:
        stats["ga_bottom"] += 1
    s = s2
    # 3) 兜底清掉任何残留
    s = RE_ORPHAN.sub("", s)

    # 4) 插入 consent.js（仅一次）
    if "assets/js/consent.js" not in s:
        s = s.replace("</body>", '<script src="%sassets/js/consent.js" defer></script>\n</body>' % pre, 1)
        stats["consent"] += 1

    # 5) 邮箱
    if EMAIL_OLD in s:
        stats["email"] += s.count(EMAIL_OLD)
        s = s.replace(EMAIL_OLD, EMAIL_NEW)

    # 6) 页脚新增 Methodology + Cookie settings
    m = re.search(r'(<nav class="foot-nav"[^>]*>)([\s\S]*?)(</nav>)', s)
    if m and "data-cookie-prefs" not in m.group(2):
        add = ('\n      <a href="%smethodology/">Methodology</a>'
               '\n      <a href="#" role="button" data-cookie-prefs>Cookie settings</a>') % pre
        s = s[:m.end(2)] + add + s[m.end(2):]
        stats["foot"] += 1

    # 7) 工具/场景页信任行（有 hub-article 的页面）
    if 'class="hub-article"' in s and 'class="trustline' not in s:
        s = re.sub(r'(\n?<section class="related")',
                   lambda mm: "\n" + TRUST_EN.format(p=pre) + "\n" + TRUST_ZH.format(p=pre) + "\n" + mm.group(1),
                   s, count=1)
        stats["trust"] += 1

    if s != orig:
        rw(p, s)

print("STATS:", stats)
print("REMAIN G-XXXXXXXXXX:", sum(open(p,'rb').read().decode('utf-8','ignore').count('G-XXXXXXXXXX') for p in files))
print("REMAIN tools.example.com:", sum(open(p,'rb').read().decode('utf-8','ignore').count(EMAIL_OLD) for p in files))
print("REMAIN googletagmanager inline:", sum(open(p,'rb').read().decode('utf-8','ignore').count('googletagmanager.com/gtag/js') for p in files))
