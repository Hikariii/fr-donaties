"""Shared helpers for extract.py, links.py, census.py, detect.py (standard library only).

Reads a snapshot (crawl/NAME/fetched.jsonl, raw/, skipped.csv, done.txt) and the
files that the other scripts write (pages.jsonl). Never writes into raw/ or
fetched.jsonl.
"""
import csv
import html
import json
import os
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

TOOLS = os.path.dirname(os.path.abspath(__file__))


def find_repo_root(start=None):
    """Walk up from this script to the folder that contains `forerunner-website`."""
    here = os.path.abspath(start or TOOLS)
    while True:
        if os.path.isdir(os.path.join(here, "forerunner-website")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def data_root():
    """Base folder for all scan output: env FR_SEO_DATA, else <repo root>/.plan/seo-data."""
    env = os.environ.get("FR_SEO_DATA")
    if env:
        return os.path.abspath(os.path.expanduser(env))
    root = find_repo_root()
    if root is None:
        sys.exit("cannot find the repo root (no folder 'forerunner-website' above this script); "
                 "set FR_SEO_DATA")
    return os.path.join(root, ".plan", "seo-data")


SCAN = data_root()                       # output root (was scan-3/)
CRAWL_ROOT = os.path.join(SCAN, "crawl")

HOST = "www.forerunner.nl"
BASE = "https://" + HOST
INTERNAL_HOSTS = ("www.forerunner.nl", "forerunner.nl")
INFO_HOSTS = ("forerunner.info", "www.forerunner.info")
DONATE_HOSTS = ("go.forerunner.nl", "forerunner-info.appspot.com", "hikariii.github.io")
FILE_EXTS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".zip", ".csv",
             ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".mp3", ".mp4",
             ".mov", ".m4a", ".wav", ".epub"}
STATIC_HOSTS = ("static1.squarespace.com", "images.squarespace-cdn.com",
                "assets.squarespace.com", "static.squarespace.com", "sqspcdn.com")


def snapshot_dir(name):
    if not name or "/" in name or name in (".", ".."):
        sys.exit("--snapshot must be a plain folder name")
    path = os.path.join(CRAWL_ROOT, name)
    if not os.path.exists(os.path.join(path, "fetched.jsonl")):
        sys.exit("no fetched.jsonl in " + path)
    return path


def rel_evidence(snap, relpath):
    """Evidence paths are relative to the data root (for example crawl/NAME/raw/x.html)."""
    return os.path.join("crawl", os.path.basename(snap), relpath)


def write_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    os.replace(tmp, path)


def read_jsonl(path):
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass  # a half-written last line of a running crawl
    return out


def read_fetched(snap):
    """fetched.jsonl as a list of records; each gets "line" (1-based). A running crawl may
    leave a half-written last line: it is skipped."""
    out = []
    with open(os.path.join(snap, "fetched.jsonl"), encoding="utf-8") as fh:
        for n, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            rec["line"] = n
            out.append(rec)
    return out


def read_text(path):
    with open(path, "rb") as fh:
        return fh.read().decode("utf-8", errors="replace")


def own_status(rec):
    """Status that the requested URL itself answered (first hop), or the record status."""
    hops = rec.get("hops") or []
    if hops and isinstance(hops[0].get("status"), int):
        return hops[0]["status"]
    return rec.get("status")


def is_html_record(rec):
    ctype = str(rec.get("content_type") or "").lower()
    f = rec.get("file") or ""
    return rec.get("method") == "GET" and f.endswith(".html") and "html" in ctype


# ---------------------------------------------------------------- URL helpers

def norm_url(url):
    """Absolute URL -> https://www.forerunner.nl/path for the own family of hosts; other hosts
    keep their host. No fragment, no query, no trailing slash except "/"."""
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").lower()
    if host in INTERNAL_HOSTS or host in INFO_HOSTS:
        host, scheme = HOST, "https"
    else:
        scheme = parts.scheme.lower()
    path = parts.path or "/"
    if path != "/":
        path = path.rstrip("/") or "/"
    return "%s://%s%s" % (scheme, host, path)


def path_key(url):
    """Percent-decoded path without trailing slash: the key to compare with the sitemap."""
    path = unquote(urlsplit(url).path or "/")
    if path != "/":
        path = path.rstrip("/") or "/"
    return path


def host_kind(host):
    host = (host or "").lower()
    if host in INTERNAL_HOSTS:
        return "internal"
    if host in INFO_HOSTS:
        return "info"
    return "external"


def is_file_url(url):
    parts = urlsplit(url)
    host, path = (parts.hostname or "").lower(), parts.path
    if any(host == h or host.endswith("." + h) for h in STATIC_HOSTS):
        return True
    return path.startswith("/s/") or os.path.splitext(path)[1].lower() in FILE_EXTS


# ---------------------------------------------------------------- sitemap

LOC_RE = re.compile(r"<loc>\s*([^<]*?)\s*</loc>")


def load_sitemap(snap, records=None):
    """Find the sitemap file(s) in the snapshot.

    Returns dict: paths {path_key: {"loc": loc as written, "quote": exact "<loc>..</loc>",
    "file": relative raw path, "host": host of the loc}}, files [relative paths].
    Sitemap records are XML bodies from fetched.jsonl whose body has <urlset> or <sitemapindex>.
    """
    records = records if records is not None else read_fetched(snap)
    paths, files = {}, []
    for rec in records:
        f = rec.get("file") or ""
        if rec.get("status") != 200 or not f or rec.get("via"):
            continue
        ctype = str(rec.get("content_type") or "").lower()
        if "xml" not in ctype:
            continue
        full = os.path.join(snap, f)
        if not os.path.exists(full):
            continue
        text = read_text(full)
        head = text.lstrip()[:2000]
        if "<urlset" not in head and "<sitemapindex" not in head:
            continue
        files.append(f)
        if "<urlset" not in head:
            continue
        for m in LOC_RE.finditer(text):
            loc = html.unescape(m.group(1))
            key = path_key(loc)
            if key not in paths:
                paths[key] = {"loc": loc, "quote": m.group(0), "file": f,
                              "host": (urlsplit(loc).hostname or "").lower()}
    return {"paths": paths, "files": files}


# ---------------------------------------------------------------- crawl state

def crawl_state(snap):
    """One line about whether the crawl is finished (done.txt) or not."""
    done = os.path.join(snap, "done.txt")
    if os.path.exists(done):
        first = [l for l in read_text(done).splitlines() if l.startswith("stop reason")]
        return "finished (" + (first[0] if first else "done.txt present") + ")"
    return "NOT finished: no done.txt, the crawl is running or was stopped. Counts are partial."


def read_skipped(snap):
    path = os.path.join(snap, "skipped.csv")
    out = []
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))[1:]
        out = [r for r in rows if len(r) >= 3]
    return out


def read_pages(snap):
    path = os.path.join(snap, "pages.jsonl")
    if not os.path.exists(path):
        sys.exit("no pages.jsonl in %s: run extract.py first" % snap)
    return read_jsonl(path)


# ---------------------------------------------------------------- donate / newsletter

DONATE_PATH_RE = re.compile(r"/donate/([^/?#]+)", re.I)
CODE_RE = re.compile(r"(?<![A-Za-z0-9])([A-Z]{2,3}\d{2,4})(?![A-Za-z0-9])")


def project_code(url):
    """Project code in a donate URL (FR230) or None."""
    parts = urlsplit(url)
    m = DONATE_PATH_RE.search(parts.path)
    if m:
        return m.group(1)
    for pair in parts.query.split("&"):
        key, _, value = pair.partition("=")
        if key.lower() in ("project", "projectcode", "project_code", "code", "p") and value:
            return unquote(value)
    m = CODE_RE.search(parts.path + "?" + parts.query)
    return m.group(1) if m else None


def is_donate_host(host):
    return (host or "").lower() in DONATE_HOSTS


def is_newsletter_url(url):
    parts = urlsplit(url)
    host, path = (parts.hostname or "").lower(), parts.path.lower()
    if "list-manage.com" in host or "mailchimp" in host:
        return True
    return host in INTERNAL_HOSTS + INFO_HOSTS and (path == "/nieuwsbrief" or path.startswith("/nieuwsbrief/"))


def csv_text(rows, header):
    import io
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def canonical_issue(canonical, final_url):
    """None when the canonical is the page itself; else a short label:
    missing, other-host, other-scheme, other-path."""
    if not canonical or not canonical.strip():
        return "missing"
    c, f = urlsplit(canonical.strip()), urlsplit(final_url)
    if (c.hostname or "").lower() != HOST:
        return "other-host"
    if c.scheme.lower() != "https":
        return "other-scheme"
    cpath = unquote(c.path or "/").rstrip("/") or "/"
    fpath = unquote(f.path or "/").rstrip("/") or "/"
    if cpath != fpath or c.query:
        return "other-path"
    return None
