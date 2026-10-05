# -*- coding: utf-8 -*-
"""Unify the language toggle's class name and label.

Two extra naming schemes were still in the wild alongside the main one:
  · 404.html + estimated-tax-calculator used class="lang-toggle" (not lang-btn),
    so base.css's new .lang-btn rule never reached them
  · 8 pages labelled the switch "English" while the rest said "EN"
Everything moves to class="lang-btn" and label "EN".

Note the estimated-tax CSS shares a rule with .country-select, so that one is
surgery on the selector list rather than a whole-rule delete.

Idempotent + dry-run-able (-dry / --dry). Binary read/write keeps LF.
"""
import os, re, sys, time

DRY = ('--dry' in sys.argv) or ('-dry' in sys.argv)
ROOT = r'E:/DESK/工具/工具网站'

def read(p):
    return open(p, 'rb').read().decode('utf-8')

def rw(p, s):
    for k in range(6):
        try:
            open(p, 'wb').write(s.encode('utf-8'))
            return
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError('cannot write ' + p)

def apply(p, subs, note, drop_rules=None):
    """subs: list of (old, new). drop_rules: regex whose whole match is removed."""
    s = read(p)
    orig = s
    log = []
    for old, new in subs:
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            log.append('%s -> %s x%d' % (old[:38], new[:24], n))
    if drop_rules:
        hits = drop_rules.findall(s)
        if hits:
            s = drop_rules.sub('', s)
            log.append('dropped %d css rule(s)' % len(hits))
            s = re.sub(r'\n[ \t]*\n[ \t]*\n+', '\n\n', s)
    if s != orig:
        if not DRY:
            rw(p, s)
        print('  %-46s %s' % (os.path.relpath(p, ROOT).replace('\\', '/'), note))
        for l in log:
            print('        ' + l)
    return s != orig

# whole-rule delete for selectors that contain the class (no nested braces)
RULE_TOGGLE = re.compile(r'[^\n{}]*\.lang-toggle[^{}\n]*\{[^{}]*\}')

print('=== 1) 404.html: class + inline css + label ===')
apply(os.path.join(ROOT, '404.html'),
      [('class="lang-toggle"', 'class="lang-btn"'),
       ('LANG === "en" ? "中文" : "English"', 'LANG === "en" ? "中文" : "EN"')],
      'lang-toggle -> lang-btn, label -> EN',
      drop_rules=RULE_TOGGLE)

print('=== 2) estimated-tax-calculator: selector surgery + class + label ===')
apply(os.path.join(ROOT, 'estimated-tax-calculator', 'index.html'),
      [('.country-select, .lang-toggle {', '.country-select {'),
       ('.country-select:hover, .lang-toggle:hover {', '.country-select:hover {'),
       ('class="lang-toggle"', 'class="lang-btn"'),
       ('LANG==="en"?"中文":"English"', 'LANG==="en"?"中文":"EN"')],
      'selector cleaned, class -> lang-btn, label -> EN')

print('=== 3) 6 public pages: label "English" -> "EN" ===')
for rel in ['about/index.html', 'contact/index.html', 'cookie-policy/index.html',
            'methodology/index.html', 'privacy-policy/index.html', 'terms/index.html']:
    apply(os.path.join(ROOT, rel.replace('/', os.sep)),
          [('isZh?"English":"中文"', 'isZh?"EN":"中文"')],
          'label -> EN')

print()
print('DRY RUN' if DRY else 'APPLIED')
