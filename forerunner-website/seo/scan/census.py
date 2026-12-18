#!/usr/bin/env python3
"""census.py: crawl/NAME/inventory.csv and crawl/NAME/census.md.

    python3 census.py --snapshot NAME

Needs pages.jsonl (run extract.py first). Overwrites only inventory.csv and census.md.
Standard library only. The classes come from URL rules (RULES below, also printed in
census.md). The scripts links.py and detect.py import classify() from here.
"""
import argparse
import collections
import os
import re
import sys
from urllib.parse import unquote, urlsplit

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common

CLASSES = ["home", "page", "project", "post", "content post", "dated post", "category", "tag",
           "list page", "file", "random slug", "other"]

SYSTEM_SEGMENTS = {"cart", "search", "api", "config", "commerce", "account", "checkout",
                   "login", "sitemap.xml", "robots.txt", "static", "universal", "s3"}

RULES = [
    ("home", "the path is `/`"),
    ("file", "the path is under `/s/`, or has a file extension (pdf, doc, xlsx, jpg, png, zip, ...), "
             "or the host is a static host"),
    ("dated post", "the path holds `/yyyy/m/d/` (with or without `.html`), for example "
                   "`/content/2020/3/26/<slug>`"),
    ("category", "a path segment is `category`, for example `/content/category/Visie`"),
    ("tag", "a path segment is `tag`"),
    ("random slug", "the last segment looks machine-made (see RANDOM below); this class wins over "
                    "content post, project, post, list page, page and other. The column "
                    "`structure` keeps the class the URL would have had"),
    ("content post", "`/content/<slug>`: two segments, the first is `content`"),
    ("project", "`/projecten/<slug>`: two segments, the first is `projecten`"),
    ("post", "`/posts/<slug>` or `/posts-en/<slug>`: two segments"),
    ("list page", "a path that is the parent of at least 2 other URLs in the snapshot or the "
                  "sitemap (for example `/projecten`, `/posts`, `/content`)"),
    ("other", "a system path (/cart, /search, /api, /config, /commerce, /account, /checkout, "
              "/login, /sitemap.xml, /robots.txt), or an address that is not on the own hosts"),
    ("page", "everything else: a path that no rule above matches, for example `/visie`"),
]

RANDOM_RULES = [
    "a UUID",
    "8 or more hexadecimal characters only",
    "6 or more digits only",
    "no hyphen, 8 or more characters, both letters and digits",
    "no hyphen, 10 or more letters, fewer than 15 percent vowels",
    "the last hyphen part has exactly 5 characters, both lowercase letters and digits, "
    "for example `-jf6j5` (Squarespace adds this to a duplicate slug)",
]

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
DATED_RE = re.compile(r"/\d{4}/\d{1,2}/\d{1,2}/")


def looks_random(slug):
    s = slug.lower()
    if s.endswith(".html"):
        s = s[:-5]
    if not s:
        return False
    if UUID_RE.match(s):
        return True
    if re.fullmatch(r"[0-9a-f]{8,}", s) and re.search(r"\d", s):
        return True
    if re.fullmatch(r"\d{6,}", s):
        return True
    has_l, has_d = re.search(r"[a-z]", s), re.search(r"\d", s)
    if "-" not in s and len(s) >= 8 and re.fullmatch(r"[a-z0-9]+", s) and has_l and has_d:
        return True
    if "-" not in s and len(s) >= 10 and re.fullmatch(r"[a-z]+", s):
        vowels = sum(1 for ch in s if ch in "aeiouy")
        if vowels / len(s) < 0.15:
            return True
    last = s.rsplit("-", 1)[-1]
    if "-" in s and len(last) == 5 and re.fullmatch(r"[a-z0-9]{5}", last) \
            and re.search(r"[a-z]", last) and re.search(r"\d", last):
        return True
    return False


def parent_set(paths):
    """Paths that are the parent of at least 2 other paths."""
    counts = collections.Counter()
    for p in set(paths):
        segs = [s for s in p.split("/") if s]
        for i in range(1, len(segs)):
            counts["/" + "/".join(segs[:i])] += 1
    return {p for p, n in counts.items() if n >= 2}


def classify_one(url, parents):
    """Return (class, structure, random_slug). structure ignores the random-slug rule."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    path = unquote(parts.path or "/")
    if path != "/":
        path = path.rstrip("/") or "/"
    if common.is_file_url(url):
        return "file", "file", False
    if host and common.host_kind(host) == "external":
        return "other", "other", False
    if path == "/":
        return "home", "home", False
    segs = [s for s in path.split("/") if s]
    if DATED_RE.search(path + "/"):
        return "dated post", "dated post", False
    if "category" in segs[:-1] or segs[-1:] == ["category"]:
        return "category", "category", False
    if "tag" in segs[:-1] or segs[-1:] == ["tag"]:
        return "tag", "tag", False
    first = segs[0].lower()
    if first in SYSTEM_SEGMENTS:
        return "other", "other", False
    if first == "content" and len(segs) == 2:
        structure = "content post"
    elif first == "projecten" and len(segs) == 2:
        structure = "project"
    elif first in ("posts", "posts-en") and len(segs) == 2:
        structure = "post"
    elif path in parents:
        structure = "list page"
    else:
        structure = "page"
    rand = structure != "list page" and looks_random(segs[-1])
    return ("random slug" if rand else structure), structure, rand


def classify_all(urls):
    """Classify a set of URLs. The list-page rule looks at the whole set."""
    urls = list(urls)
    parents = parent_set(unquote(urlsplit(u).path or "/") for u in urls
                         if common.host_kind(urlsplit(u).hostname) != "external")
    return {u: classify_one(u, parents) for u in urls}


# ---------------------------------------------------------------- inventory

def build_inventory(snap):
    records = common.read_fetched(snap)
    pages = {}
    for row in common.read_pages(snap):
        pages[row.get("fetched_line")] = row
    sitemap = common.load_sitemap(snap, records)
    sm_paths = sitemap["paths"]
    skipped = common.read_skipped(snap)
    rows, seen = [], set()
    for rec in records:
        url = rec["url"]
        if url in seen:
            continue
        seen.add(url)
        status = common.own_status(rec)
        page = pages.get(rec.get("line"))
        ctype = str(rec.get("content_type") or "").lower()
        why, canon_self, canon_issue = [], "", ""
        final_url = rec.get("final_url") or url
        redirected = len(rec.get("hops") or []) > 1
        if rec.get("error") and not rec.get("file") and not status:
            why.append("fetch-error")
        if isinstance(status, int) and status != 200:
            why.append(("redirect-%d" if 300 <= status < 400 else "status-%d") % status)
        elif status is None:
            why.append("no-status")
        if page and not page.get("error"):
            robots = ((page.get("meta_robots") or "") + "," + (page.get("meta_googlebot") or "")).lower()
            if "noindex" in robots:
                why.append("noindex-meta")
            if not redirected:
                issue = common.canonical_issue(page.get("canonical"), final_url)
                canon_self = "yes" if issue is None else "no"
                canon_issue = issue or ""
                if issue not in (None, "missing"):
                    why.append("canonical-" + issue)
        elif rec.get("method") == "HEAD" or common.is_file_url(url):
            pass  # a file: indexable when it answers 200
        elif rec.get("file"):
            why.append("not-extracted" if rec["file"].endswith(".html") else "not-html")
        rows.append({"url": url, "status": status if status is not None else "",
                     "final_url": final_url if redirected else "", "why": why,
                     "canon_self": canon_self, "canon_issue": canon_issue, "source": "fetched"})
    fetched_keys = {common.path_key(r["url"]) for r in rows
                    if common.host_kind(urlsplit(r["url"]).hostname) in ("internal", "info")}
    for key, info in sm_paths.items():
        if key not in fetched_keys:
            rows.append({"url": common.BASE + key, "status": "", "final_url": "",
                         "why": ["not-fetched"], "canon_self": "", "canon_issue": "",
                         "source": "sitemap-only"})
    for url, reason, _ in skipped:
        if reason.startswith("robots-disallow") and url not in seen:
            seen.add(url)
            rows.append({"url": url, "status": "", "final_url": "",
                         "why": [reason], "canon_self": "", "canon_issue": "",
                         "source": "robots-disallowed"})
    classes = classify_all(r["url"] for r in rows)
    out = []
    for r in rows:
        cls, structure, rand = classes[r["url"]]
        host_ok = common.host_kind(urlsplit(r["url"]).hostname) in ("internal", "info")
        in_sm = "yes" if host_ok and common.path_key(r["url"]) in sm_paths else "no"
        why = r["why"]
        if not why:
            indexable = "yes"
        elif why == ["not-fetched"]:
            indexable = "unknown"
        else:
            indexable = "no"
        out.append({"url": r["url"], "class": cls, "structure": structure,
                    "random_slug": "yes" if rand else "no", "in_sitemap": in_sm,
                    "status": r["status"], "final_url": r["final_url"], "indexable": indexable,
                    "why_not": ";".join(why), "canonical_self": r["canon_self"],
                    "canonical_issue": r["canon_issue"], "source": r["source"]})
    return out, sitemap, skipped, records


FIELDS = ["url", "class", "in_sitemap", "status", "indexable", "why_not", "canonical_self",
          "structure", "random_slug", "canonical_issue", "final_url", "source"]


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join(" --- " for _ in header) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(lines)


def build_report(snap, inv, sitemap, skipped, records):
    name = os.path.basename(snap)
    by_class = collections.defaultdict(list)
    for r in inv:
        by_class[r["class"]].append(r)
    lines = ["# Census of snapshot " + name, "",
             "Crawl: " + common.crawl_state(snap), "",
             "Rows in inventory.csv: %d (fetched %d, sitemap only %d, robots-disallowed %d)."
             % (len(inv), sum(r["source"] == "fetched" for r in inv),
                sum(r["source"] == "sitemap-only" for r in inv),
                sum(r["source"] == "robots-disallowed" for r in inv)),
             "`status` is the status the URL itself answered (the first hop). `indexable`: "
             "yes, no, or unknown (a sitemap URL not fetched yet). A file is indexable when it "
             "answers 200. The response headers are not in the snapshot, so `X-Robots-Tag` is "
             "not part of `indexable`.", "",
             "## Counts per class", ""]
    header = ["class", "urls", "in sitemap", "status 200", "redirect (3xx)", "other status",
              "not fetched", "indexable yes", "indexable no", "indexable unknown",
              "canonical self no"]
    trs = []
    totals = [0] * (len(header) - 1)
    for cls in CLASSES:
        rs = by_class.get(cls, [])
        vals = [len(rs),
                sum(r["in_sitemap"] == "yes" for r in rs),
                sum(r["status"] == 200 for r in rs),
                sum(isinstance(r["status"], int) and 300 <= r["status"] < 400 for r in rs),
                sum(isinstance(r["status"], int) and r["status"] != 200
                    and not 300 <= r["status"] < 400 for r in rs),
                sum(r["status"] == "" for r in rs),
                sum(r["indexable"] == "yes" for r in rs),
                sum(r["indexable"] == "no" for r in rs),
                sum(r["indexable"] == "unknown" for r in rs),
                sum(r["canonical_self"] == "no" for r in rs)]
        totals = [a + b for a, b in zip(totals, vals)]
        trs.append([cls] + vals)
    trs.append(["**total**"] + totals)
    lines += [table(header, trs), "", "## Rules per class", "",
              "A URL gets the first class whose rule matches, in this order: file, home, "
              "dated post, category, tag, then the random-slug test, then content post, "
              "project, post, list page, page. `other` is for system paths and other hosts.", ""]
    lines.append(table(["class", "rule"], [[c, d] for c, d in RULES]))
    lines += ["", "Random slug, the last segment is machine-made when it matches one of:", ""]
    lines += ["- " + r for r in RANDOM_RULES]
    parents = sorted({r["url"] for r in inv if r["class"] == "list page"})
    lines += ["", "List pages found by the parent rule (%d): %s" %
              (len(parents), ", ".join("`%s`" % urlsplit(u).path for u in parents[:40]) or "none"), ""]
    lines += ["## Random slug against structure", "",
              "`structure` is the class without the random-slug rule. The count shows how many "
              "URLs of each structure also look machine-made.", ""]
    cross = collections.Counter(r["structure"] for r in inv if r["random_slug"] == "yes")
    lines.append(table(["structure", "urls with a random slug"],
                       [[k, v] for k, v in sorted(cross.items())] or [["-", 0]]))
    lines += ["", "## Sitemap", ""]
    hosts = collections.Counter(i["host"] for i in sitemap["paths"].values())
    lines.append("Sitemap file(s): %s. URLs: %d. Hosts in `<loc>`: %s." % (
        ", ".join(sitemap["files"]) or "none found yet", len(sitemap["paths"]),
        ", ".join("%s %d" % kv for kv in hosts.most_common()) or "none"))
    lines.append("Sitemap URLs are compared by path, because the crawl maps `forerunner.info` "
                 "to `www.forerunner.nl`.")
    lines += ["", "## Skipped by the crawl (skipped.csv)", ""]
    reasons = collections.Counter(
        "robots-disallow" if r[1].startswith("robots-disallow") else r[1].split(" (")[0]
        for r in skipped)
    lines.append(table(["reason", "rows"], [[k, v] for k, v in sorted(reasons.items())] or [["-", 0]]))
    offsets = sum(1 for r in skipped if r[1] == "query" and "offset=" in r[0])
    queries = sum(1 for r in skipped if r[1] == "query")
    lines += ["", "Query forms skipped: %d (of which `?offset=`: %d). The crawl fetches no query "
              "string, so they are not in inventory.csv." % (queries, offsets), ""]
    reasons_why = collections.Counter(w for r in inv for w in r["why_not"].split(";") if w)
    lines += ["## Why not indexable", ""]
    lines.append(table(["reason", "urls"], [[k, v] for k, v in reasons_why.most_common()] or [["-", 0]]))
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write crawl/NAME/inventory.csv and census.md.")
    ap.add_argument("--snapshot", required=True)
    args = ap.parse_args(argv)
    snap = common.snapshot_dir(args.snapshot)
    inv, sitemap, skipped, records = build_inventory(snap)
    inv.sort(key=lambda r: (CLASSES.index(r["class"]), r["url"]))
    common.write_atomic(os.path.join(snap, "inventory.csv"),
                        common.csv_text([[r[f] for f in FIELDS] for r in inv], FIELDS))
    common.write_atomic(os.path.join(snap, "census.md"),
                        build_report(snap, inv, sitemap, skipped, records))
    print("inventory.csv: %d rows; census.md written | crawl: %s" % (len(inv), common.crawl_state(snap)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
