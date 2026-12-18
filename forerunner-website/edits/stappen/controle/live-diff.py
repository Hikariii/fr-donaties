#!/usr/bin/env python3
"""Check that live pages did not change: compare text, links and images in <main>.

usage: live-diff.py save DIR PATH...   fetch https://www.forerunner.nl/PATH and keep it as DIR/<name>.html
       live-diff.py check DIR          fetch every page saved in DIR again and compare

<name> is PATH with '/' replaced by '-' (empty path: 'home'). Run 'save' before the work,
'check' after it. A Summary Block on a page changes when new posts appear: read a DIFF first.
Exit code 1 when a page differs.
"""
import difflib, html, os, re, sys, urllib.request

SITE = 'https://www.forerunner.nl/'

def fetch(path):
    req = urllib.request.Request(SITE + path, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf8', 'ignore')

def parts(s):
    m = re.search(r'<main.*?</main>', s, re.S); s = m.group(0) if m else s
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', s, flags=re.S)
    links = sorted(set(re.findall(r'href="([^"]+)"', s)))
    imgs = sorted(set(x.split('/')[-1].split('?')[0] for x in re.findall(r'data-src="([^"]+)"', s)))
    text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
    return text, links, imgs

mode, d = sys.argv[1], sys.argv[2]
if mode == 'save':
    os.makedirs(d, exist_ok=True)
    for p in sys.argv[3:]:
        p = p.strip('/'); name = (p.replace('/', '-') or 'home') + '.html'
        open(os.path.join(d, name), 'w').write(f'<!-- path: {p} -->\n' + fetch(p)); print('saved', name)
    sys.exit(0)
bad = 0
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    old = open(os.path.join(d, f)).read()
    m = re.match(r'<!-- path: (.*?) -->', old)
    path = m.group(1) if m else ('' if f == 'home.html' else f[:-5])
    a, b = parts(old), parts(fetch(path))
    res = ['same' if x == y else 'DIFF' for x, y in zip(a, b)]
    print(f'{f}: text {res[0]}, links {res[1]}, images {res[2]}')
    if 'DIFF' in res: bad += 1
    if res[0] == 'DIFF':
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a[0], b[0]).get_opcodes():
            if op != 'equal': print('   ', op, repr(a[0][i1:i2][:80]), '->', repr(b[0][j1:j2][:80]))
    for k, n in ((1, 'links'), (2, 'images')):
        if res[k] == 'DIFF': print('   ', n, 'removed', sorted(set(a[k]) - set(b[k]))[:10], 'added', sorted(set(b[k]) - set(a[k]))[:10])
sys.exit(1 if bad else 0)
