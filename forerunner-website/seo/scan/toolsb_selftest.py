#!/usr/bin/env python3
"""toolsb_selftest.py: offline test of extract.py, links.py, census.py and detect.py.

    cd TOOLS && python3 toolsb_selftest.py     # prints ALL OK

Builds a fake snapshot (crawl/_selftest_b, removed at the end), runs the four scripts and
checks the results against values worked out by hand. No network.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

# Hermetic: use a temp data root (inherited by the child processes), never the real one.
_TMP_ROOT = tempfile.mkdtemp(prefix="fr_seo_selftest_b_")
os.environ["FR_SEO_DATA"] = _TMP_ROOT

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common

NAME = "_selftest_b"
SNAP = os.path.join(common.CRAWL_ROOT, NAME)
HERE = os.path.dirname(os.path.abspath(__file__))
FAILS = []


def check(label, ok):
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        FAILS.append(label)


def page(title="T", desc="d", canon=None, h1="<h1>One</h1>", lang=' lang="nl"', og_image="https://x/i.png",
         body="", robots="", extra_head=""):
    return """<!doctype html><html%s><head><title>%s</title>
<meta name="description" content="%s" />%s
%s<meta property="og:image" content="%s"/>%s
<script type="application/ld+json">{"@type":"LocalBusiness","address":"","name":"N","geo":{"@type":"GeoCoordinates","latitude":""}}</script>
<script type="application/ld+json">{ not json </script>%s
<svg><title>icon</title></svg></head><body><header id="header"><nav><a href="/a">Menu A</a></nav></header>
<main>%s <p>one two three</p>%s</main><footer><a href="/b">Foot B</a><a href="https://forerunner.info/a">Info foot</a></footer></body></html>
""" % (lang, title, desc, ("\n<link rel=\"canonical\" href=\"%s\"/>" % canon) if canon else "", robots,
       og_image, "", extra_head, h1, body)


def main():
    if os.path.exists(SNAP):
        shutil.rmtree(SNAP)
    os.makedirs(os.path.join(SNAP, "raw"))
    sm = ('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          '<url><loc>https://forerunner.info/a</loc></url><url><loc>https://forerunner.info/b</loc></url>'
          '<url><loc>https://forerunner.info/orphan</loc></url><url><loc>https://forerunner.info/gone</loc></url>'
          '</urlset>')
    pages = {
        "/": page(title="Home", canon="https://www.forerunner.nl",
                  body='<a href="/a">Go A</a> <a href="https://forerunner.info/c?x=1#f">Info C</a>'
                       '<a href="mailto:x@y.nl">m</a><a href="#top">t</a>'
                       '<iframe data-src="https://go.forerunner.nl/donate/FR230"></iframe>'
                       '<a href="https://forerunner-info.appspot.com/donate/FR102">Geef</a>'
                       '<a href="https://forerunner.us2.list-manage.com/subscribe?u=1">Nieuwsbrief</a>'
                       '<img src="a.png" alt="ok"><img src="b.png"><img src="c.png" alt="">'),
        "/a": page(title="Forerunner", desc="", canon="https://forerunner.info/a", h1="<h1>One</h1><h1>Two</h1>",
                   lang="", og_image="http://x/i.png", robots='<meta name="robots" content="noindex,follow">',
                   body='<a href="/b">to b</a><a href="/c"><img alt="pic" src="p.png"></a>'),
        "/c": page(title="C &amp; D — Forerunner", h1="<h1></h1>", canon="https://www.forerunner.nl/c/",
                   body='<a href="/">home</a>'),
        "/gone": "<html lang=nl><head><title>Not found</title></head><body><main>nope</main></body></html>",
    }
    recs, n = [], 0

    def add(url, file_text, status=200, hops=None, ctype="text/html;charset=utf-8", fname=None, **kw):
        nonlocal n
        n += 1
        body = file_text.encode("utf-8") if isinstance(file_text, str) else b""
        rel = ""
        if file_text is not None:
            rel = "raw/%s.%s" % (hashlib.sha1(url.encode()).hexdigest(), "html" if "html" in ctype else "bin")
            with open(os.path.join(SNAP, rel), "wb") as fh:
                fh.write(body)
        rec = {"url": url, "hops": hops or [{"url": url, "status": status, "location": None}],
               "final_url": kw.pop("final_url", url), "status": status, "content_type": ctype,
               "bytes": kw.pop("bytes", len(body)), "sha256": hashlib.sha256(body).hexdigest(),
               "file": rel, "depth": 0, "found_on": "seed", "fetched_at": "x", "method": kw.pop("method", "GET")}
        recs.append(rec)

    B = "https://www.forerunner.nl"
    add(B + "/", pages["/"], bytes=2500000)
    add(B + "/sitemap.xml", sm, ctype="text/xml;charset=utf-8")
    add(B + "/a", pages["/a"])
    add(B + "/b", pages["/a"], status=200, final_url=B + "/a",
        hops=[{"url": B + "/b", "status": 302, "location": B + "/a"}, {"url": B + "/a", "status": 200, "location": None}])
    add(B + "/c", pages["/c"])
    add(B + "/gone", pages["/gone"], status=404)
    add(B + "/s/f.pdf", None, ctype="application/pdf", method="HEAD", bytes=5)
    with open(os.path.join(SNAP, "fetched.jsonl"), "w", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        fh.write('{"url": "https://www.forerunner.nl/half", "hops": [')   # a half-written last line
    with open(os.path.join(SNAP, "skipped.csv"), "w") as fh:
        fh.write("url,reason,found_on\nhttps://www.forerunner.nl/x?offset=1,query,https://www.forerunner.nl/\n")

    for script in ("extract", "census", "links", "detect"):
        r = subprocess.run([sys.executable, os.path.join(HERE, script + ".py"), "--snapshot", NAME],
                           capture_output=True, text=True)
        check("%s.py exits 0 (%s)" % (script, r.stderr.strip()[-200:]), r.returncode == 0)
    P = {p["url"]: p for p in map(json.loads, open(os.path.join(SNAP, "pages.jsonl")))}
    check("pages.jsonl: 5 HTML rows (half line and pdf skipped)", len(P) == 5)
    a, home, c = P[B + "/a"], P[B + "/"], P[B + "/c"]
    check("title ignores svg title", home["title"] == "Home" and home["title_count"] == 1)
    check("title entity decoded", c["title"] == "C & D — Forerunner")
    check("two h1", a["h1"] == ["One", "Two"])
    check("empty h1 counted", c["h1"] == [""])
    check("meta description empty", a["meta_description"] == "" and home["meta_description"] == "d")
    check("html lang missing", a["html_lang"] is None and home["html_lang"] == "nl")
    check("meta robots", a["meta_robots"] == "noindex,follow")
    check("redirect row", P[B + "/b"]["is_redirect_source"] and P[B + "/b"]["redirect_hops"] == 1
          and P[B + "/b"]["status"] == 302 and P[B + "/b"]["final_status"] == 200)
    check("jsonld types and empties", home["jsonld"][0]["types"] == ["LocalBusiness", "GeoCoordinates"]
          and home["jsonld"][0]["empty_properties"] == ["LocalBusiness.address", "LocalBusiness.geo.latitude"])
    check("jsonld invalid block", home["jsonld"][1]["error"] is not None)
    check("images", home["images"] == {"count": 3, "no_alt": 2, "alt_missing": 1, "alt_empty": 1})
    check("iframe host and path", home["iframes"][0]["host"] == "go.forerunner.nl"
          and home["iframes"][0]["path"] == "/donate/FR230")
    codes = sorted((d["kind"], d["project_code"]) for d in home["donate"])
    check("donate links with project code", codes == [("iframe", "FR230"), ("link", "FR102")])
    check("newsletter link", len(home["newsletter"]["links"]) == 1)
    check("info links: query and fragment dropped, host mapped to www",
          [l["target"] for l in home["links"]["info"]] == ["https://www.forerunner.nl/c", "https://www.forerunner.nl/a"])
    check("mailto and fragment not links", home["link_counts"]["other_schemes"] == {"mailto": 1}
          and home["link_counts"]["fragment_only"] == 1)
    areas = {(l["area"], l["anchor"]) for l in home["links"]["internal"]}
    check("areas nav/content/footer", ("nav", "Menu A") in areas and ("content", "Go A") in areas
          and ("footer", "Foot B") in areas)
    check("main text words: nav and footer excluded, block tags split words (got %d)" % home["words"],
          home["words"] == 8)
    check("anchor from image alt", any(l["anchor"] == "[img] pic" for l in a["links"]["internal"]))

    import csv
    rows = list(csv.DictReader(open(os.path.join(SNAP, "inventory.csv"))))
    inv = {r["url"]: r for r in rows}
    check("inventory: sitemap-only URL listed unknown", inv[B + "/orphan"]["indexable"] == "unknown"
          and inv[B + "/orphan"]["in_sitemap"] == "yes")
    check("inventory: redirect not indexable", inv[B + "/b"]["indexable"] == "no" and "redirect-302" in inv[B + "/b"]["why_not"])
    check("inventory: noindex", "noindex-meta" in inv[B + "/a"]["why_not"])
    check("inventory: canonical other host", inv[B + "/a"]["canonical_self"] == "no"
          and inv[B + "/a"]["canonical_issue"] == "other-host")
    check("inventory: trailing-slash canonical is self", inv[B + "/c"]["canonical_self"] == "yes")
    check("inventory: home class and 404", inv[B + "/"]["class"] == "home" and inv[B + "/gone"]["indexable"] == "no")
    check("inventory: pdf is a file", inv[B + "/s/f.pdf"]["class"] == "file" and inv[B + "/s/f.pdf"]["indexable"] == "yes")

    det = [json.loads(l) for l in open(os.path.join(SNAP, "detected.jsonl"))]
    def has(rule, url, sub=""):
        return any(d["rule"] == rule and d["url"] == B + url and sub in d["observed"] for d in det)
    check("detect: empty meta description", has("meta_description_empty", "/a", "empty"))
    check("detect: no h1 only on pages with 0 h1", not has("h1_missing", "/a") and not has("h1_missing", "/c"))
    check("detect: multiple h1", has("h1_multiple", "/a", "2 h1"))
    check("detect: title is suffix only", has("title_missing_or_suffix_only", "/a"))
    check("detect: 302 on /b", has("redirect_302", "/b"))
    check("detect: info link in content", has("info_link_in_content", "/")
          and not any(d["rule"] == "info_link_in_content" and d["url"] == B + "/a" for d in det))
    check("detect: canonical other host", has("canonical_not_www_or_not_self", "/a", "other-host"))
    check("detect: not in sitemap", has("not_in_sitemap", "/") and not has("not_in_sitemap", "/a"))
    check("detect: in sitemap but 404", has("in_sitemap_not_200", "/gone", "404"))
    check("detect: in sitemap but 302", has("in_sitemap_not_200", "/b", "302"))
    check("detect: image without alt", has("image_without_alt", "/", "2 of 3"))
    check("detect: jsonld empty", has("jsonld_property_empty", "/", "LocalBusiness.geo.latitude"))
    check("detect: og:image http", has("og_image_missing_or_http", "/a", "http: http://x/i.png"))
    check("detect: lang missing", has("html_lang_missing", "/a"))
    check("detect: over 2,000,000 bytes", has("page_over_2000000_bytes", "/", "2500000"))
    check("detect: no content rule on the redirect source", not has("html_lang_missing", "/b"))
    check("detect: every exact quote is in its evidence file",
          "quotes exact" in subprocess.run([sys.executable, os.path.join(HERE, "detect.py"), "--snapshot", NAME],
                                           capture_output=True, text=True).stdout
          and all(d["quote"] is None or d["quote_kind"] == "exact" for d in det))
    summary = open(os.path.join(SNAP, "detected-summary.md")).read()
    check("detect: summary says 0 quotes not found", "; 0 are not." in summary)

    lp = {r["url"]: r for r in csv.DictReader(open(os.path.join(SNAP, "link-pages.csv")))}
    check("links: depth from / (a=1, c=1 via info link only in info column)",
          lp[B + "/a"]["depth"] == "1" and lp[B + "/c"]["depth"] == "2" and lp[B + "/c"]["depth_with_info_links"] == "1")
    check("links: /b resolves to /a through the redirect", lp[B + "/a"]["inlink_sources"] != "0")
    report = open(os.path.join(SNAP, "link-report.md")).read()
    check("links: orphan listed", "/orphan" in report.split("## Orphans")[1].split("## Pages that link")[0])
    shutil.rmtree(SNAP)
    shutil.rmtree(_TMP_ROOT, ignore_errors=True)
    print("ALL OK" if not FAILS else "FAILED: %d" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
