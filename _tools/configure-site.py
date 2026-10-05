#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键把站点里的占位配置替换成真实值，并给出上线自检。

替换内容：
  1) https://www.toolifyhub.site      -> 真实域名
     （canonical / og:url / JSON-LD / sitemap.xml / robots.txt）
  2) https://www.tools.example.com  -> 真实域名的 www 变体（_redirects 里的 www 归一规则）
  3) G-XXXXXXXXXX                   -> GA4 测量 ID（每页 3 处）
  4) 清理 GA 占位提示注释

用法（在项目根目录执行）：
    python _tools/configure-site.py https://smarttoolhub.com G-ABC123XYZ
    python _tools/configure-site.py --check        # 只体检，不写文件

不带参数运行则进入交互式输入，留空表示跳过该项。
替换前会自动备份到 ../_backup/config-<时间戳>/。
"""

import os
import re
import sys
import shutil
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PH_DOMAIN = "https://www.toolifyhub.site"
PH_DOMAIN_WWW = "https://www.tools.example.com"
PH_GA = "G-XXXXXXXXXX"
GA_COMMENT_RE = re.compile(r"[ \t]*<!--\s*Google Analytics \(GA4\):.*?-->\r?\n?")
# 注意：必须在替换 GA ID 之前清理注释，否则注释里的 ID 被改掉后就匹配不上了

EXTS = {".html", ".htm", ".xml", ".txt", ".json", ".webmanifest"}
EXTRA_FILES = {"_redirects", "_headers", "CNAME"}
SKIP_DIRS = {".workbuddy", "_backup", ".git", "_tools"}


def collect_files():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if os.path.splitext(f)[1].lower() in EXTS or f in EXTRA_FILES:
                out.append(os.path.join(dp, f))
    return sorted(out)


def read(p):
    return open(p, encoding="utf-8", errors="ignore").read()


def count_hits(files, needle):
    return [p for p in files if needle in read(p)]


def with_www(url):
    m = re.match(r"^(https?://)(.+)$", url)
    if not m:
        return url
    host = m.group(2)
    return url if host.startswith("www.") else m.group(1) + "www." + host


def backup(files):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = os.path.join(os.path.dirname(ROOT), "_backup", "config-" + stamp)
    os.makedirs(dest, exist_ok=True)
    for p in files:
        rel = os.path.relpath(p, ROOT)
        t = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(t), exist_ok=True)
        shutil.copy2(p, t)
    return dest


def report(files):
    d = count_hits(files, PH_DOMAIN)
    w = count_hits(files, PH_DOMAIN_WWW)
    g = count_hits(files, PH_GA)
    print("=== 占位配置体检 ===")
    print(f"  主域名占位 {PH_DOMAIN:32s} {len(d)} 个文件")
    print(f"  www 占位   {PH_DOMAIN_WWW:32s} {len(w)} 个文件")
    print(f"  GA4 占位   {PH_GA:32s} {len(g)} 个文件")
    if d:
        print("\n  涉及主域名占位的文件（前 5）:")
        for p in d[:5]:
            print("    -", os.path.relpath(p, ROOT).replace("\\", "/"))
    return len(d) + len(w) + len(g)


def main():
    args = [a for a in sys.argv[1:] if a.strip()]

    if args and args[0] in ("--check", "-c"):
        files = collect_files()
        n = report(files)
        print("\n结论:", "存在占位配置，尚未配置真实域名/GA。" if n else "全部已替换为真实值。")
        return 0

    if len(args) >= 2:
        new_domain, new_ga = args[0].strip().rstrip("/"), args[1].strip()
    else:
        print("=== 站点域名与 GA4 配置（留空跳过该项）===")
        new_domain = input("站点域名，例如 https://smarttoolhub.com: ").strip().rstrip("/")
        new_ga = input("GA4 测量 ID，例如 G-ABC123XYZ: ").strip()

    if not new_domain and not new_ga:
        print("未输入任何内容，已取消。")
        return 1

    if new_domain and not re.match(r"^https?://[^\s/]+$", new_domain):
        print("域名格式不对：应形如 https://smarttoolhub.com（不带结尾斜杠或路径）")
        return 1
    if new_ga and not re.match(r"^G-[A-Z0-9]{6,}$", new_ga):
        print("GA4 ID 格式不对：应形如 G-ABC123XYZ")
        return 1

    files = collect_files()
    hits = set()
    if new_domain:
        hits |= set(count_hits(files, PH_DOMAIN)) | set(count_hits(files, PH_DOMAIN_WWW))
    if new_ga:
        hits |= set(count_hits(files, PH_GA))
    # GA 占位提示注释也要算进去
    hits |= {p for p in files if GA_COMMENT_RE.search(read(p))}

    if not hits:
        print("没有找到任何占位配置，可能已经替换过了。用 --check 复核。")
        return 0

    hits = sorted(hits)
    print(f"待修改文件: {len(hits)} 个")
    dest = backup(hits)
    print(f"已备份到: {dest}\n")

    www_url = with_www(new_domain) if new_domain else ""
    n_dom = n_www = n_ga = n_cmt = 0
    failed = []

    for p in hits:
        s = original = read(p)
        if new_domain:
            s2 = s.replace(PH_DOMAIN_WWW, www_url)
            if s2 != s:
                n_www += 1
                s = s2
            s2 = s.replace(PH_DOMAIN, new_domain)
            if s2 != s:
                n_dom += 1
                s = s2
        if new_ga:
            # 顺序不可颠倒：先清注释，再替换 ID
            s2 = GA_COMMENT_RE.sub("", s)
            if s2 != s:
                n_cmt += 1
                s = s2
            s2 = s.replace(PH_GA, new_ga)
            if s2 != s:
                n_ga += 1
                s = s2
        if s != original:
            try:
                with open(p, "wb") as fh:
                    fh.write(s.encode("utf-8"))
            except OSError as e:
                failed.append((os.path.relpath(p, ROOT), str(e)))

    print(f"域名替换 {n_dom} 个文件 | www 规则 {n_www} 个 | GA 替换 {n_ga} 个 | 注释清理 {n_cmt} 个")
    if failed:
        print("\n写入失败（文件可能被占用，请关闭编辑器后重跑）:")
        for rel, e in failed:
            print(f"  - {rel}: {e[:60]}")

    print()
    left = report(collect_files())
    if left == 0 and not failed:
        print("\n[OK] 全部替换干净。")
        print("""
下一步（Cloudflare Pages 上线）：
  1. 把本目录推到 GitHub / GitLab 仓库
  2. Cloudflare Dashboard -> Workers & Pages -> Create -> Pages -> 连接该仓库
     构建命令留空，输出目录填 / （本项目是纯静态，无需构建）
  3. 绑定自定义域名，并开启 Always Use HTTPS
  4. 到 Google Search Console 添加资源，用 DNS TXT 验证（Cloudflare 里加一条记录即可）
  5. 提交 https://<你的域名>/sitemap.xml
  6. 回 Google Analytics 确认实时报告有数据进来
""")
    else:
        print("\n[!] 仍有残留或写入失败，请重跑本脚本。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
