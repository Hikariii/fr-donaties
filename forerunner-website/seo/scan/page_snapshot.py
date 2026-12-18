#!/usr/bin/env python3
"""Snapshot of the SEO-relevant parts of live pages, and a before/after diff.

Standard library only. Meant for the live check after an edit (see ../controle.md).

    python3 page_snapshot.py URL [URL ...] [--out FILE.json]   # fetch and snapshot
    python3 page_snapshot.py --file page.html [--out FILE.json]  # snapshot a saved file (no network)
    python3 page_snapshot.py --diff before.json after.json       # compare two snapshot files

Rules built in:
- One request per second. A 429 is recorded as "not checked" (status 429, no fields); it is never
  read as "no problem".
- Browser user agent and a cache-buster query, so the CDN does not serve an old copy.
- Alt text is read first-wins: Squarespace writes `alt="text" ... alt=""` on one <img> and browsers use
  the FIRST attribute. dict(attrs) would keep the last one and report false empties.
- The og:image URL holds a 13-digit version number that Squarespace bumps on every save. The snapshot
  keeps the raw value and a masked value; the diff compares the masked one.
- Main text is compared with all whitespace removed, because a link boundary adds a space when
  text nodes are joined.
"""
import argparse
import difflib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SKIP_TEXT = {"script", "style", "noscript", "template", "svg"}


def mask_ts(value):
    """Mask the 13-digit version segment of an asset URL."""
    return re.sub(r"(?<!\d)\d{13}(?!\d)", "<ts>", value or "")


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self.meta = {}          # name/property -> first content
        self.canonical = None
        self.h = {"h1": [], "h2": []}
        self.links = []         # hrefs inside <main>
        self.images = []        # (src, first alt or None), inside <main>
        self.text = []
        self._stack = []
        self._in_title = False
        self._main_depth = 0
        self._skip = 0
        self._cur_h = None
        self._cur_h_text = []

    def handle_starttag(self, tag, attrs):
        d = {}
        for k, v in attrs:
            d.setdefault(k, v)  # first wins
        if tag == "title" and self.title is None:
            self._in_title = True
            self.title = ""
        elif tag == "meta":
            key = d.get("name") or d.get("property")
            if key and key not in self.meta:
                self.meta[key] = d.get("content")
        elif tag == "link" and (d.get("rel") or "").lower() == "canonical" and self.canonical is None:
            self.canonical = d.get("href")
        if tag == "main":
            self._main_depth += 1
        if self._main_depth:
            if tag in SKIP_TEXT:
                self._skip += 1
            if tag == "a" and d.get("href") is not None:
                self.links.append(d["href"])
            if tag == "img":
                self.images.append((d.get("src") or d.get("data-src"), d.get("alt")))
            if tag in self.h:
                self._cur_h = tag
                self._cur_h_text = []
        if tag not in VOID:
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if self._main_depth:
            if tag in SKIP_TEXT and self._skip:
                self._skip -= 1
            if self._cur_h == tag:
                self.h[tag].append(" ".join("".join(self._cur_h_text).split()))
                self._cur_h = None
        if tag == "main" and self._main_depth:
            self._main_depth -= 1

    def handle_data(self, data):
        if self._in_title and self.title is not None:
            self.title += data
        if self._main_depth and not self._skip:
            self.text.append(data)
            if self._cur_h:
                self._cur_h_text.append(data)


def snapshot_html(html, url=None, status=200):
    p = PageParser()
    p.feed(html)
    text = " ".join(" ".join(p.text).split())
    og = p.meta.get("og:image")
    alts_empty = [s for s, a in p.images if not (a or "").strip()]
    return {
        "url": url, "status": status,
        "title": " ".join((p.title or "").split()) or None,
        "description": p.meta.get("description"),
        "canonical": p.canonical,
        "og_image": og, "og_image_masked": mask_ts(og),
        "h1": p.h["h1"], "h2": p.h["h2"],
        "links": p.links,
        "images": [{"src": s, "alt": a} for s, a in p.images],
        "images_empty_alt": alts_empty,
        "text": text,
        "text_nows": re.sub(r"\s+", "", text),
        "checked": True,
    }


def fetch(url):
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(url + sep + "cb=%d" % int(time.time()), headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return None, str(e)


def snap_url(url):
    status, body = fetch(url)
    if status != 200:
        # 429, 5xx and network errors: not checked. Never treat as "no problem".
        return {"url": url, "status": status, "checked": False,
                "note": "not checked" if status in (None, 429) or (status or 0) >= 500 else "no 200"}
    return snapshot_html(body, url, status)


def diff(before, after):
    """Return a list of readable difference lines (empty list = same)."""
    out = []
    for b, a in zip(before, after):
        u = a.get("url") or b.get("url")
        if not (b.get("checked") and a.get("checked")):
            out.append("%s: NOT CHECKED (before=%s after=%s)" % (u, b.get("status"), a.get("status")))
            continue
        for key in ("status", "title", "description", "canonical", "og_image_masked", "h1", "h2"):
            if b.get(key) != a.get(key):
                out.append("%s: %s\n    before: %r\n    after:  %r" % (u, key, b.get(key), a.get(key)))
        if b["links"] != a["links"]:
            added = [x for x in a["links"] if x not in b["links"]]
            removed = [x for x in b["links"] if x not in a["links"]]
            out.append("%s: links added=%s removed=%s" % (u, added, removed))
        if b["text_nows"] != a["text_nows"]:
            bw, aw = b["text"].split(), a["text"].split()
            changes = [l for l in difflib.unified_diff(bw, aw, lineterm="", n=2) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
            out.append("%s: main text changed: %s" % (u, " ".join(changes[:60])))
        if len(b["images_empty_alt"]) != len(a["images_empty_alt"]):
            out.append("%s: images with empty alt %d -> %d" % (u, len(b["images_empty_alt"]), len(a["images_empty_alt"])))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--file", help="snapshot a saved HTML file instead of fetching")
    ap.add_argument("--out", help="write the snapshots as JSON to this file")
    ap.add_argument("--diff", nargs=2, metavar=("BEFORE", "AFTER"))
    args = ap.parse_args(argv)

    if args.diff:
        b, a = (json.load(open(f, encoding="utf-8")) for f in args.diff)
        lines = diff(b, a)
        print("\n".join(lines) if lines else "no differences (og:image version number masked)")
        return 1 if lines else 0

    snaps = []
    if args.file:
        snaps.append(snapshot_html(open(args.file, encoding="utf-8").read(), args.file))
    else:
        for i, url in enumerate(args.urls):
            if i:
                time.sleep(1.0)  # one request per second
            snaps.append(snap_url(url))
            if snaps[-1].get("status") == 429:
                print("429 on %s: stopping; rest is NOT CHECKED" % url, file=sys.stderr)
                snaps.extend({"url": u, "status": None, "checked": False, "note": "not checked"}
                             for u in args.urls[i + 1:])
                break
    text = json.dumps(snaps, ensure_ascii=False, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
