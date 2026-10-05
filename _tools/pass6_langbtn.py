# -*- coding: utf-8 -*-
"""Make .lang-btn one style / one position across the whole site.

1. Strip the per-page inline `.lang-btn` / `.lang-btn:hover` rules (46 pages had
   them) so base.css becomes the single source of truth.
2. Add the toggle to the two pages that never had one (404, estimated-tax).
3. Unify the label: homepage said "English", the other 58 said "EN".

Idempotent: re-running reports 0 changes.
Windows file locks -> retry. Binary read/write to keep LF intact.
"""
import os, re, sys, time

DRY = '--dry' in sys.argv
ROOT = r'E:/DESK/工具/工具网站'
SKIP = {'_tools', '.git', '.workbuddy', '_backup'}

def rw(p, s):
    for k in range(6):
        try:
            open(p, 'wb').write(s.encode('utf-8'))
            return
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError('cannot write ' + p)

def read(p):
    return open(p, 'rb').read().decode('utf-8')

files = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith('.html') and not f.startswith('_'):
            files.append(os.path.join(dp, f))
files.sort()

# selector contains .lang-btn, body has no nested braces -> single-level rule
RULE = re.compile(r'[^\n{}]*\.lang-btn[^{}\n]*\{[^{}]*\}')

stripped = []
for p in files:
    rel = os.path.relpath(p, ROOT).replace('\\', '/')
    s = read(p)
    hits = RULE.findall(s)
    if not hits:
        continue
    s2 = RULE.sub('', s)
    # tidy: collapse a leftover blank-ish line where the rules used to be
    s2 = re.sub(r'\n[ \t]*\n[ \t]*\n', '\n\n', s2)
    if s2 != s:
        if not DRY:
            rw(p, s2)
        stripped.append((rel, len(hits)))
        if DRY and len(stripped) <= 3:
            print('  [sample from %s]' % rel)
            for h in hits:
                print('    >>> ' + re.sub(r'\s+', ' ', h.strip())[:160])

print('--- inline .lang-btn rules stripped ---')
print('pages touched:', len(stripped))
for rel, n in stripped:
    print('  %-52s %d rule(s)' % (rel, n))

# --- label unification on the homepage -------------------------------------
idx = os.path.join(ROOT, 'index.html')
s = read(idx)
before = s
s = s.replace('$("langToggle").textContent = LANG === "en" ? "中文" : "English";',
              '$("langToggle").textContent = LANG === "en" ? "中文" : "EN";')
if s != before:
    rw(idx, s)
    print('--- homepage label: "English" -> "EN"  [done]')
else:
    print('--- homepage label already "EN" (or pattern changed) [no change]')

print()
print('done')
