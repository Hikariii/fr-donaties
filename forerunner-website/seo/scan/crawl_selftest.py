#!/usr/bin/env python3
"""Offline self-test of crawl.py and fetch.py: a fake site, no network.

Run: python3 crawl_selftest.py     (exit 0 and "ALL OK" when everything passes)
"""
import collections
import csv
import json
import os
import shutil
import sys
import tempfile

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import crawl
import fetch

HERE = os.path.dirname(os.path.abspath(__file__))
# Fixture: the relevant part of the Squarespace default robots.txt (group "User-agent: *").
ROBOTS = """User-agent: *
Disallow: /config
Disallow: /search
Disallow: /account$
Disallow: /account/
Disallow: /commerce/digital-download/
Disallow: /api/
Allow: /api/ui-extensions/
Disallow: /static/
Disallow:/*?author=*
Disallow:/*?tag=*
Disallow:/*?format=json

Sitemap: https://www.forerunner.nl/sitemap.xml
"""
B = "https://www.forerunner.nl"


def page(*links):
    return ("<html><body>" + "".join('<a href="%s">x</a>' % l for l in links) + "</body></html>").encode()


SITE = {
    B + "/robots.txt": (200, "text/plain", ROBOTS.encode()),
    B + "/": (200, "text/html", page(
        "/a", "/b/", "/a?offset=1", "https://forerunner.info/c", "https://forerunner.nl/d", "https://go.forerunner.nl/z?a=1", "https://docs.google.com/f?x=1",
        "https://facebook.com/x", "mailto:a@b.nl", "/s/doc.pdf", "/search", "/static/x",
        "/over-ons", "/old", "#frag", "/a#top", "http://www.forerunner.nl/b",
        "https://static1.squarespace.com/static/f.pdf")),
    B + "/sitemap.xml": (200, "application/xml", (
        '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        '<url><loc>https://forerunner.info/a</loc></url><url><loc>https://forerunner.info/e</loc></url>'
        '</urlset>').encode()),
    B + "/a": (200, "text/html", page("/deep1")),
    B + "/b": (200, "text/html", page("/")),
    B + "/c": (200, "text/html", page()),
    B + "/d": (200, "text/html", page()),
    B + "/e": (200, "text/html", page()),
    B + "/visie": (200, "text/html", page()),
    B + "/new": (200, "text/html", page()),
    B + "/deep1": (200, "text/html", page("/deep2")),
    B + "/deep2": (200, "text/html", page("/deep3")),
    B + "/deep3": (200, "text/html", page("/deep4")),
    B + "/deep4": (200, "text/html", page("/deep5")),
    B + "/deep5": (200, "text/html", page("/deep6")),
    B + "/deep6": (200, "text/html", page("/deep7")),
    B + "/deep7": (200, "text/html", page()),
    B + "/s/doc.pdf": (200, "application/pdf", b""),
    "https://static1.squarespace.com/static/f.pdf": (200, "application/pdf", b""),
}
REDIRECTS = {B + "/over-ons": B + "/visie", B + "/old": "https://forerunner.info/new"}
CALLS = []
MODE = {"fail": None, "count": 0}


def fake_request_once(url, method="GET", timeout=0, max_bytes=0):
    CALLS.append((method, url))
    if MODE["fail"] and url == B + MODE["fail"][0]:
        MODE["count"] += 1
        return {"status": MODE["fail"][1], "headers": {}, "body": b"", "truncated": False, "error": None}
    if url in REDIRECTS:
        return {"status": 302, "headers": {"location": REDIRECTS[url]}, "body": b"", "truncated": False, "error": None}
    if url in SITE:
        st, ct, body = SITE[url]
        return {"status": st, "headers": {"content-type": ct, "content-length": str(len(body))},
                "body": b"" if method == "HEAD" else body, "truncated": False, "error": None}
    return {"status": 404, "headers": {"content-type": "text/html"}, "body": page(), "truncated": False, "error": None}


fetch.request_once = fake_request_once
failures = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (" " + detail if detail and not cond else ""))
    if not cond:
        failures.append(name)


def run(root, *extra):
    return crawl.main(["--snapshot", "t", "--delay", "0", "--crawl-root", root] + list(extra))


def rows(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    # pure functions
    check("normalise slash", crawl.normalise("https://www.forerunner.nl/b/#x")[0] == B + "/b")
    check("normalise root", crawl.normalise("https://www.forerunner.nl/")[0] == B + "/")
    check("normalise query", crawl.normalise("https://www.forerunner.nl/a?offset=1")[1] == B + "/a?offset=1")
    rb = crawl.Robots(ROBOTS)
    check("robots /search", rb.disallowed_by("/search") == "/search")
    check("robots /account$ exact", rb.disallowed_by("/account") == "/account$" and rb.disallowed_by("/accounts") is None)
    check("robots /static/ and allow", rb.disallowed_by("/static/x") == "/static/" and rb.disallowed_by("/api/ui-extensions/x") is None)
    check("robots open path", rb.disallowed_by("/projecten") is None)
    check("is_file /s/", crawl.is_file_url(B + "/s/x") and crawl.is_file_url("https://static1.squarespace.com/a"))
    check("is_file page", not crawl.is_file_url(B + "/projecten/x"))

    root = tempfile.mkdtemp()
    try:
        rc = run(root, "--max", "6")
        d = os.path.join(root, "t")
        fetched = [json.loads(l) for l in open(os.path.join(d, "fetched.jsonl"))]
        primary = [r for r in fetched if not r.get("via")]
        check("max 6 respected", len(primary) == 6 and rc == 0, str(len(primary)))
        check("url-cap rows", any(r["reason"] == "url-cap" for r in rows(os.path.join(d, "skipped.csv"))))
        check("done.txt", os.path.exists(os.path.join(d, "done.txt")))
        # resume with a larger cap
        rc = run(root, "--max", "60", "--resume")
        check("resume rc 0", rc == 0)
        counts = collections.Counter(c for c in CALLS if not c[1].endswith("robots.txt"))
        dup = [c for c, n in counts.items() if n > 1]
        check("no URL fetched twice", not dup, str(dup))
        fetched = [json.loads(l) for l in open(os.path.join(d, "fetched.jsonl"))]
        urls = {r["url"] for r in fetched}
        check("resume added pages", len(fetched) > 8)
        sk = rows(os.path.join(d, "skipped.csv"))
        reasons = collections.Counter(r["reason"].split(" ")[0] for r in sk)
        check("no url-cap row left after resume", reasons.get("url-cap", 0) == 0, str(reasons))
        check("query recorded", any(r["reason"] == "query" and r["url"] == B + "/a?offset=1" for r in sk))
        check("a?offset not fetched", B + "/a?offset=1" not in urls)
        check("other-host info queued and fetched", B + "/c" in urls and any(r["reason"].startswith("other-host:forerunner.info") and r["url"] == "https://forerunner.info/c" for r in sk))
        check("forerunner.nl d queued", B + "/d" in urls)
        check("subdomain go. is other-host, not queued", any(r["reason"] == "other-host:go.forerunner.nl" for r in sk) and B + "/z" not in urls)
        check("query of other host not recorded", not any("docs.google.com" in r["url"] and r["reason"] == "query" for r in sk))
        check("facebook skipped not queued", any(r["reason"] == "other-host:facebook.com" for r in sk))
        check("sitemap mapping recorded", any("sitemap, mapped" in r["reason"] for r in sk))
        check("robots-disallow /search,/static", {r["url"] for r in sk if r["reason"].startswith("robots")} == {B + "/search", B + "/static/x"})
        check("mailto recorded", any(r["reason"] == "scheme:mailto" for r in sk))
        check("trailing slash/http dedupe", sum(1 for r in fetched if r["url"] == B + "/b") == 1)
        over = [r for r in fetched if r["url"] == B + "/over-ons"][0]
        check("302 chain", over["status"] == 200 and over["final_url"] == B + "/visie" and [h["status"] for h in over["hops"]] == [302, 200])
        check("derived line for /visie", any(r["url"] == B + "/visie" and r.get("via") for r in fetched) or any(r["url"] == B + "/visie" for r in fetched))
        old = [r for r in fetched if r["url"] == B + "/old"][0]
        check("redirect to .info stops", old.get("stopped") == "other-host" and old["status"] == 302)
        check("old target queued on www", B + "/new" in urls)
        check("depth cap 6", any(r["reason"] == "depth-cap" for r in sk) and not any(r["depth"] > 6 for r in fetched))
        pdfs = rows(os.path.join(d, "pdfs.csv"))
        check("pdfs HEAD", {p["url"] for p in pdfs} == {B + "/s/doc.pdf", "https://static1.squarespace.com/static/f.pdf"})
        check("pdf not GET", not any(m == "GET" and "pdf" in u for m, u in CALLS))
        check("only HEAD/GET", {m for m, u in CALLS} <= {"GET", "HEAD"})
        check("raw files exist", all(os.path.exists(os.path.join(d, r["file"])) for r in fetched if r["file"]))
        check("done totals", "status counts" in open(os.path.join(d, "done.txt")).read())
        check("log format", all("/" in l.split(" ")[0] for l in open(os.path.join(d, "crawl.log")) if not l.startswith("#")))
        shutil.rmtree(d)

        # 429 stop and resume
        CALLS.clear()
        MODE.update(fail=("/b", 429), count=0)
        rc = run(root, "--max", "60")
        check("429 exit 3", rc == 3 and os.path.exists(os.path.join(root, "t", "state.json")))
        check("429 no done.txt", not os.path.exists(os.path.join(root, "t", "done.txt")))
        MODE["fail"] = None
        rc = run(root, "--max", "60", "--resume")
        urls = {json.loads(l)["url"] for l in open(os.path.join(root, "t", "fetched.jsonl"))}
        check("resume after 429 ends, /b fetched", rc == 0 and B + "/b" in urls)
        shutil.rmtree(os.path.join(root, "t"))

        # three 5xx in a row
        MODE.update(fail=("/b", 503), count=0)
        rc = run(root, "--max", "60")
        check("single 5xx does not stop", rc == 0)
        shutil.rmtree(os.path.join(root, "t"))
        sites = (B + "/a", B + "/b", B + "/c")
        orig = fake_request_once

        def three(url, method="GET", timeout=0, max_bytes=0):
            if url in sites:
                CALLS.append((method, url))
                return {"status": 500, "headers": {}, "body": b"", "truncated": False, "error": None}
            return orig(url, method, timeout, max_bytes)
        MODE["fail"] = None
        fetch.request_once = three
        rc = run(root, "--max", "60")
        check("three 5xx exit 3", rc == 3, str(rc))
        fetch.request_once = orig
        shutil.rmtree(os.path.join(root, "t"))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    print("ALL OK" if not failures else "FAILED: %s" % failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
