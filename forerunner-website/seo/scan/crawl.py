#!/usr/bin/env python3
"""Polite, bounded, resumable crawler for https://www.forerunner.nl.

Writes $FR_SEO_DATA/crawl/NAME/:
  raw/<sha1 of url>.html|.bin   the raw bodies
  fetched.jsonl                 one line per URL (see README.md)
  skipped.csv                   url, reason, found_on
  pdfs.csv                      HEAD results for files (/s/, PDFs, static hosts)
  crawl.log                     "n/queued status url", flushed line by line
  robots.txt                    the live robots.txt used
  state.json                    written when the crawl stops early (exit 3)
  done.txt                      written last, with the totals

Standard library only. GET and HEAD only. No cookie. One request at a time.
Exit codes: 0 done, 2 usage or setup error, 3 stopped on 429 or three 5xx in a row.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import re
import sys
import time
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin, urlsplit
import xml.etree.ElementTree as ET

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common
import fetch

HOST = "www.forerunner.nl"
BASE = "https://" + HOST
HOME = BASE + "/"
SITEMAP = BASE + "/sitemap.xml"
ROBOTS = BASE + "/robots.txt"
OWN_FAMILY = ("forerunner.nl", "forerunner.info", "www.forerunner.info")
STATIC_HOSTS = ("static1.squarespace.com", "images.squarespace-cdn.com",
                "assets.squarespace.com", "static.squarespace.com", "sqspcdn.com")
FILE_EXTS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".zip", ".csv",
             ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".mp3", ".mp4",
             ".mov", ".m4a", ".wav", ".epub"}
DEPTH_CAP = 6
DEFAULT_ROOT = common.CRAWL_ROOT  # $FR_SEO_DATA/crawl


class Stop(Exception):
    """Abort the crawl: write the state and exit with the code."""

    def __init__(self, code, reason):
        super().__init__(reason)
        self.code, self.reason = code, reason


# ---------------------------------------------------------------- URL rules

def normalise(url):
    """Normalise an absolute URL: no fragment, no query, no trailing slash except "/".

    Returns (normalised url, the url with its query or None).
    """
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").lower()
    path = parts.path or "/"
    if path != "/":
        path = path.rstrip("/") or "/"
    query_form = None
    if parts.query:
        query_form = parts._replace(fragment="").geturl()
    return "%s://%s%s" % (parts.scheme.lower(), host, path), query_form


def host_class(host):
    """own | family (forerunner.nl or .info) | static | other."""
    if host == HOST:
        return "own"
    if host in OWN_FAMILY:
        return "family"
    if any(host == h or host.endswith("." + h) for h in STATIC_HOSTS):
        return "static"
    return "other"


def is_file_url(url):
    """A file or a static-host URL: HEAD only, listed in pdfs.csv."""
    parts = urlsplit(url)
    host, path = (parts.hostname or "").lower(), parts.path
    if host_class(host) == "static":
        return True
    ext = os.path.splitext(path)[1].lower()
    return path.startswith("/s/") or ext in FILE_EXTS


# ---------------------------------------------------------------- robots.txt

class Robots:
    """robots.txt for User-agent: * (wildcard * and $ supported, longest match wins)."""

    def __init__(self, text):
        self.rules = []  # (is_allow, pattern, regex)
        group_agents, in_rules = [], False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, value = [s.strip() for s in line.split(":", 1)]
            key = key.lower()
            if key == "user-agent":
                if in_rules:
                    group_agents, in_rules = [], False
                group_agents.append(value.lower())
            elif key in ("allow", "disallow"):
                in_rules = True
                if "*" in group_agents and value:
                    self.rules.append((key == "allow", value, self._regex(value)))

    @staticmethod
    def _regex(pattern):
        anchored = pattern.endswith("$")
        body = re.escape(pattern.rstrip("$")).replace(r"\*", ".*")
        return re.compile("^" + body + ("$" if anchored else ""))

    def disallowed_by(self, path):
        """Return the matching Disallow pattern, or None when the path is allowed."""
        best = None  # (length, is_allow, pattern)
        for is_allow, pattern, regex in self.rules:
            if regex.match(path):
                cand = (len(pattern), is_allow, pattern)
                if best is None or cand[0] > best[0] or (cand[0] == best[0] and is_allow):
                    best = cand
        return None if best is None or best[1] else best[2]


# ---------------------------------------------------------------- parsing

class LinkParser(HTMLParser):
    """Collect href values of <a> and <area>, and <base href>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs, self.base = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("a", "area") and a.get("href"):
            self.hrefs.append(a["href"])
        elif tag == "base" and a.get("href") and self.base is None:
            self.base = a["href"]


def extract_links(html_bytes, page_url):
    """Absolute link targets of a page (strings, not yet normalised)."""
    parser = LinkParser()
    try:
        parser.feed(html_bytes.decode("utf-8", errors="replace"))
    except Exception:
        pass
    base = urljoin(page_url, parser.base) if parser.base else page_url
    return [urljoin(base, h.strip()) for h in parser.hrefs]


def parse_sitemap(xml_bytes):
    """Return (kind, [loc, ...]) with kind urlset | sitemapindex | None."""
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return None, []
    kind = root.tag.rsplit("}", 1)[-1]
    if kind not in ("urlset", "sitemapindex"):
        return None, []
    locs = [el.text.strip() for el in root.iter() if el.tag.rsplit("}", 1)[-1] == "loc" and el.text]
    return kind, locs


# ---------------------------------------------------------------- the crawler

class Crawler:
    def __init__(self, args, out_dir):
        self.args, self.dir = args, out_dir
        self.raw_dir = os.path.join(out_dir, "raw")
        self.queue = collections.deque()  # (url, depth, found_on)
        self.seen = set()                 # normalised urls ever queued, fetched or skipped
        self.index = {}                   # normalised url -> record (fetched)
        self.skipped_keys = set()
        self.robots = Robots("")
        self.n = 0                        # records written (primary lines)
        self.requests = 0                 # every HTTP request, including hops and robots
        self.last_request = 0.0
        self.consecutive_bad = 0
        self.started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        self.sitemap_urls = set()

    # -- files
    def open_files(self, resume):
        os.makedirs(self.raw_dir, exist_ok=True)
        mode = "a" if resume else "w"
        self.f_fetched = open(os.path.join(self.dir, "fetched.jsonl"), mode, encoding="utf-8")
        self.f_log = open(os.path.join(self.dir, "crawl.log"), mode, encoding="utf-8")
        for name in ("done.txt", "state.json"):
            if resume and os.path.exists(os.path.join(self.dir, name)):
                os.remove(os.path.join(self.dir, name))
        old_skipped = self.read_skipped() if resume else []
        specs = (("skipped", "skipped.csv", ["url", "reason", "found_on"]),
                 ("pdfs", "pdfs.csv", ["url", "final_url", "status", "content_type",
                                       "bytes", "found_on", "kind"]))
        for attr, name, header in specs:
            path = os.path.join(self.dir, name)
            keep_pdfs = attr == "pdfs" and resume and os.path.exists(path)
            fh = open(path, "a" if keep_pdfs else "w", encoding="utf-8", newline="")
            writer = csv.writer(fh)
            setattr(self, "f_" + attr, fh)
            setattr(self, "w_" + attr, writer)
            if not keep_pdfs:
                writer.writerow(header)
        # a resume drops the old url-cap rows: those URLs are queued again
        for row in old_skipped:
            if row[1] != "url-cap":
                self.skip(*row)
        self.f_skipped.flush()
        self.f_pdfs.flush()

    def read_skipped(self):
        path = os.path.join(self.dir, "skipped.csv")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8", newline="") as fh:
            return [tuple(r) for r in list(csv.reader(fh))[1:] if len(r) == 3]

    def log(self, text):
        line = text.rstrip("\n")
        self.f_log.write(line + "\n")
        self.f_log.flush()
        print(line, flush=True)

    # -- rate limit and stop rules
    def throttle(self):
        wait = self.last_request + self.args.delay - time.time()
        if wait > 0:
            time.sleep(wait)

    def before_request(self):
        self.throttle()
        self.requests += 1

    def on_response(self, url, status):
        self.last_request = time.time()
        if status == 429:
            raise Stop(3, "HTTP 429 on " + url)
        if status >= 500 or status == -1:
            self.consecutive_bad += 1
            if self.consecutive_bad >= 3:
                raise Stop(3, "three 5xx or network errors in a row, last on " + url)
        else:
            self.consecutive_bad = 0

    # -- skipped.csv
    def skip(self, url, reason, found_on):
        key = (url, reason)
        if key in self.skipped_keys:
            return
        self.skipped_keys.add(key)
        self.w_skipped.writerow([url, reason, found_on])
        self.f_skipped.flush()

    # -- the queue
    def consider(self, link, depth, found_on, source=None):
        """Judge one absolute link. Queue it, or record why not. depth is the new URL's depth."""
        link = urldefrag(link.strip())[0]
        parts = urlsplit(link)
        if parts.scheme not in ("http", "https"):
            if parts.scheme:
                self.skip(link, "scheme:" + parts.scheme, found_on)
            return
        host = (parts.hostname or "").lower()
        kind = host_class(host)
        norm, query_form = normalise(link)
        if query_form and kind != "other":
            self.skip(query_form, "query", found_on)
        if kind == "family":
            norm = BASE + urlsplit(norm).path
            suffix = " (sitemap, mapped to %s)" % HOST if source == "sitemap" else ""
            self.skip(link, "other-host:" + host + suffix, found_on)
        elif kind == "other":
            self.skip(link, "other-host:" + host, found_on)
            return
        elif kind == "own":
            norm = BASE + urlsplit(norm).path
        if norm in self.seen:
            return
        self.seen.add(norm)
        if kind != "static":
            rule = self.robots.disallowed_by(urlsplit(norm).path)
            if rule:
                self.skip(norm, "robots-disallow:" + rule, found_on)
                return
        if depth > DEPTH_CAP:
            self.skip(norm, "depth-cap", found_on)
            return
        self.queue.append((norm, depth, found_on))

    # -- fetching
    def allow_hop(self, url, depth, found_on):
        """Hook for redirect targets: a reason string stops the chain."""
        kind = host_class((urlsplit(url).hostname or "").lower())
        if kind in ("family", "other") or (kind == "static" and not is_file_url(url)):
            self.consider(url, depth, found_on)
            return "other-host"
        if kind == "own":
            rule = self.robots.disallowed_by(urlsplit(url).path)
            if rule:
                self.skip(url, "robots-disallow:" + rule, found_on)
                return "robots-disallow:" + rule
        return None

    def drop_query(self, url, found_on):
        norm, query_form = normalise(url)
        if query_form:
            self.skip(query_form, "query", found_on)
            return url.split("#")[0].split("?")[0]
        return url

    def lookup(self, url):
        return self.index.get(normalise(url)[0])

    def hop_allowed(self, target, method, depth, requested):
        """Redirect target check. A HEAD chain may also go to a static host."""
        kind = host_class((urlsplit(target).hostname or "").lower())
        if method == "HEAD" and kind in ("own", "static"):
            return None
        return self.allow_hop(target, depth, requested)

    def fetch_url(self, url, depth, found_on):
        method = "HEAD" if is_file_url(url) else "GET"
        return fetch.follow(
            url, method, before_request=self.before_request, on_response=self.on_response,
            next_url=lambda u: self.drop_query(u, url),
            allow=lambda u: self.hop_allowed(u, method, depth, url), lookup=self.lookup)

    def make_record(self, url, hops, res, depth, found_on, method, file_path, via=None):
        headers = res["headers"] if res["headers"] else {}
        ctype = headers.get("content-type", "")
        rec = {"url": url, "hops": hops, "final_url": res["final_url"], "status": res["status"],
               "content_type": ctype if isinstance(ctype, str) else ctype[0],
               "bytes": res["bytes"], "sha256": res["sha256"], "file": file_path,
               "depth": depth, "found_on": found_on,
               "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "method": method}
        for key in ("stopped", "error"):
            if res.get(key):
                rec[key] = res[key]
        if res.get("truncated"):
            rec["truncated"] = True
        if via:
            rec["via"] = via
        return rec

    def write_record(self, rec):
        self.f_fetched.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self.f_fetched.flush()
        self.index.setdefault(normalise(rec["url"])[0], rec)

    def handle(self, url, depth, found_on):
        """Fetch one queued URL, write its records, queue what it links to."""
        method = "HEAD" if is_file_url(url) else "GET"
        res = self.fetch_url(url, depth, found_on)
        cached = res["cached"]
        body = res["body"]
        res["bytes"] = len(body) if not cached else cached["bytes"]
        res["sha256"] = hashlib.sha256(body).hexdigest() if not cached else cached["sha256"]
        file_path = ""
        if cached:
            file_path = cached["file"]
            res["headers"] = {"content-type": cached["content_type"]}
        elif method == "GET" and res["status"] not in fetch.REDIRECT_CODES and not res["error"]:
            file_path = os.path.relpath(
                fetch.save_body(self.raw_dir, res["final_url"], body, res["headers"]), self.dir)
        elif method == "HEAD":
            length = res["headers"].get("content-length")
            res["bytes"] = int(length) if isinstance(length, str) and length.isdigit() else ""
            res["sha256"] = ""
        hops = res["hops"]
        rec = self.make_record(url, hops, res, depth, found_on, method, file_path)
        self.write_record(rec)
        self.n += 1
        # a line for every other URL in the chain, so each URL has its own line
        for i, hop in enumerate(hops[1:], start=1):
            if normalise(hop["url"])[0] not in self.index and not cached:
                self.index_derived(hop, hops[i:], res, depth, found_on, method, file_path, url)
        self.log("%d/%d %s %s" % (self.n, len(self.queue), res["status"] or res["error"], url))
        if method == "HEAD":
            self.write_pdf_row(rec, found_on)
        else:
            self.process_body(rec, body, depth, found_on)
        if res["stopped"] and res["stopped"] != "other-host" and res["status"] in fetch.REDIRECT_CODES:
            self.log("# chain stopped (%s) at %s" % (res["stopped"], res["final_url"]))
        return rec

    def index_derived(self, hop, hops, res, depth, found_on, method, file_path, via):
        sub = dict(res)
        sub["final_url"] = res["final_url"]
        rec = self.make_record(hop["url"], hops, sub, depth, found_on, method, file_path, via=via)
        self.write_record(rec)

    def write_pdf_row(self, rec, found_on):
        kind = "pdf" if ".pdf" in rec["url"].lower() or "pdf" in str(rec["content_type"]).lower() else "file"
        self.w_pdfs.writerow([rec["url"], rec["final_url"], rec["status"], rec["content_type"],
                              rec["bytes"], found_on, kind])
        self.f_pdfs.flush()

    def process_body(self, rec, body, depth, found_on):
        """Queue the links of an HTML page, or the URLs of a sitemap."""
        if rec["status"] != 200 or not body:
            return
        ctype = str(rec["content_type"]).lower()
        page_url = rec["final_url"]
        if "xml" in ctype or body.lstrip()[:5] == b"<?xml":
            kind, locs = parse_sitemap(body)
            if kind:
                self.sitemap_urls.add(page_url)
                for loc in locs:
                    self.consider(loc, depth + 1, page_url, source="sitemap")
            return
        if "html" in ctype:
            for link in extract_links(body, page_url):
                self.consider(link, depth + 1, page_url)

    # -- start, resume
    def load_robots(self):
        path = os.path.join(self.dir, "robots.txt")
        res = fetch.follow(ROBOTS, before_request=self.before_request, on_response=self.on_response,
                           allow=lambda u: None if urlsplit(u).hostname == HOST else "other-host")
        self.log("# robots.txt status %s" % (res["status"] or res["error"]))
        if res["status"] == 200:
            with open(path, "wb") as fh:
                fh.write(res["body"])
            self.robots = Robots(res["body"].decode("utf-8", errors="replace"))
        elif res["status"] != 404:
            raise Stop(2, "robots.txt could not be read: %s" % (res["status"] or res["error"]))

    def replay(self):
        """Rebuild the state from fetched.jsonl and the saved bodies. No request."""
        path = os.path.join(self.dir, "fetched.jsonl")
        if not os.path.exists(path):
            return
        with open(path, encoding="utf-8") as fh:
            records = [json.loads(line) for line in fh if line.strip()]
        for rec in records:
            self.index.setdefault(normalise(rec["url"])[0], rec)
            self.seen.add(normalise(rec["url"])[0])
        for rec in records:
            if rec.get("via"):
                continue
            self.n += 1
            if rec.get("stopped") == "other-host":
                self.consider(rec["final_url"], rec["depth"], rec["url"])
            if rec["method"] == "GET" and rec["file"] and rec["status"] == 200:
                with open(os.path.join(self.dir, rec["file"]), "rb") as body_fh:
                    self.process_body(rec, body_fh.read(), rec["depth"], rec["found_on"])
        self.queue = collections.deque(q for q in self.queue if normalise(q[0])[0] not in self.index)

    def run(self, resume):
        self.open_files(resume)
        self.log("# start %s resume=%s max=%d delay=%.1f" % (
            self.started, resume, self.args.max, self.args.delay))
        try:
            self.load_robots()
            self.consider(HOME, 0, "seed")
            self.consider(SITEMAP, 0, "seed")
            if resume:
                self.replay()
                self.log("# resumed: %d records, queue %d" % (self.n, len(self.queue)))
            while self.queue:
                if self.n >= self.args.max:
                    break
                url, depth, found_on = self.queue.popleft()
                if normalise(url)[0] in self.index:
                    continue
                self.handle(url, depth, found_on)
        except Stop as stop:
            return self.finish_early(stop)
        return self.finish()

    def totals(self):
        statuses = collections.Counter(str(r["status"]) for r in self.index.values() if not r.get("via"))
        reasons = collections.Counter(k[1].split(":")[0].split(" ")[0] for k in self.skipped_keys)
        return statuses, reasons

    def finish(self):
        reason = "queue-empty"
        if self.queue:
            reason = "url-cap"
            for url, depth, found_on in self.queue:
                self.skip(url, "url-cap", found_on)
        self.write_done(reason)
        return 0

    def write_done(self, reason):
        statuses, reasons = self.totals()
        lines = ["finished: " + time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                 "started: " + self.started,
                 "stop reason: " + reason,
                 "records in fetched.jsonl (primary): %d" % self.n,
                 "http requests (incl. hops, robots, HEAD): %d" % self.requests,
                 "queue left: %d" % len(self.queue),
                 "status counts: " + json.dumps(dict(sorted(statuses.items()))),
                 "skipped by reason: " + json.dumps(dict(sorted(reasons.items())))]
        with open(os.path.join(self.dir, "done.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        self.log("# done: " + reason)

    def finish_early(self, stop):
        state = {"reason": stop.reason, "exit_code": stop.code, "records": self.n,
                 "queue_left": len(self.queue), "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                 "next_in_queue": [q[0] for q in list(self.queue)[:5]],
                 "how_to_continue": "run again with --resume, after the cause is gone"}
        with open(os.path.join(self.dir, "state.json"), "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2)
        self.log("# STOP: " + stop.reason)
        return stop.code


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Crawl https://www.forerunner.nl politely. Seeds: the home page, the live "
                    "sitemap (forerunner.info URLs are mapped to the same path on "
                    "www.forerunner.nl) and every internal link found. Fetches without the query "
                    "string, obeys robots.txt (User-agent: *), one request at a time. Files "
                    "under /s/, PDFs and static hosts get a HEAD only. Exit 3 on HTTP 429 or "
                    "three 5xx in a row (state written; use --resume).")
    ap.add_argument("--snapshot", required=True, help="snapshot name, a folder under crawl/")
    ap.add_argument("--max", type=int, default=1500, help="URL cap (default 1500)")
    ap.add_argument("--delay", type=float, default=2.0,
                    help="seconds between requests (default 2.0)")
    ap.add_argument("--resume", action="store_true",
                    help="continue from fetched.jsonl of an existing snapshot")
    ap.add_argument("--crawl-root", default=DEFAULT_ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if "/" in args.snapshot or args.snapshot in ("", ".", ".."):
        ap.error("--snapshot must be a plain folder name")
    out_dir = os.path.join(args.crawl_root, args.snapshot)
    exists = os.path.exists(os.path.join(out_dir, "fetched.jsonl"))
    if args.resume and not exists:
        ap.error("--resume: no fetched.jsonl in " + out_dir)
    if exists and not args.resume:
        ap.error("snapshot exists: use --resume, or another --snapshot name")
    os.makedirs(out_dir, exist_ok=True)
    return Crawler(args, out_dir).run(args.resume)


if __name__ == "__main__":
    sys.exit(main())
