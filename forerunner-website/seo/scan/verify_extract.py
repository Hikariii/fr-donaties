#!/usr/bin/env python3
"""verify_extract.py: the second path for extract.py.

    python3 verify_extract.py --snapshot NAME [--n 10] [--seed 20261121]

Picks n pages of crawl/NAME/pages.jsonl with a fixed random seed (status 200, no
redirect) and checks title, meta description, canonical and the number of h1 with a
different method than extract.py: grep -o on the raw file (newlines turned into spaces),
not an HTML parser. Prints a markdown table and writes it to crawl/NAME/second-path.md.
Exit code 1 when a value differs. Standard library only (calls grep, tr).
"""
import argparse
import html
import os
import random
import re
import subprocess
import sys

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common


def grep_all(path, pattern):
    """All matches of an extended regex in the file, newlines and tabs read as spaces."""
    cmd = "tr '\\n\\r\\t' '   ' < %s | grep -o -i -E %s" % (shlex_quote(path), shlex_quote(pattern))
    out = subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout
    return [m for m in out.split("\n") if m]


def shlex_quote(s):
    import shlex
    return shlex.quote(s)


def attr(tag, name):
    m = re.search(r'\b%s\s*=\s*"([^"]*)"' % name, tag, re.I) or re.search(r"\b%s\s*=\s*'([^']*)'" % name, tag, re.I)
    return html.unescape(m.group(1)) if m else None


def norm(text):
    return re.sub(r"\s+", " ", text).strip() if text is not None else None


def second_path(path):
    out = {}
    titles = grep_all(path, r"<title[^>]*>[^<]*</title>")
    out["title"] = norm(html.unescape(re.sub(r"<[^>]+>", "", titles[0]))) if titles else None
    descs = [t for t in grep_all(path, r'<meta[^>]+name="description"[^>]*>')]
    out["meta_description"] = norm(attr(descs[0], "content")) if descs else None
    canon = [t for t in grep_all(path, r'<link[^>]+rel="canonical"[^>]*>')]
    out["canonical"] = attr(canon[0], "href") if canon else None
    out["h1_count"] = len(grep_all(path, r"<h1[ >]"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Second-path check of pages.jsonl with grep.")
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--seed", type=int, default=20261121)
    ap.add_argument("--also", action="append", default=[],
                    help="extra URL to check besides the random sample (repeatable)")
    args = ap.parse_args(argv)
    snap = common.snapshot_dir(args.snapshot)
    rows = [p for p in common.read_pages(snap)
            if p.get("status") == 200 and not p.get("is_redirect_source") and not p.get("error")]
    rows.sort(key=lambda p: p["url"])
    pick = random.Random(args.seed).sample(rows, min(args.n, len(rows)))
    extra = [p for p in rows if p["url"] in {common.norm_url(u) for u in args.also}]
    pick += [p for p in extra if p not in pick]
    lines = ["# Second path: grep against pages.jsonl", "",
             "Snapshot %s, seed %d, %d of %d eligible pages (status 200, no redirect). The grep method "
             "reads the raw file with `tr` and `grep -o`; extract.py uses an HTML parser." % (
                 os.path.basename(snap), args.seed, len(pick), len(rows)), "",
             "| url | field | pages.jsonl | grep | agree |", "| --- | --- | --- | --- | --- |"]
    bad = 0
    for p in pick:
        g = second_path(os.path.join(snap, p["raw_file"]))
        mine = {"title": norm(p.get("title")), "meta_description": norm(p.get("meta_description")),
                "canonical": p.get("canonical"), "h1_count": len(p.get("h1") or [])}
        for field in ("title", "meta_description", "canonical", "h1_count"):
            a, b = mine[field], g[field]
            ok = a == b
            bad += 0 if ok else 1
            show = lambda v: "`%s`" % str(v).replace("|", "/")[:70] if v is not None else "(none)"
            lines.append("| %s | %s | %s | %s | %s |" % (
                p["url"].replace("https://www.forerunner.nl", "") or "/", field, show(a), show(b),
                "yes" if ok else "**NO**"))
    total = len(pick) * 4
    bad_pages = {l.split(" | ")[0] for l in lines if "**NO**" in l}
    lines += ["", "Pages with all four fields equal: %d of %d. Field comparisons equal: %d of %d." % (
        len(pick) - len(bad_pages), len(pick), total - bad, total), ""]
    text = "\n".join(lines)
    common.write_atomic(os.path.join(snap, "second-path.md"), text)
    print(text)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
