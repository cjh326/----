# -*- coding: utf-8 -*-
"""Verify the language toggle sits at the same place on every page.

Drives Chrome headless directly (no shell-escaping games). Builds the iframe
probe from _tools/langbtn_probe.html, runs it at several viewport widths, then
removes it again so the site root stays clean.

Signals checked per width:
  · computed position is `fixed` on every page
  · every button has the same size and the same top
  · the button's right edge lands on the 980px content column's right edge

Usage:  python _tools/langbtn_verify.py [widths...]     (default 1024 1440 768 390)
"""
import collections, json, os, re, subprocess, sys

ROOT = r'E:/DESK/工具/工具网站'
CHROME = r'C:/Program Files/Google/Chrome/Application/chrome.exe'
SKIP = {'_tools', '.git', '.workbuddy', '_backup'}


def pages():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            if f.endswith('.html') and not f.startswith('_'):
                out.append(os.path.relpath(os.path.join(dp, f), ROOT).replace('\\', '/'))
    return sorted(out)


def build_probe():
    tpl = open(os.path.join(ROOT, '_tools', 'langbtn_probe.html'), 'rb').read().decode('utf-8')
    tpl = tpl.replace('__TARGETS__', json.dumps(pages()))
    run = os.path.join(ROOT, '_lb_run.html')
    open(run, 'wb').write(tpl.encode('utf-8'))
    return run


def run(runfile, width):
    url = 'file:///' + runfile.replace('\\', '/') + '?w=%d' % width
    p = subprocess.run(
        [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
         '--allow-file-access-from-files', '--hide-scrollbars',
         '--window-size=1600,1000', '--virtual-time-budget=60000',
         '--dump-dom', url],
        capture_output=True, timeout=300)
    html = p.stdout.decode('utf-8', 'ignore')
    m = re.search(r'<div id="out">([\s\S]*?)</div>', html)
    return [x for x in m.group(1).split(' ;; ') if x] if m else None


def main():
    widths = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1024, 1440, 768, 390]
    runfile = build_probe()
    try:
        for width in widths:
            rows = run(runfile, width)
            print('=' * 78)
            if rows is None:
                print('width=%d  NO OUTPUT' % width)
                continue
            pos, size, top, miss, bad = (collections.Counter() for _ in range(4)), None, None, None, None
            pos = collections.Counter()
            size = collections.Counter()
            top = collections.Counter()
            miss = []
            bad = []
            for r in rows:
                if 'MISSING' in r:
                    miss.append(r.split(' | ')[0])
                    continue
                pm = re.search(r'pos=(\S+)', r)
                if pm:
                    pos[pm.group(1)] += 1
                gm = re.search(r'btn=(\d+),(\d+),(\d+)x(\d+) right=(-?\d+)', r)
                rm = re.search(r'mainR=(-?\d+)', r)
                if gm:
                    x, y, w, h, rt = (int(g) for g in gm.groups())
                    size['%dx%d' % (w, h)] += 1
                    top[y] += 1
                    if rm and rt != int(rm.group(1)):
                        bad.append((r.split(' | ')[0], rt, int(rm.group(1))))
            print('width=%d  pages=%d' % (width, len(rows)))
            print('  position :', dict(pos))
            print('  size     :', dict(size))
            print('  top      :', dict(top))
            print('  MISSING  :', miss if miss else 'none')
            print('  right-edge != content right-edge :', len(bad))
            for b in bad[:6]:
                print('      %-46s btnRight=%s contentRight=%s' % b)
            print()
    finally:
        if os.path.exists(runfile):
            os.remove(runfile)


if __name__ == '__main__':
    main()
