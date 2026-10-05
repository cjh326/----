# -*- coding: utf-8 -*-
"""Wrap wide article tables in .table-scroll so they scroll on their own
instead of stretching the page. Idempotent: skips files already wrapped."""
import os, re, time

ROOT = r'E:/DESK/工具/工具网站'
PAGES = ['overtime-pay-calculator', 'retirement-calculator', 'tip-and-split-calculator']


def write(p, s):
    for k in range(6):
        try:
            with open(p, 'wb') as f:
                f.write(s.encode('utf-8'))
            return True
        except OSError:
            time.sleep(0.25 * (k + 1))
    raise IOError('cannot write ' + p)


for rel in PAGES:
    p = os.path.join(ROOT, rel, 'index.html')
    s = open(p, 'rb').read().decode('utf-8')
    if 'table-scroll' in s:
        print('%-28s already wrapped, skip' % rel)
        continue
    n = len(re.findall(r'<table>', s))
    out = re.sub(r'<table>([\s\S]*?)</table>',
                 lambda m: '<div class="table-scroll">\n<table>' + m.group(1) + '</table>\n</div>',
                 s)
    w = len(re.findall(r'class="table-scroll"', out))
    write(p, out)
    print('%-28s tables=%d wrapped=%d' % (rel, n, w))
print('done')
