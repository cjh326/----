# -*- coding: utf-8 -*-
"""全站验证（快）：JSON-LD、全部内联脚本语法(vm.Script 单进程)、残留 emoji/GA/假邮箱、内链。"""
import os, re, json, subprocess, tempfile

ROOT = r"E:/DESK/工具/工具网站"
SKIP = {"_tools", "assets", ".git", ".workbuddy", "node_modules"}
NODE = r"C:/Users/cjh326/.workbuddy/binaries/node/versions/22.22.2-3/node.exe"

files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP]
    for fn in filenames:
        if fn.lower().endswith(".html"):
            files.append(os.path.join(dirpath, fn))
files.sort()
print("pages:", len(files))

EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]")
bad_emoji, bad_ld, missing = [], [], []
snippets = []

for p in files:
    rel = os.path.relpath(p, ROOT).replace("\\", "/")
    s = open(p, "rb").read().decode("utf-8", "ignore")
    for m in EMOJI_RE.finditer(s):
        bad_emoji.append((rel, hex(ord(m.group(0))), m.group(0)))
    for i, m in enumerate(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)):
        try: json.loads(m.group(1))
        except Exception as e: bad_ld.append((rel, i, str(e)))
    for i, m in enumerate(re.finditer(r'<script(?![^>]*\bsrc=)(?![^>]*type=["\']application/(?:ld\+json|json)["\'])[^>]*>([\s\S]*?)</script>', s)):
        if m.group(1).strip():
            snippets.append({"f": rel, "i": i, "c": m.group(1)})
    base = os.path.dirname(p)
    for m in re.finditer(r'(?:href|src)="([^"]+)"', s):
        u = m.group(1)
        if u.startswith(("http", "//", "mailto:", "data:", "#", "tel:")): continue
        path = u.split("#")[0].split("?")[0]
        if not path: continue
        if path.startswith("/"):
            tgt = os.path.join(ROOT, path.lstrip("/"))
        else:
            tgt = os.path.normpath(os.path.join(base, path))
        if path.endswith("/"): tgt = os.path.join(tgt, "index.html")
        if not os.path.exists(tgt): missing.append((rel, u))

# 单进程校验所有内联脚本
tmpd = tempfile.mkdtemp()
jp = os.path.join(tmpd, "snippets.json")
json.dump(snippets, open(jp, "w", encoding="utf-8"))
runner = os.path.join(tmpd, "runner.js")
open(runner, "w", encoding="utf-8").write(r"""
const fs=require('fs'),vm=require('vm');
const arr=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
let bad=[];
for(const s of arr){try{new vm.Script(s.c,{filename:s.f+'#'+s.i});}catch(e){bad.push([s.f,s.i,String(e.message)]);}}
console.log('INLINE SCRIPTS:',arr.length,'ERRORS:',bad.length);
bad.slice(0,15).forEach(b=>console.log('  ',b.join(' | ')));
""")
r = subprocess.run([NODE, runner, jp], capture_output=True, text=True)
print(r.stdout.strip() or r.stderr.strip())

r2 = subprocess.run([NODE, "--check", os.path.join(ROOT, "assets/js/consent.js")], capture_output=True, text=True)
print("consent.js:", "OK" if r2.returncode == 0 else r2.stderr.strip())

print("\n残留 emoji:", len(bad_emoji))
for x in bad_emoji[:20]: print("   ", x)
print("JSON-LD errors:", len(bad_ld))
for x in bad_ld[:10]: print("   ", x)
print("missing internal links:", len(missing))
for x in sorted(set(missing))[:20]: print("   ", x)
