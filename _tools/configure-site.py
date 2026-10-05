#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键把站点里的占位配置替换成真实值。

替换两处：
  1) https://tools.example.com  ->  你的真实域名（canonical / og:url / sitemap / robots / JSON-LD）
  2) G-XXXXXXXXXX               ->  你的 GA4 测量 ID

用法（在项目根目录执行）：
    python _tools/configure-site.py https://tools.yoursite.com G-ABC123XYZ

不带参数运行则进入交互式输入，留空表示跳过该项。
替换前会自动备份到 _backup/ 目录。
"""

import os
import re
import sys
import shutil
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACEHOLDER_DOMAIN = "https://tools.example.com"
PLACEHOLDER_GA = "G-XXXXXXXXXX"
EXTS = {".html", ".htm", ".xml", ".txt", ".json", ".webmanifest"}
SKIP_DIRS = {".workbuddy", "_backup", ".git", "_tools"}


def collect_files():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if os.path.splitext(f)[1].lower() in EXTS:
                out.append(os.path.join(dp, f))
    return sorted(out)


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


def main():
    args = [a for a in sys.argv[1:] if a.strip()]
    if len(args) >= 2:
        new_domain, new_ga = args[0].strip().rstrip("/"), args[1].strip()
    else:
        print("=== 站点域名与 GA4 配置（留空跳过该项）===")
        new_domain = input("站点域名，例如 https://tools.yoursite.com: ").strip().rstrip("/")
        new_ga = input("GA4 测量 ID，例如 G-ABC123XYZ: ").strip()

    if not new_domain and not new_ga:
        print("未输入任何内容，已取消。")
        return 1

    if new_domain and not re.match(r"^https?://[^\s/]+$", new_domain):
        print("域名格式看起来不对：应形如 https://tools.yoursite.com（不要带结尾斜杠或路径）")
        return 1
    if new_ga and not re.match(r"^G-[A-Z0-9]{6,}$", new_ga):
        print("GA4 ID 格式看起来不对：应形如 G-ABC123XYZ")
        return 1

    files = collect_files()
    hits_domain = [p for p in files if PLACEHOLDER_DOMAIN in open(p, encoding="utf-8", errors="ignore").read()]
    hits_ga = [p for p in files if PLACEHOLDER_GA in open(p, encoding="utf-8", errors="ignore").read()]

    if not hits_domain and not hits_ga:
        print("没有找到任何占位配置，可能已经替换过了。")
        return 0

    print(f"将替换  域名占位: {len(hits_domain)} 个文件   GA 占位: {len(hits_ga)} 个文件")

    touched = sorted(set(hits_domain) | set(hits_ga))
    dest = backup(touched)
    print(f"已备份到: {dest}")

    n_dom = n_ga = 0
    for p in touched:
        s = open(p, encoding="utf-8", errors="ignore").read()
        o = s
        if new_domain:
            s = s.replace(PLACEHOLDER_DOMAIN, new_domain)
            if s != o:
                n_dom += 1
        if new_ga:
            before = s
            s = s.replace(PLACEHOLDER_GA, new_ga)
            if s != before:
                n_ga += 1
        if s != o:
            with open(p, "wb") as fh:
                fh.write(s.encode("utf-8"))

    print(f"完成。域名替换 {n_dom} 个文件，GA 替换 {n_ga} 个文件。")

    left_d = sum(1 for p in collect_files() if PLACEHOLDER_DOMAIN in open(p, encoding="utf-8", errors="ignore").read())
    left_g = sum(1 for p in collect_files() if PLACEHOLDER_GA in open(p, encoding="utf-8", errors="ignore").read())
    print(f"校验：仍含域名占位 {left_d} 个文件 / 仍含 GA 占位 {left_g} 个文件")
    if left_d == 0 and left_g == 0:
        print("全部替换干净。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
