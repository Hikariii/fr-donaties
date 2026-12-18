#!/usr/bin/env python3
"""diff.py: compare two crawl snapshots page by page (the fix check).

    python3 diff.py --old NAME --new NAME [--out DIR] [--expected FILE] [--probe FILE] [--strict]

NAME is a folder under $FR_SEO_DATA/crawl/ (or a path to a snapshot folder). Standard library only.
Reads, never writes, the two snapshots. Writes into crawl/<new>/diff-<old>/ (or --out):

    diff.md      for a person: totals, possible regressions first, then the details
    diff.json    the same data in a stable structure (sorted keys, no time stamps)
    expected.md  only with --expected FILE: pass or fail per line, against the NEW snapshot

Needs fetched.jsonl in both snapshots. pages.jsonl, links.csv, detected.jsonl, inventory.csv and
the sitemap in raw/ are optional: a section whose input is missing says so and is skipped.
The README of this folder describes the sections and the format of the expectations file.
"""
import argparse
import collections
import csv
import difflib
import json
import os
import re
import sys
import unicodedata
from urllib.parse import urlsplit

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common
import extract

FULL = 300            # longest list written out in diff.md (diff.json keeps everything)
SHORT = 25            # list length in the detected and regression sections
MIN_LINE = 20         # text lines shorter than this are ignored
MAX_TEXT_LINES = 12   # changed text lines shown per page in diff.md
WORD_PCT, WORD_ABS = 0.05, 20     # a word count change counts above both
LOST_WORDS_PCT = 0.30             # regression: more than 30% of the words gone (and WORD_ABS words)
WATCH_HOSTS = ("forerunner.info", "forerunner-info.appspot.com", "go.forerunner.nl")
LIST_CLASSES = ("category", "tag", "list page")
LIST_PATHS = ("/posts", "/posts-en", "/projecten", "/content", "/nieuws")
MULTI_RULES = ("info_link_in_content", "jsonld_property_empty")   # more than one line per page

FIELDS = [   # (field, label)
    ("title", "title"), ("meta_description", "description"), ("canonical", "canonical"),
    ("meta_robots", "robots meta"), ("meta_googlebot", "googlebot meta"), ("h1", "H1"),
    ("words", "word count"), ("og_image", "og:image"),
    ("structured_data", "structured data types"), ("hreflang", "hreflang"),
]
LABEL = dict(FIELDS)


# ---------------------------------------------------------------- small helpers

def ukey(url):
    """Page key: host + path, so http/https and a trailing slash do not matter. No query."""
    parts = urlsplit(url.strip())
    path = parts.path or "/"
    if path != "/":
        path = path.rstrip("/") or "/"
    return (parts.hostname or "").lower() + path


def short(url):
    if url is None:
        return "-"
    return url[len(common.BASE):] or "/" if url.startswith(common.BASE) else url


def norm_ws(value):
    return re.sub(r"\s+", " ", value).strip() if isinstance(value, str) else value


def norm_text(value):
    value = unicodedata.normalize("NFC", value or "")
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"')):
        value = value.replace(a, b)
    return norm_ws(value)


def is_empty(value):
    return value is None or value == "" or value == [] or value == {}


def cell(value, limit=140):
    if value is None or value == "" or value == []:
        text = "(none)"
    elif isinstance(value, list):
        text = " | ".join(str(v) if not isinstance(v, (list, tuple)) else " ".join(map(str, v)) for v in value)
    else:
        text = str(value)
    text = text.replace("|", "\\|").replace("\n", " ")
    return text if len(text) <= limit else text[:limit - 3] + "..."


def stat(value):
    return "err" if value is None else str(value)


def resolve_snapshot(arg):
    if arg and "/" not in arg and os.path.isdir(os.path.join(common.CRAWL_ROOT, arg)):
        path = os.path.join(common.CRAWL_ROOT, arg)
    elif arg and os.path.isdir(arg):
        path = os.path.abspath(arg)
    else:
        sys.exit("snapshot not found (a folder under crawl/ or a path): %s" % arg)
    if not os.path.exists(os.path.join(path, "fetched.jsonl")):
        sys.exit("no fetched.jsonl in " + path)
    return path


# ---------------------------------------------------------------- one snapshot

def redirect_count(hops):
    return sum(1 for h in hops if isinstance(h.get("status"), int) and 300 <= h["status"] < 400)


def entry_of(rec, key):
    hops = rec.get("hops") or []
    return {
        "key": key, "url": rec["url"], "kind": "page" if rec.get("method") == "GET" else "file",
        "status": common.own_status(rec), "final_status": rec.get("status"),
        "final_url": rec.get("final_url") or rec["url"],
        "chain": [(h.get("status"), h.get("url")) for h in hops],
        "redirects": redirect_count(hops), "found_on": rec.get("found_on"),
        "error": rec.get("error"), "aliases": [],
    }


def pick(items, score):
    """Best item per key (highest score, first wins a tie); the others become aliases."""
    best, aliases = {}, collections.defaultdict(list)
    for key, url, item in items:
        s = score(item)
        if key not in best:
            best[key] = (s, url, item)
        elif s > best[key][0]:
            aliases[key].append(best[key][1])
            best[key] = (s, url, item)
        else:
            aliases[key].append(url)
    return {k: v[2] for k, v in best.items()}, aliases


class Snap(object):
    def __init__(self, path):
        self.dir = path
        self.name = os.path.basename(path.rstrip("/"))
        self.records = common.read_fetched(path)
        items = [(ukey(r["url"]), r["url"], r) for r in self.records if r.get("url")]
        best, aliases = pick(items, lambda r: (0 if r.get("via") else 1,
                                               1 if r["url"].startswith("https://") else 0,
                                               1 if r.get("method") == "GET" else 0))
        self.entries = {k: entry_of(r, k) for k, r in best.items()}
        for k, a in aliases.items():
            self.entries[k]["aliases"] = sorted(set(a))
        self.have = {n: os.path.exists(os.path.join(path, n))
                     for n in ("pages.jsonl", "links.csv", "detected.jsonl", "inventory.csv")}
        self.rows, self.row_list = {}, None
        if self.have["pages.jsonl"]:
            self.row_list = common.read_jsonl(os.path.join(path, "pages.jsonl"))
            items = [(ukey(r["url"]), r["url"], r) for r in self.row_list if r.get("url") and not r.get("error")]
            self.rows, _ = pick(items, lambda r: (0 if r.get("via") else 1,
                                                  1 if r["url"].startswith("https://") else 0))
        self.inv = {}
        if self.have["inventory.csv"]:
            with open(os.path.join(path, "inventory.csv"), encoding="utf-8", newline="") as fh:
                for r in csv.DictReader(fh):
                    self.inv[ukey(r["url"])] = r.get("class") or ""
        self.link_rows = None
        if self.have["links.csv"]:
            with open(os.path.join(path, "links.csv"), encoding="utf-8", newline="") as fh:
                self.link_rows = list(csv.DictReader(fh))
        self.detected = common.read_jsonl(os.path.join(path, "detected.jsonl")) if self.have["detected.jsonl"] else None
        self.sitemap = common.load_sitemap(path, self.records)
        self._lines = {}

    def lines(self, row):
        """Text lines of the main text of one page (cached); None when the raw file is missing."""
        f = row.get("raw_file")
        if f not in self._lines:
            full = os.path.join(self.dir, f) if f else None
            self._lines[f] = page_lines(full, row) if full and os.path.exists(full) else None
        return self._lines[f]


class LineParser(extract.PageParser):
    """extract.PageParser, but a block tag ends a line (extract.py only ends a word)."""

    def block_break(self):
        self.text_in_main.append("\n")
        self.text_outside.append("\n")


def page_lines(full, row):
    with open(full, "rb") as fh:
        body = fh.read()
    p = LineParser(row.get("final_url") or row["url"])
    try:
        p.feed(extract.decode(body, row.get("content_type")))
        p.close()
    except Exception:
        pass
    parts = p.text_in_main if p.seen_main else p.text_outside
    out = []
    for line in "".join(parts).split("\n"):
        line = norm_ws(line)
        if line:
            out.append(line)
    return out


# ---------------------------------------------------------------- page fields

def fields_of(row):
    ld = sorted(t for b in row.get("jsonld") or [] for t in b.get("types") or [])
    og = row.get("og") or {}
    return {
        "title": norm_ws(row.get("title")) or None,
        "meta_description": norm_ws(row.get("meta_description")) or None,
        "canonical": (row.get("canonical") or "").strip() or None,
        "meta_robots": norm_ws(row.get("meta_robots")) or None,
        "meta_googlebot": norm_ws(row.get("meta_googlebot")) or None,
        "h1": [norm_ws(x) for x in row.get("h1") or []],
        "words": row.get("words"),
        "og_image": (og.get("image") or "").strip() or None,
        "structured_data": ld,
        "hreflang": sorted([h.get("hreflang") or "", h.get("href") or ""] for h in row.get("hreflang") or []),
    }


def classify(field, old, new):
    """Kind of change ("added", "removed", "changed", "up", "down") or None."""
    if old == new:
        return None
    if field == "words":
        if old is None or new is None:
            return None
        delta = new - old
        if abs(delta) > WORD_ABS and (old == 0 or abs(delta) / float(old) > WORD_PCT):
            return "up" if delta > 0 else "down"
        return None
    if field == "h1":
        old, new = [x for x in old if x], [x for x in new if x]
        if old == new:
            return None
    if is_empty(old) and not is_empty(new):
        return "added"
    if not is_empty(old) and is_empty(new):
        return "removed"
    return "changed"


# ---------------------------------------------------------------- text lines

MONTHS = ("januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december|"
          "january|february|march|june|july|october|sept|jan|feb|mrt|apr|jun|jul|aug|sep|okt|nov|dec")
DATE_RE = re.compile(
    r"\b(?:\d{1,2}(?:st|nd|rd|th)?[ \-./]*)?(?:%s)\b\.?(?:[ ,.\-]*\d{4})?"
    r"|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}\b|\b\d{1,2}:\d{2}\b|\b(?:19|20)\d{2}\b" % MONTHS,
    re.I)


def undate(line):
    return re.sub(r"[\W_]+", " ", DATE_RE.sub("", line)).strip().lower()


def line_diff(old_lines, new_lines):
    """(removed, added) lines of 20+ characters, without pure date changes."""
    o = [l for l in old_lines if len(l) >= MIN_LINE]
    n = [l for l in new_lines if len(l) >= MIN_LINE]
    removed, added = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, o, n, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            removed += o[i1:i2]
        if tag in ("replace", "insert"):
            added += n[j1:j2]
    # a line that only differs in a date cancels out; a line that is only a date is dropped
    ru = collections.Counter(undate(l) for l in removed)
    au = collections.Counter(undate(l) for l in added)
    cancel = ru & au

    def keep(lines):
        budget, out = dict(cancel), []
        for line in lines:
            u = undate(line)
            if not u:
                continue
            if budget.get(u, 0) > 0:
                budget[u] -= 1
                continue
            out.append(line)
        return out

    return keep(removed), keep(added)


def is_list_page(url, *snaps):
    path = urlsplit(url).path.rstrip("/") or "/"
    if path in LIST_PATHS:
        return True
    segments = path.split("/")
    if "category" in segments or "tag" in segments:
        return True
    key = ukey(url)
    return any(s.inv.get(key) in LIST_CLASSES for s in snaps)


# ---------------------------------------------------------------- links

def link_label(row):
    """Why a link counts as a mixed-host link, or None."""
    kind, href = row.get("kind"), row.get("href") or ""
    if kind == "info":
        return "forerunner.info"
    host = (urlsplit(row.get("target") or "").hostname or "").lower()
    if kind == "external" and host == "forerunner-info.appspot.com":
        return "forerunner-info.appspot.com"
    if kind == "internal" and "://" in href:
        p = urlsplit(href)
        if (p.hostname or "").lower() != common.HOST:
            return "own site without www (%s)" % (p.hostname or "").lower()
        if p.scheme.lower() != "https":
            return "own site over http"
    return None


def watch_label(row):
    if row.get("kind") == "info":
        return "forerunner.info"
    host = (urlsplit(row.get("target") or "").hostname or "").lower()
    return host if host in WATCH_HOSTS else None


def link_sets(snap):
    """(source -> {internal target keys}, {(source, target) pairs}, {(source, target, label)})."""
    by_source, pairs, mixed = collections.defaultdict(set), set(), set()
    for r in snap.link_rows:
        s = ukey(r["source"])
        if r["kind"] == "internal":
            t = ukey(r["target"])
            by_source[s].add(t)
            pairs.add((s, t))
        label = link_label(r)
        if label:
            mixed.add((s, ukey(r["target"]), label))
    return by_source, pairs, mixed


def watch_counts(snap):
    out = {h: {"links": 0, "pages": set()} for h in WATCH_HOSTS}
    for r in snap.link_rows:
        label = watch_label(r)
        if label:
            out[label]["links"] += 1
            out[label]["pages"].add(ukey(r["source"]))
    return {h: {"links": v["links"], "pages": len(v["pages"])} for h, v in out.items()}


def is_dead(snap, key):
    e = snap.entries.get(key)
    if not e:
        return False
    return any(isinstance(s, int) and s >= 400 for s in (e["status"], e["final_status"]))


# ---------------------------------------------------------------- the comparison

def compare(old, new):
    R = {"tool": "diff.py", "format": 1, "notes": []}
    notes = R["notes"]
    R["old"] = describe(old)
    R["new"] = describe(new)
    if old.dir == new.dir:
        notes.append("Old and new are the same snapshot: every section should be empty.")
    for s in ([old] if old.dir == new.dir else [old, new]):
        if "NOT finished" in common.crawl_state(s.dir):
            notes.append("Snapshot %s: crawl NOT finished, counts are partial." % s.name)

    # ---- URLs
    ok, nk = set(old.entries), set(new.entries)
    both = sorted(ok & nk)
    only_old, only_new = sorted(ok - nk), sorted(nk - ok)
    by_kind = collections.Counter(("page" if "page" in (old.entries[k]["kind"], new.entries[k]["kind"]) else "file")
                                  for k in both)
    differ = [(old.entries[k]["url"], new.entries[k]["url"]) for k in both if old.entries[k]["url"] != new.entries[k]["url"]]
    R["urls"] = {
        "in_both": len(both), "in_both_pages": by_kind["page"], "in_both_files": by_kind["file"],
        "only_old": [url_item(old.entries[k]) for k in only_old],
        "only_new": [url_item(new.entries[k]) for k in only_new],
        "only_old_pages": sum(1 for k in only_old if old.entries[k]["kind"] == "page"),
        "only_new_pages": sum(1 for k in only_new if new.entries[k]["kind"] == "page"),
        "matched_despite_spelling": [{"old": a, "new": b} for a, b in differ],
    }
    if differ:
        notes.append("%d URL(s) are the same page in both snapshots although they are written differently "
                     "(trailing slash or http/https); they are compared as one page." % len(differ))
    for s in ([old] if old.dir == new.dir else [old, new]):
        n = sum(1 for e in s.entries.values() if e["aliases"])
        if n:
            notes.append("Snapshot %s: %d page(s) also appear under another spelling (the http:// hop of a "
                         "redirect chain); the https form is used." % (s.name, n))

    # ---- status
    groups = collections.defaultdict(list)
    for k in both:
        a, b = old.entries[k]["status"], new.entries[k]["status"]
        if a != b:
            groups[(a, b)].append(new.entries[k]["url"])
    R["status_changes"] = {
        "total": sum(len(v) for v in groups.values()),
        "groups": [{"old": a, "new": b, "count": len(u), "urls": sorted(u)}
                   for (a, b), u in sorted(groups.items(), key=lambda kv: (stat(kv[0][0]), stat(kv[0][1])))],
    }

    # ---- redirects
    red = []
    for k in both:
        a, b = old.entries[k], new.entries[k]
        if not (a["redirects"] or b["redirects"]):
            continue      # no redirect on either side: a status change is in the status section
        if (a["chain"], a["final_url"], a["final_status"]) != (b["chain"], b["final_url"], b["final_status"]):
            red.append({"url": b["url"], "old": chain_item(a), "new": chain_item(b)})
    R["redirects"] = red

    # ---- page fields
    R["pages"] = page_section(old, new, both, notes)

    # ---- text
    R["text"] = text_section(old, new, both, notes)

    # ---- links
    R["links"] = links_section(old, new, both, notes)

    # ---- sitemap
    R["sitemap"] = sitemap_section(old, new, notes)

    # ---- detected
    R["detected"] = detected_section(old, new, notes)

    # ---- regressions
    R["regressions"] = regressions(old, new, both, R)
    return R


def describe(s):
    return {
        "name": s.name, "records": len(s.records), "urls": len(s.entries),
        "files": {n: s.have[n] for n in sorted(s.have)},
        "sitemap_files": s.sitemap["files"], "crawl": common.crawl_state(s.dir),
    }


def url_item(e):
    return {"url": e["url"], "kind": e["kind"], "status": e["status"], "found_on": e["found_on"]}


def chain_item(e):
    return {"hops": e["redirects"], "chain": [[s, u] for s, u in e["chain"]],
            "final_url": e["final_url"], "final_status": e["final_status"]}


def page_section(old, new, both, notes):
    if old.row_list is None or new.row_list is None:
        missing = [s.name for s in (old, new) if s.row_list is None]
        notes.append("Page fields and text: skipped, no pages.jsonl in %s (run extract.py)." % ", ".join(missing))
        return {"available": False, "compared": 0, "changed": 0, "groups": [], "changes": []}
    changes, grouped = [], collections.defaultdict(list)
    compared = 0
    for k in both:
        a, b = old.entries[k], new.entries[k]
        ra, rb = old.rows.get(k), new.rows.get(k)
        if a["status"] != 200 or b["status"] != 200 or not ra or not rb:
            continue
        compared += 1
        fa, fb = fields_of(ra), fields_of(rb)
        ch = {}
        for field, _ in FIELDS:
            kind = classify(field, fa[field], fb[field])
            if kind:
                ch[field] = {"kind": kind, "old": fa[field], "new": fb[field]}
                grouped[(field, kind)].append((b["url"], fa[field], fb[field]))
        if ch:
            changes.append({"url": b["url"], "changes": ch})
    order = [f for f, _ in FIELDS]
    groups = []
    for (field, kind), items in sorted(grouped.items(), key=lambda kv: (order.index(kv[0][0]), kv[0][1])):
        groups.append({"field": field, "kind": kind, "label": "%s %s" % (LABEL[field], kind),
                       "count": len(items), "urls": sorted(i[0] for i in items),
                       "items": [{"url": u, "old": o, "new": n} for u, o, n in sorted(items, key=lambda i: i[0])]})
    return {"available": True, "compared": compared, "changed": len(changes), "groups": groups, "changes": changes}


def text_section(old, new, both, notes):
    out = {"available": False, "compared": 0, "pages": [], "list_pages": [], "ignored_whitespace_or_date": [],
           "unreadable": []}
    if old.row_list is None or new.row_list is None:
        return out
    out["available"] = True
    for k in both:
        a, b = old.entries[k], new.entries[k]
        ra, rb = old.rows.get(k), new.rows.get(k)
        if a["status"] != 200 or b["status"] != 200 or not ra or not rb:
            continue
        out["compared"] += 1
        if ra.get("text_hash") == rb.get("text_hash"):
            continue
        la, lb = old.lines(ra), new.lines(rb)
        if la is None or lb is None:
            out["unreadable"].append(b["url"])
            continue
        removed, added = line_diff(la, lb)
        if not removed and not added:
            out["ignored_whitespace_or_date"].append(b["url"])
        elif is_list_page(b["url"], old, new):
            out["list_pages"].append({"url": b["url"], "added": len(added), "removed": len(removed)})
        else:
            out["pages"].append({"url": b["url"], "added": added, "removed": removed})
    if out["unreadable"]:
        notes.append("Text: %d page(s) skipped, the raw file is missing in one snapshot." % len(out["unreadable"]))
    return out


def links_section(old, new, both, notes):
    out = {"available": False}
    if old.link_rows is None or new.link_rows is None:
        missing = [s.name for s in (old, new) if s.link_rows is None]
        notes.append("Links: skipped, no links.csv in %s (run links.py)." % ", ".join(missing))
        return out
    sa, pa, ma = link_sets(old)
    sb, pb, mb = link_sets(new)
    both_set = set(both)
    per_source, per_target = [], collections.defaultdict(lambda: {"added_on": [], "removed_on": []})
    for s in sorted(both_set & (set(sa) | set(sb))):
        add, rem = sorted(sb.get(s, set()) - sa.get(s, set())), sorted(sa.get(s, set()) - sb.get(s, set()))
        if not (add or rem):
            continue
        per_source.append({"source": new.entries[s]["url"], "added": [full(new, t) for t in add],
                           "removed": [full(old, t) for t in rem]})
        for t in add:
            per_target[t]["added_on"].append(new.entries[s]["url"])
        for t in rem:
            per_target[t]["removed_on"].append(new.entries[s]["url"])
    targets = []
    for t, v in per_target.items():
        e = new.entries.get(t) or old.entries.get(t)
        targets.append({"target": e["url"] if e else "https://" + t, "added_on": len(v["added_on"]),
                        "removed_on": len(v["removed_on"]), "added_sources": sorted(v["added_on"]),
                        "removed_sources": sorted(v["removed_on"])})
    targets.sort(key=lambda x: (-(x["added_on"] + x["removed_on"]), x["target"]))
    wa, wb = watch_counts(old), watch_counts(new)
    dead_new = sorted(p for p in pb if is_dead(new, p[1]) and not (p in pa and is_dead(old, p[1])))
    fixed = sorted(p for p in pa if is_dead(old, p[1]) and p[0] in both_set and not (p in pb and is_dead(new, p[1])))

    def dead_items(pairs, snap_s, snap_t):
        by_t = collections.defaultdict(list)
        for s, t in pairs:
            by_t[t].append(full(snap_s, s))
        return [{"target": full(snap_t, t), "status": snap_t.entries[t]["status"],
                 "final_status": snap_t.entries[t]["final_status"], "count": len(v), "sources": sorted(v)}
                for t, v in sorted(by_t.items(), key=lambda kv: (-len(kv[1]), kv[0]))]

    out.update({
        "available": True,
        "pages_in_both_with_changes": len(per_source),
        "targets": targets, "sources": per_source,
        "watch_hosts": {h: {"old": wa[h], "new": wb[h]} for h in WATCH_HOSTS},
        "new_dead": dead_items(dead_new, new, new), "new_dead_count": len(dead_new),
        "fixed_dead": dead_items(fixed, old, old), "fixed_dead_count": len(fixed),
        "new_mixed_host": sorted(({"label": l, "source": full(new, s), "target": full(new, t)}
                                  for s, t, l in (mb - ma)),
                                 key=lambda x: (x["label"], x["source"], x["target"])),
    })
    return out


def full(snap, key):
    e = snap.entries.get(key)
    return e["url"] if e else "https://" + key


def sitemap_section(old, new, notes):
    a, b = old.sitemap, new.sitemap
    if not a["files"] and not b["files"]:
        notes.append("Sitemap: no sitemap in either snapshot.")
        return {"available": False}
    if not a["files"] or not b["files"]:
        notes.append("Sitemap: only %s has one; no comparison." % (new.name if b["files"] else old.name))
        return {"available": False}
    pa, pb = a["paths"], b["paths"]

    def hosts(p):
        return dict(sorted(collections.Counter(v["host"] for v in p.values()).items()))

    return {"available": True, "old_count": len(pa), "new_count": len(pb),
            "added": sorted(pb[k]["loc"] for k in set(pb) - set(pa)),
            "removed": sorted(pa[k]["loc"] for k in set(pa) - set(pb)),
            "hosts_old": hosts(pa), "hosts_new": hosts(pb)}


def detected_section(old, new, notes):
    if old.detected is None or new.detected is None:
        missing = [s.name for s in (old, new) if s.detected is None]
        notes.append("Detected problems: skipped, no detected.jsonl in %s (run detect.py)." % ", ".join(missing))
        return {"available": False}

    def index(snap):
        d = collections.defaultdict(list)
        for x in snap.detected:
            disc = x.get("observed") if x["rule"] in MULTI_RULES else ""
            d[(x["rule"], ukey(x["url"]), disc)].append(x)
        return d

    ia, ib = index(old), index(new)
    rules = collections.defaultdict(lambda: {"fixed": 0, "new": 0, "unchanged": 0, "fixed_gone": 0,
                                             "new_page": 0, "fixed_urls": [], "new_urls": []})
    changed_obs = []
    for key in sorted(set(ia) | set(ib)):
        la, lb = ia.get(key, []), ib.get(key, [])
        rule, url_key = key[0], key[1]
        common_n = min(len(la), len(lb))
        r = rules[rule]
        r["unchanged"] += common_n
        for x, y in zip(la[:common_n], lb[:common_n]):
            if x.get("observed") != y.get("observed"):
                changed_obs.append({"rule": rule, "url": y["url"], "old": x.get("observed"), "new": y.get("observed")})
        for x in la[common_n:]:
            if url_key in new.entries:
                r["fixed"] += 1
                r["fixed_urls"].append(x["url"])
            else:
                r["fixed_gone"] += 1
        for y in lb[common_n:]:
            r["new"] += 1
            r["new_urls"].append(y["url"])
            if url_key not in old.entries:
                r["new_page"] += 1
    out_rules = {}
    for rule, r in sorted(rules.items()):
        out_rules[rule] = dict(r, fixed_urls=sorted(set(r["fixed_urls"])), new_urls=sorted(set(r["new_urls"])))
    changed_obs.sort(key=lambda x: (x["rule"], x["url"]))
    return {"available": True, "rules": out_rules, "observed_changed": changed_obs,
            "totals": {k: sum(r[k] for r in rules.values()) for k in ("fixed", "new", "unchanged", "fixed_gone")}}


def regressions(old, new, both, R):
    out = {"lost_title": [], "lost_description": [], "lost_h1": [], "lost_words": [],
           "new_errors": [], "new_long_redirects": [], "new_mixed_host_links": []}
    for ch in R["pages"]["changes"]:
        c = ch["changes"]
        if "title" in c and c["title"]["kind"] == "removed":
            out["lost_title"].append({"url": ch["url"], "old": c["title"]["old"]})
        if "meta_description" in c and c["meta_description"]["kind"] == "removed":
            out["lost_description"].append({"url": ch["url"], "old": c["meta_description"]["old"]})
        if "h1" in c and c["h1"]["kind"] == "removed":
            out["lost_h1"].append({"url": ch["url"], "old": c["h1"]["old"]})
    # words: lost more than 30% and more than WORD_ABS words (a small drop is not a regression)
    if R["pages"].get("available"):
        for k in both:
            ra, rb = old.rows.get(k), new.rows.get(k)
            if not ra or not rb or old.entries[k]["status"] != 200 or new.entries[k]["status"] != 200:
                continue
            wa, wb = ra.get("words"), rb.get("words")
            if isinstance(wa, int) and isinstance(wb, int) and wa - wb > WORD_ABS and wb < (1 - LOST_WORDS_PCT) * wa:
                out["lost_words"].append({"url": new.entries[k]["url"], "old": wa, "new": wb})
    bad = lambda e: e is not None and any(isinstance(s, int) and s >= 400 for s in (e["status"], e["final_status"]))
    for k in sorted(new.entries):
        e, o = new.entries[k], old.entries.get(k)
        if bad(e) and not bad(o):
            out["new_errors"].append({"url": e["url"], "old_status": o["status"] if o else None,
                                      "new_status": e["status"], "final_status": e["final_status"],
                                      "in_old": o is not None})
        if e["redirects"] > 1 and (o is None or o["redirects"] < e["redirects"]):
            out["new_long_redirects"].append({"url": e["url"], "hops": e["redirects"],
                                              "chain": [[s, u] for s, u in e["chain"]], "in_old": o is not None})
    if R["links"].get("available"):
        out["new_mixed_host_links"] = R["links"]["new_mixed_host"]
    for v in out.values():
        v.sort(key=lambda x: (x["url"] if "url" in x else x["source"]))
    out["total"] = sum(len(v) for v in out.values())
    return out


# ---------------------------------------------------------------- expectations

TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\S+')


def tokens(line):
    out = []
    for t in TOKEN.findall(line):
        if t.startswith('"') and t.endswith('"') and len(t) >= 2:
            t = re.sub(r"\\(.)", r"\1", t[1:-1])
        out.append(t)
    return out


def as_url(spec):
    return spec if "://" in spec else common.BASE + (spec if spec.startswith("/") else "/" + spec)


def read_probe(path):
    """fetch.py reports (one JSON object after the other, any layout) or fetched.jsonl lines."""
    text, pos, out = common.read_text(path), 0, {}
    dec = json.JSONDecoder()
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            break
        try:
            obj, pos = dec.raw_decode(text, pos)
        except ValueError:
            sys.exit("probe file %s: not JSON near character %d" % (path, pos))
        url = obj.get("requested") or obj.get("url")
        if not url:
            continue
        rec = {"url": url, "hops": obj.get("hops") or [], "final_url": obj.get("final_url") or url,
               "status": obj.get("final_status", obj.get("status")), "method": "GET"}
        out[ukey(url)] = entry_of(rec, ukey(url))
    return out


def link_matches(spec, kind, item):
    if spec.startswith("/"):
        return kind == "internal" and ukey(item["target"]) == ukey(common.BASE + spec)
    if "://" in spec:
        return common.norm_url(item["target"]) == common.norm_url(spec)
    host = spec.lower()
    if host in common.INFO_HOSTS:
        return kind == "info"
    return kind != "info" and (urlsplit(item["target"]).hostname or "").lower() == host


def page_links(row):
    for kind in ("internal", "info", "external"):
        for item in (row.get("links") or {}).get(kind, []):
            yield kind, item


def check_line(parts, new, probe):
    """-> (ok, reason, missing): missing is True when the URL is not in the snapshot."""
    cmd = parts[0]
    no_pages = (False, "no pages.jsonl in the new snapshot (run extract.py)", False)

    def entry(spec):
        return new.entries.get(ukey(as_url(spec))) or probe.get(ukey(as_url(spec)))

    if cmd == "status" and len(parts) == 3:
        e = entry(parts[1])
        if not e:
            return False, "not in the snapshot (never requested): probe it with fetch.py", True
        return e["status"] == int(parts[2]), "answers %s" % stat(e["status"]), False
    if cmd == "redirect" and len(parts) == 5 and parts[2] == "->":
        e = entry(parts[1])
        if not e:
            return False, "not in the snapshot (never requested): probe it with fetch.py", True
        want = int(parts[4])
        ok = (e["status"] == want and ukey(e["final_url"]) == ukey(as_url(parts[3])) and e["final_status"] == 200)
        return ok, "first answer %s, ends on %s (%s)" % (stat(e["status"]), short(e["final_url"]),
                                                         stat(e["final_status"])), False
    if cmd == "no-link" and len(parts) >= 2:
        if new.row_list is None:
            return no_pages
        on, skip, i = None, set(), 2
        while i < len(parts):
            if parts[i] == "on" and i + 1 < len(parts):
                on = ukey(as_url(parts[i + 1]))
            elif parts[i] == "except" and i + 1 < len(parts):
                skip = set(ukey(as_url(p)) for p in parts[i + 1].split(",") if p)
            else:
                return False, "bad line: unexpected %r" % parts[i], False
            i += 2
        if on:
            row = new.rows.get(on)
            if not row:
                return False, "page not in the snapshot", True
            rows = [(on, row)]
        else:
            rows = [(k, r) for k, r in sorted(new.rows.items()) if not r.get("is_redirect_source")]
        hits = {}
        for k, row in rows:
            if k in skip:
                continue
            n = sum(1 for kind, item in page_links(row) if link_matches(parts[1], kind, item))
            if n:
                hits[k] = n
        if not hits:
            return True, "no such link on %d page(s) checked" % len([1 for k, _ in rows if k not in skip]), False
        sample = ", ".join("%s (%d)" % (short(new.entries[k]["url"] if k in new.entries else "https://" + k), n)
                           for k, n in list(hits.items())[:5])
        return False, "%d link(s) on %d page(s): %s%s" % (sum(hits.values()), len(hits), sample,
                                                          ", ..." if len(hits) > 5 else ""), False
    if cmd == "link" and len(parts) in (4, 5) and parts[2] == "->":
        if new.row_list is None:
            return no_pages
        row = new.rows.get(ukey(as_url(parts[1])))
        if not row:
            return False, "page not in the snapshot", True
        need = 1
        if len(parts) == 5:
            m = re.match(r"^x(\d+)$", parts[4])
            if not m:
                return False, "bad line: count must look like x2", False
            need = int(m.group(1))
        if "://" not in parts[3] and not parts[3].startswith("/"):
            return False, "bad line: the link target must be a path or a full URL", False
        n = sum(1 for kind, item in page_links(row) if link_matches(parts[3], kind, item))
        return n >= need, "%d such link(s), need %d" % (n, need), False
    if cmd == "text" and len(parts) == 4 and parts[2] in ("contains", "lacks"):
        if new.row_list is None:
            return no_pages
        k = ukey(as_url(parts[1]))
        e, row = new.entries.get(k), new.rows.get(k)
        if not e or not row:
            return False, "page not in the snapshot", True
        if e["status"] != 200:
            return False, "page answers %s, not 200" % stat(e["status"]), False
        lines = new.lines(row)
        if lines is None:
            return False, "raw file missing", False
        found = norm_text(parts[3]) in norm_text(" ".join(lines))
        return (found if parts[2] == "contains" else not found), \
            "text %s it" % ("has" if found else "does not have"), False
    return False, "bad line: not a known command or wrong number of words", False


def run_expected(path, new, probe):
    results = []
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            try:
                ok, reason, missing = check_line(tokens(line), new, probe)
            except (ValueError, IndexError) as exc:
                ok, reason, missing = False, "bad line: %s" % exc, False
            results.append({"line_no": n, "line": line, "ok": bool(ok), "reason": reason, "missing": bool(missing)})
    return results


# ---------------------------------------------------------------- markdown

def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def bullets(items, limit=FULL):
    out = ["- " + i for i in items[:limit]]
    if len(items) > limit:
        out.append("- ... and %d more (all in diff.json)" % (len(items) - limit))
    return out


def chain_str(c):
    return " > ".join("%s %s" % (stat(s), short(u)) for s, u in c["chain"]) or "-"


def render(R, old, new, expected):
    L = ["# Snapshot diff: %s -> %s" % (old.name, new.name), ""]
    for n in R["notes"]:
        L.append("- Note: " + n)
    if R["notes"]:
        L.append("")
    U, S, P, T, K, D, G = (R["urls"], R["status_changes"], R["pages"], R["text"], R["links"],
                           R["detected"], R["regressions"])
    L += ["## Summary", ""]
    L += table(["", "old (%s)" % old.name, "new (%s)" % new.name], [
        ["URLs", R["old"]["urls"], R["new"]["urls"]],
        ["crawl", R["old"]["crawl"], R["new"]["crawl"]]])
    L += ["",
          "- URLs in both: %d (%d pages, %d files); only in old: %d (%d pages); only in new: %d (%d pages)"
          % (U["in_both"], U["in_both_pages"], U["in_both_files"], len(U["only_old"]), U["only_old_pages"],
             len(U["only_new"]), U["only_new_pages"]),
          "- Status changes: %d. Redirect chains changed: %d." % (S["total"], len(R["redirects"]))]
    if P["available"]:
        L.append("- Pages answering 200 in both: %d; with a changed field: %d; with changed text: %d "
                 "(plus %d list pages)." % (P["compared"], P["changed"], len(T["pages"]), len(T["list_pages"])))
    if K["available"]:
        L.append("- Internal links: %d page(s) gained or lost links; new dead links: %d; fixed dead links: %d."
                 % (K["pages_in_both_with_changes"], K["new_dead_count"], K["fixed_dead_count"]))
    if D["available"]:
        L.append("- Detected problems: fixed %d, new %d, unchanged %d." % (D["totals"]["fixed"], D["totals"]["new"],
                                                                         D["totals"]["unchanged"]))
    L.append("- Possible regressions: %d." % G["total"])
    if expected is not None:
        ok = sum(1 for r in expected if r["ok"])
        L.append("- Expectations: %d pass, %d fail (see expected.md)." % (ok, len(expected) - ok))
    L.append("")

    # ---- regressions
    L += ["## Possible regressions", "",
          "Strict list: lost title, description or H1; more than 30%% (and %d words) of the text gone; new 404 or "
          "other error; new redirect chain of more than one hop; new link to forerunner.info, "
          "forerunner-info.appspot.com or an own-site link with the wrong host or http." % WORD_ABS, ""]
    if not G["total"]:
        L += ["None.", ""]
    sections = [
        ("lost_title", "Lost the title", lambda x: "%s (was: %s)" % (short(x["url"]), cell(x["old"], 80))),
        ("lost_description", "Lost the meta description", lambda x: "%s (was: %s)" % (short(x["url"]), cell(x["old"], 80))),
        ("lost_h1", "Lost the H1", lambda x: "%s (was: %s)" % (short(x["url"]), cell(x["old"], 80))),
        ("lost_words", "Lost more than 30% of the words", lambda x: "%s (%d -> %d words)" % (short(x["url"]), x["old"], x["new"])),
        ("new_errors", "New 404 or other error", lambda x: "%s (old: %s, new: %s%s)" % (
            short(x["url"]), stat(x["old_status"]) if x["in_old"] else "not in old", stat(x["new_status"]),
            "" if x["new_status"] == x["final_status"] else ", ends on %s" % stat(x["final_status"]))),
        ("new_long_redirects", "New redirect chain of more than one hop", lambda x: "%s (%d hops: %s)" % (
            short(x["url"]), x["hops"], chain_str({"chain": x["chain"]}))),
        ("new_mixed_host_links", "New mixed-host links", lambda x: "%s -> %s (%s)" % (
            short(x["source"]), short(x["target"]), x["label"])),
    ]
    for key, title, fmt in sections:
        items = G[key]
        if items:
            L += ["### %s: %d" % (title, len(items)), ""] + bullets([fmt(x) for x in items], SHORT) + [""]

    # ---- totals and status
    L += ["## URLs", "",
          "In both: %d. Only in old: %d. Only in new: %d." % (U["in_both"], len(U["only_old"]), len(U["only_new"])), ""]
    for title, items in (("Only in old", U["only_old"]), ("Only in new", U["only_new"])):
        if items:
            L += ["### %s (%d)" % (title, len(items)), ""]
            L += bullets(["%s (%s%s)" % (short(i["url"]), stat(i["status"]), ", file" if i["kind"] == "file" else "")
                          + (" <- " + short(i["found_on"]) if i["found_on"] else "") for i in items])
            L.append("")
    if U["matched_despite_spelling"]:
        L += ["### Same page, written differently (compared as one page)", ""]
        L += bullets(["%s  |  %s" % (short(m["old"]), short(m["new"])) for m in U["matched_despite_spelling"]])
        L.append("")
    L += ["## Status changes", ""]
    if not S["total"]:
        L += ["None.", ""]
    else:
        L += table(["old", "new", "URLs"], [[stat(g["old"]), stat(g["new"]), g["count"]] for g in S["groups"]]) + [""]
        for g in S["groups"]:
            L += ["### %s -> %s (%d)" % (stat(g["old"]), stat(g["new"]), g["count"]), ""]
            L += bullets([short(u) for u in g["urls"]]) + [""]

    # ---- redirects
    L += ["## Redirects", ""]
    if not R["redirects"]:
        L += ["No redirect chain changed.", ""]
    else:
        L += ["%d URL(s) with a changed chain (hops, status codes or final URL)." % len(R["redirects"]), ""]
        L += table(["URL", "old chain", "new chain"],
                   [[cell(short(r["url"])), cell(chain_str(r["old"]), 200), cell(chain_str(r["new"]), 200)]
                    for r in R["redirects"][:FULL]]) + [""]

    # ---- fields
    L += ["## Page fields (pages that answer 200 in both)", ""]
    if not P["available"]:
        L += ["Skipped: no pages.jsonl in one of the snapshots.", ""]
    elif not P["groups"]:
        L += ["%d pages compared, no field changed." % P["compared"], ""]
    else:
        L += ["%d pages compared, %d with at least one changed field. A word count counts when it moved by more "
              "than 5%% and %d words." % (P["compared"], P["changed"], WORD_ABS), ""]
        for g in P["groups"]:
            L += ["### %s: %d page(s)" % (g["label"], g["count"]), ""]
            show = g["items"] if g["count"] <= 10 else g["items"][:3]
            for i in show:
                L.append("- %s: %s -> %s" % (short(i["url"]), cell(i["old"]), cell(i["new"])))
            if g["count"] > 10:
                L += ["", "All %d:" % g["count"], ""] + bullets([short(u) for u in g["urls"]])
            L.append("")

    # ---- text
    L += ["## Text changes", ""]
    if not T["available"]:
        L += ["Skipped: no pages.jsonl in one of the snapshots.", ""]
    else:
        L += ["Main text per page, lines of %d+ characters; pure white space and date-only changes are skipped "
              "(%d page(s) had only those). At most %d lines per page." % (MIN_LINE, len(T["ignored_whitespace_or_date"]),
                                                                           MAX_TEXT_LINES), ""]
        if not T["pages"]:
            L += ["No page changed its text.", ""]
        for p in T["pages"][:FULL]:
            L += ["### %s (+%d / -%d lines)" % (short(p["url"]), len(p["added"]), len(p["removed"])), ""]
            shown = [("-", x) for x in p["removed"]] + [("+", x) for x in p["added"]]
            for sign, x in shown[:MAX_TEXT_LINES]:
                L.append("    %s %s" % (sign, x if len(x) <= 240 else x[:237] + "..."))
            if len(shown) > MAX_TEXT_LINES:
                L.append("    ... and %d more line(s)" % (len(shown) - MAX_TEXT_LINES))
            L.append("")
        if T["list_pages"]:
            L += ["### List pages whose list of items changed (%d, no line detail)" % len(T["list_pages"]), ""]
            L += bullets(["%s (+%d / -%d lines)" % (short(p["url"]), p["added"], p["removed"]) for p in T["list_pages"]])
            L.append("")

    # ---- links
    L += ["## Links", ""]
    if not K["available"]:
        L += ["Skipped: no links.csv in one of the snapshots.", ""]
    else:
        L += ["### Links to hosts that should go away or stay", ""]
        L += table(["host", "old links", "old pages", "new links", "new pages"],
                   [[h, K["watch_hosts"][h]["old"]["links"], K["watch_hosts"][h]["old"]["pages"],
                     K["watch_hosts"][h]["new"]["links"], K["watch_hosts"][h]["new"]["pages"]] for h in WATCH_HOSTS])
        L += ["", "### Internal links added and removed, per target", ""]
        if not K["targets"]:
            L += ["None.", ""]
        else:
            L += ["%d page(s) in both snapshots gained or lost an internal link. Per target (links counted once "
                  "per source page):" % K["pages_in_both_with_changes"], ""]
            L += table(["target", "added on", "removed on"],
                       [[cell(short(t["target"])), t["added_on"], t["removed_on"]] for t in K["targets"][:FULL]]) + [""]
            L += ["### Internal links added and removed, per source page", ""]
            for s in K["sources"][:60]:
                parts = ["+" + short(t) for t in s["added"][:6]] + ["-" + short(t) for t in s["removed"][:6]]
                more = len(s["added"]) + len(s["removed"]) - len(parts)
                L.append("- %s: %s%s" % (short(s["source"]), ", ".join(parts), " ... (+%d more)" % more if more > 0 else ""))
            if len(K["sources"]) > 60:
                L.append("- ... and %d more pages (all in diff.json)" % (len(K["sources"]) - 60))
            L.append("")
        for title, key, count in (("New dead internal links (target answers 404 or worse in new)", "new_dead", "new_dead_count"),
                                  ("Fixed dead internal links (dead in old, not now)", "fixed_dead", "fixed_dead_count")):
            L += ["### %s: %d link(s)" % (title, K[count]), ""]
            L += bullets(["%s (%s, on %d page(s): %s%s)" % (short(t["target"]), stat(t["final_status"]), t["count"],
                                                          ", ".join(short(s) for s in t["sources"][:3]),
                                                          ", ..." if t["count"] > 3 else "") for t in K[key]], FULL) \
                or ["None."]
            L.append("")

    # ---- sitemap
    L += ["## Sitemap", ""]
    SM = R["sitemap"]
    if not SM["available"]:
        L += ["No comparison (see the notes at the top).", ""]
    else:
        L += ["URLs: old %d, new %d. Hosts old: %s. Hosts new: %s." % (
            SM["old_count"], SM["new_count"], json.dumps(SM["hosts_old"]), json.dumps(SM["hosts_new"])), ""]
        for title, items in (("Added", SM["added"]), ("Removed", SM["removed"])):
            L += ["### %s: %d" % (title, len(items)), ""] + (bullets(items) or ["None."]) + [""]

    # ---- detected
    L += ["## Detected problems", ""]
    if not D["available"]:
        L += ["Skipped: no detected.jsonl in one of the snapshots.", ""]
    else:
        L += ["Compared by rule and URL. Fixed: in old, not in new, and the page is still in the new snapshot "
              "(\"gone\" counts lines whose page is not in the new snapshot at all).", ""]
        L += table(["rule", "fixed", "new", "unchanged", "gone"],
                   [[r, v["fixed"], v["new"], v["unchanged"], v["fixed_gone"]] for r, v in D["rules"].items()]
                   + [["**total**", D["totals"]["fixed"], D["totals"]["new"], D["totals"]["unchanged"],
                       D["totals"]["fixed_gone"]]]) + [""]
        for r, v in D["rules"].items():
            for title, key in (("fixed", "fixed_urls"), ("new", "new_urls")):
                if v[key]:
                    L += ["### %s, %s (%d URL(s))" % (r, title, len(v[key])), ""]
                    L += bullets([short(u) for u in v[key]], SHORT) + [""]
        if D["observed_changed"]:
            L += ["### Same rule and URL, other observation (%d)" % len(D["observed_changed"]), ""]
            L += bullets(["%s %s: %s -> %s" % (x["rule"], short(x["url"]), cell(x["old"], 60), cell(x["new"], 60))
                          for x in D["observed_changed"]], SHORT) + [""]
    return "\n".join(L).rstrip("\n") + "\n"


def render_expected(results, new, probe_file):
    ok = sum(1 for r in results if r["ok"])
    miss = [r for r in results if r["missing"] and not r["ok"]]
    L = ["# Expectations checked against %s" % new.name, "",
         "%d line(s): %d pass, %d fail (%d of the failures: the URL is not in the snapshot)."
         % (len(results), ok, len(results) - ok, len(miss)), ""]
    if probe_file:
        L += ["Probe file used for status and redirect lines: %s" % probe_file, ""]
    L += table(["#", "result", "line", "detail"],
               [[r["line_no"], "PASS" if r["ok"] else ("FAIL (not in snapshot)" if r["missing"] else "FAIL"),
                 "`%s`" % r["line"].replace("|", "\\|"), cell(r["reason"], 200)] for r in results])
    if miss:
        L += ["", "## Not in the snapshot", "",
              "The crawl follows links and the sitemap only, so these URLs were never requested. Fetch them once "
              "with fetch.py and give the result to diff.py with --probe (see the README)."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="Compare two crawl snapshots page by page.")
    ap.add_argument("--old", required=True, help="old snapshot: folder name under crawl/ or a path")
    ap.add_argument("--new", required=True, help="new snapshot: folder name under crawl/ or a path")
    ap.add_argument("--out", help="output folder (default crawl/<new>/diff-<old>/)")
    ap.add_argument("--expected", help="expectations file; writes expected.md")
    ap.add_argument("--probe", help="fetch.py output (JSON objects) for URLs the crawl never requested; "
                                    "used by status and redirect lines only")
    ap.add_argument("--strict", action="store_true", help="exit 1 when an expectation fails")
    args = ap.parse_args(argv)
    old, new = Snap(resolve_snapshot(args.old)), Snap(resolve_snapshot(args.new))
    out = args.out or os.path.join(new.dir, "diff-" + old.name)
    os.makedirs(out, exist_ok=True)
    probe = read_probe(args.probe) if args.probe else {}

    R = compare(old, new)
    expected = None
    if args.expected:
        if not os.path.exists(args.expected):
            sys.exit("expectations file not found: " + args.expected)
        expected = run_expected(args.expected, new, probe)
        R["expected"] = {"file": os.path.basename(args.expected), "probe": os.path.basename(args.probe) if args.probe else None,
                         "pass": sum(1 for r in expected if r["ok"]), "fail": sum(1 for r in expected if not r["ok"]),
                         "results": expected}
        common.write_atomic(os.path.join(out, "expected.md"), render_expected(expected, new, args.probe))
    common.write_atomic(os.path.join(out, "diff.md"), render(R, old, new, expected))
    common.write_atomic(os.path.join(out, "diff.json"),
                        json.dumps(R, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    print("diff %s -> %s: %d status change(s), %d redirect change(s), %d page(s) with field changes, "
          "%d with text changes, %d possible regression(s) -> %s"
          % (old.name, new.name, R["status_changes"]["total"], len(R["redirects"]), R["pages"]["changed"],
             len(R["text"]["pages"]) + len(R["text"]["list_pages"]), R["regressions"]["total"], out))
    if expected is not None:
        failed = [r for r in expected if not r["ok"]]
        print("expected: %d pass, %d fail" % (len(expected) - len(failed), len(failed)))
        if args.strict and failed:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
