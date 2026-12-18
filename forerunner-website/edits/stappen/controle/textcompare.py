#!/usr/bin/env python3
"""Compare the text of pages with the text they should have, in two directions.

usage: textcompare.py EXPECTED.json [AUDIT.json]
  EXPECTED.json  {"<slug>": ["<html or text of one heading or paragraph>", ...], ...}
  AUDIT.json     output of controle/audit.js (default: ~/.cache/forerunner-website/audit.json)

Reports per page: every expected item that is not on the page (MISSING), and every
line of page text (25+ characters) that is in none of the expected items (EXTRA).
HTML tags, soft hyphens, no-break spaces and a space before punctuation are ignored.
Exit code 1 when something is missing.
"""
import html, json, os, re, sys

def norm(s):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('\u00ad', '').replace('\u00a0', ' ')
    return re.sub(r' ([.,;:!?])', r'\1', re.sub(r'\s+', ' ', s)).strip()

exp = json.load(open(sys.argv[1]))
aud = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/.cache/forerunner-website/audit.json')))
missing = 0
for slug, items in exp.items():
    if slug not in aud:
        print(slug, 'NOT IN AUDIT'); missing += 1; continue
    a = aud[slug]
    page = norm(a['text'] + ' ' + ' '.join(h.split(' ', 1)[1] for h in a['h'] if ' ' in h))
    want = [norm(x) for x in items if norm(x)]
    allw = ' '.join(want)
    m = [w for w in want if w not in page]
    extra = [norm(l) for l in a['text'].split('\n') if len(norm(l)) > 25 and norm(l) not in allw]
    missing += len(m)
    print(f'{slug}: {len(want)} checked, {len(m)} missing, {len(extra)} extra')
    for w in m: print('  MISSING', w[:120])
    for e in extra: print('  EXTRA  ', e[:120])
sys.exit(1 if missing else 0)
