#!/usr/bin/env python3
"""Offline test of page_snapshot.py. Run: python3 -I page_snapshot_selftest.py (prints ALL OK)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # also works under python3 -I
import page_snapshot as ps

FAILS = []


def check(label, ok):
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        FAILS.append(label)


def page(img="1700000000001", desc="d", extra=""):
    return ("<html><head><title> T  </title><meta name='description' content='%s'>"
            "<meta property='og:image' content='https://static1.squarespace.com/x/%s/a.jpg'>"
            "<link rel='canonical' href='https://www.forerunner.nl/a'></head><body><header><h1>Menu</h1></header>"
            "<main><h1>Kop</h1><h2>Sub</h2><p>Een <a href='/b'>link</a>woord</p>"
            "<img src='/i.jpg' alt='echt' data-x='1' alt=''><img src='/j.jpg' alt=''>"
            "<script>var x='no text';</script>%s</main><footer>foot</footer></body></html>" % (desc, img, extra))


a = ps.snapshot_html(page())
check("title trimmed", a["title"] == "T")
check("main only: header h1 ignored", a["h1"] == ["Kop"] and a["h2"] == ["Sub"])
check("script text skipped", "no text" not in a["text"])
check("first alt wins (real alt, not empty)", a["images"][0]["alt"] == "echt")
check("only the second image has an empty alt", a["images_empty_alt"] == ["/j.jpg"])
check("og:image version masked", a["og_image_masked"].endswith("/<ts>/a.jpg"))
check("links read from main", a["links"] == ["/b"])

b = ps.snapshot_html(page(img="1700000000999"))
check("version bump alone is no difference", ps.diff([a], [b]) == [])
c = ps.snapshot_html(page(desc="new"))
check("description change is reported", any("description" in l for l in ps.diff([a], [c])))
e = ps.snapshot_html(page(extra="<p>extra</p>"))
check("text change is reported", any("main text changed" in l for l in ps.diff([a], [e])))
w = ps.snapshot_html(page().replace("link</a>woord", "link</a> woord"))
check("whitespace at a link boundary is not a text change",
      not any("main text" in l for l in ps.diff([a], [w])))
nc = {"url": "u", "status": 429, "checked": False}
check("429 is reported as NOT CHECKED", "NOT CHECKED" in ps.diff([a], [nc])[0])
print("ALL OK" if not FAILS else "FAILED: %d" % len(FAILS))
sys.exit(1 if FAILS else 0)
