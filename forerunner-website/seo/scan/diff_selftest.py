#!/usr/bin/env python3
"""diff_selftest.py: offline test of diff.py.

    cd TOOLS && python3 diff_selftest.py     # prints ALL OK

Builds a small pair of snapshots in a temp folder: about a dozen records copied from the real
snapshot 2026-11-21-night (fetched.jsonl, raw files, pages.jsonl, links.csv, detected.jsonl,
inventory.csv, the sitemap), then altered one change at a time. Runs diff.py on the pair and
checks that each change is reported once and only once, and in the right section. Also checks
that old == new reports nothing, that a second run gives identical files, that missing files
are survived, and that every kind of expectation line passes and fails as it should.
The temp folder is removed at the end. No network. Writes nothing in $FR_SEO_DATA.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common
import extract

HERE = os.path.dirname(os.path.abspath(__file__))
REAL = os.path.join(common.CRAWL_ROOT, "2026-11-21-night")
B = common.BASE
FAILS = []


def check(label, ok):
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        FAILS.append(label)


def load_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def write_jsonl(path, items):
    with open(path, "w", encoding="utf-8") as fh:
        for i in items:
            fh.write(json.dumps(i, ensure_ascii=False) + "\n")


def read(path, mode="r"):
    with open(path, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def run(args):
    r = subprocess.run([sys.executable, os.path.join(HERE, "diff.py")] + args, capture_output=True, text=True)
    return r


def only(items, pred):
    return [i for i in items if pred(i)]


# ---------------------------------------------------------------- building the pair

def build(tmp):
    fetched = load_jsonl(os.path.join(REAL, "fetched.jsonl"))
    pages = load_jsonl(os.path.join(REAL, "pages.jsonl"))
    rec_by_url = {r["url"]: r for r in fetched if r["method"] == "GET" and not r.get("via")}
    row_by_url = {r["url"]: r for r in pages if not r.get("via") and not r["is_redirect_source"]}

    cands = []
    for url, row in row_by_url.items():
        rec = rec_by_url.get(url)
        if not rec or rec["status"] != 200 or len(rec["hops"]) != 1 or "/category/" in url or "/tag/" in url:
            continue
        if not (row["title"] and row["meta_description"] and any(row["h1"]) and 80 <= row["words"] <= 600
                and (row["bytes"] or 0) < 700000):
            continue
        if b"</main>" not in read(os.path.join(REAL, rec["file"]), "rb"):
            continue
        cands.append((row["bytes"], url))
    cands.sort()
    names = ["title", "desc", "h1", "words", "text", "date", "link", "link2", "status", "chain", "dropped",
             "slash", "control"]
    if len(cands) < len(names):
        sys.exit("not enough usable pages in the real snapshot")
    P = {n: cands[i][1] for i, n in enumerate(names)}
    P["redirect"] = B + "/doe-mee"                    # a real 302 to /kind-sponsoren
    P["list"] = B + "/posts"                          # a list page
    dead = [r for r in fetched if r["method"] == "GET" and r["status"] == 404]
    P["dead"] = dead[0]["url"]                        # a real 404 page, alive in new
    P["sitemap"] = B + "/sitemap.xml"
    P["onlynew"] = B + "/test-only-new"
    sample = set(P.values()) - {P["onlynew"]}
    for u in sample:
        if u not in rec_by_url:
            sys.exit("missing record for " + u)

    old_dir, new_dir = os.path.join(tmp, "old"), os.path.join(tmp, "new")
    snaps = {}
    for d in (old_dir, new_dir):
        os.makedirs(os.path.join(d, "raw"))
        shutil.copy(os.path.join(REAL, "done.txt"), d)
    recs = {u: dict(rec_by_url[u]) for u in sample}
    recs_old = {u: json.loads(json.dumps(r)) for u, r in recs.items()}
    recs_new = {u: json.loads(json.dumps(r)) for u, r in recs.items()}
    rows_old, rows_new = {}, {}
    for u in sample:
        src = recs[u]
        for d in (old_dir, new_dir):
            if src.get("file"):
                shutil.copy(os.path.join(REAL, src["file"]), os.path.join(d, src["file"]))
        row = None
        for r in pages:
            if r["url"] == u and not r.get("via"):
                row = r
                break
        if row:
            rows_old[u], rows_new[u] = json.loads(json.dumps(row)), json.loads(json.dumps(row))

    def rebuild(d, recd, rowsd, url):
        rec = dict(recd[url])
        rowsd[url] = extract.build_row(d, rec)

    def insert_main(d, url, html_fragment):
        path = os.path.join(d, recs[url]["file"])
        text = read(path)
        text = text.replace("</main>", html_fragment + "</main>", 1)
        write(path, text)

    # ---- fields
    rows_new[P["title"]]["title"] = "A brand new title for the test"
    rows_new[P["desc"]]["meta_description"] = None
    rows_new[P["h1"]]["h1"], rows_new[P["h1"]]["h1_areas"] = [], []
    rows_new[P["words"]]["words"] = int(rows_old[P["words"]]["words"] * 0.5)
    # ---- status, redirect, chain
    r = recs_new[P["status"]]
    r["status"], r["final_url"] = 404, P["status"]
    r["hops"] = [{"url": P["status"], "status": 404, "location": None}]
    rows_new[P["status"]]["status"] = rows_new[P["status"]]["final_status"] = 404
    r = recs_new[P["redirect"]]
    r["hops"][0]["status"] = 301                     # 302 -> 301
    rows_new[P["redirect"]] = json.loads(json.dumps(pages_row(pages, P["redirect"])))
    rows_old[P["redirect"]] = json.loads(json.dumps(pages_row(pages, P["redirect"])))
    rows_new[P["redirect"]]["status"] = 301
    r = recs_new[P["chain"]]
    u = P["chain"]
    r["hops"] = [{"url": u, "status": 301, "location": u.replace("https://", "http://")},
                 {"url": u.replace("https://", "http://"), "status": 301, "location": u},
                 {"url": u, "status": 200, "location": None}]
    rows_new[u]["status"] = 301
    # ---- text
    insert_main(old_dir, P["text"], "<p>Een regel die alleen in de oude versie van de test staat.</p>")
    insert_main(new_dir, P["text"], "<p>Een nieuwe regel die alleen in de nieuwe versie van de test staat.</p>")
    insert_main(old_dir, P["date"], "<p>Gepubliceerd op 12 mei 2020 door de redactie van de test.</p>")
    insert_main(new_dir, P["date"], "<p>Gepubliceerd op 13 mei 2020 door de redactie van de test.</p>")
    insert_main(new_dir, P["list"], "<p>Een nieuw bericht in de lijst van de test, met een lange titel.</p>")
    for u in (P["text"], P["date"], P["list"]):
        rebuild(old_dir, recs_old, rows_old, u)
        rebuild(new_dir, recs_new, rows_new, u)
    # ---- only old, only new, slash spelling, dead page alive in new
    del recs_new[P["dropped"]], rows_new[P["dropped"]]
    os.remove(os.path.join(new_dir, recs[P["dropped"]]["file"]))
    r = json.loads(json.dumps(recs_old[P["control"]]))
    r["url"] = r["final_url"] = P["onlynew"]
    r["hops"] = [{"url": P["onlynew"], "status": 200, "location": None}]
    recs_new[P["onlynew"]] = r
    row = json.loads(json.dumps(rows_old[P["control"]]))
    row["url"] = row["final_url"] = P["onlynew"]
    rows_new[P["onlynew"]] = row
    for k in ("url", "final_url"):
        recs_new[P["slash"]][k] = P["slash"] + "/"
        rows_new[P["slash"]][k] = P["slash"] + "/"
    recs_new[P["slash"]]["hops"] = [{"url": P["slash"] + "/", "status": 200, "location": None}]
    r = recs_new[P["dead"]]
    r["status"] = 200
    r["hops"] = [{"url": P["dead"], "status": 200, "location": None}]
    rows_new[P["dead"]]["status"] = rows_new[P["dead"]]["final_status"] = 200

    # ---- sitemap
    sm_rec = recs[P["sitemap"]]
    for d in (old_dir, new_dir):
        shutil.copy(os.path.join(REAL, sm_rec["file"]), os.path.join(d, sm_rec["file"]))
    sm_path = os.path.join(new_dir, sm_rec["file"])
    sm = read(sm_path)
    first = re.search(r"<url>.*?</url>", sm, re.S).group(0)
    removed_loc = re.search(r"<loc>\s*([^<]*?)\s*</loc>", first).group(1)
    sm = sm.replace(first, "", 1).replace("</urlset>", "<url><loc>https://forerunner.info/test-new-loc</loc></url></urlset>")
    write(sm_path, sm)

    # ---- links
    with open(os.path.join(REAL, "links.csv"), encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        head = rd.fieldnames
        real_links = [r for r in rd if r["source"] in sample]
    # a target of P[link] that it links to exactly once and that is not a page of the sample
    mine = [r for r in real_links if r["source"] == P["link"] and r["kind"] == "internal"]
    counts = {}
    for r in mine:
        counts[r["target"]] = counts.get(r["target"], 0) + 1
    gone_target = sorted(t for t, n in counts.items() if n == 1 and t not in sample)[0]
    links_old = [dict(r) for r in real_links]
    links_new = [dict(r) for r in real_links if not (r["source"] == P["link"] and r["target"] == gone_target)]

    def lrow(source, target, kind="internal", href=None):
        return {"source": source, "target": target, "anchor": "test", "rel": "", "area": "content", "kind": kind,
                "href": href or target, "source_status": "200"}

    added_target = B + "/test-added-target"
    links_new.append(lrow(P["link"], added_target))
    links_new.append(lrow(P["link"], P["status"]))                         # link to a page that is 404 in new
    for ls in (links_old, links_new):
        ls.append(lrow(P["link2"], P["dead"]))                             # dead in old, alive in new
    links_new.append(lrow(P["link2"], B + "/test-info-target", "info", "https://forerunner.info/test-info-target"))

    def write_links(d, rows):
        with open(os.path.join(d, "links.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=head, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)

    write_links(old_dir, links_old)
    write_links(new_dir, links_new)
    # pages.jsonl keeps the same links (the expectation lines read them from there)
    li = rows_new[P["link"]]["links"]["internal"]
    rows_new[P["link"]]["links"]["internal"] = [x for x in li if x["target"] != gone_target] + [
        {"target": added_target, "href": added_target, "anchor": "test", "rel": "", "area": "content"}]
    rows_new[P["link2"]]["links"]["info"].append(
        {"target": B + "/test-info-target", "href": "https://forerunner.info/test-info-target", "anchor": "test",
         "rel": "", "area": "content", "tag": ""})

    # ---- detected
    det = [d for d in load_jsonl(os.path.join(REAL, "detected.jsonl")) if d["url"] in sample]
    fixed_line = [d for d in det if d["url"] == P["title"]][0]
    det_old = list(det)
    det_new = [d for d in det if d is not fixed_line]
    new_line = dict(fixed_line, rule="h1_missing", url=P["control"], observed="0 h1 (test)")
    det_new.append(new_line)
    write_jsonl(os.path.join(old_dir, "detected.jsonl"), det_old)
    write_jsonl(os.path.join(new_dir, "detected.jsonl"), det_new)

    # ---- inventory
    with open(os.path.join(REAL, "inventory.csv"), encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        ihead = rd.fieldnames
        inv = [r for r in rd if r["url"] in sample]
    for d in (old_dir, new_dir):
        with open(os.path.join(d, "inventory.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=ihead, lineterminator="\n")
            w.writeheader()
            w.writerows(inv)

    # ---- fetched.jsonl and pages.jsonl
    def order(d):
        return [u for u in sorted(d)]

    write_jsonl(os.path.join(old_dir, "fetched.jsonl"), [recs_old[u] for u in order(recs_old)])
    write_jsonl(os.path.join(new_dir, "fetched.jsonl"), [recs_new[u] for u in order(recs_new)])
    write_jsonl(os.path.join(old_dir, "pages.jsonl"), [rows_old[u] for u in order(rows_old)])
    write_jsonl(os.path.join(new_dir, "pages.jsonl"), [rows_new[u] for u in order(rows_new)])
    return {"old": old_dir, "new": new_dir, "P": P, "removed_loc": removed_loc, "gone_target": gone_target,
            "added_target": added_target, "fixed_line": fixed_line, "new_line": new_line}


def pages_row(pages, url):
    for r in pages:
        if r["url"] == url and r["is_redirect_source"]:
            return r
    raise KeyError(url)


# ---------------------------------------------------------------- the checks

def main():
    if not os.path.exists(os.path.join(REAL, "pages.jsonl")):
        print("SKIP: the real snapshot 2026-11-21-night (with pages.jsonl) is needed as the source of the records")
        return 0
    tmp = tempfile.mkdtemp(prefix="diff_selftest_")
    try:
        return test(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def units():
    import diff
    check("word count: 15 words of 100 is below the 20-word floor", diff.classify("words", 100, 115) is None)
    check("word count: 30 words of 1000 is below 5%", diff.classify("words", 1000, 1030) is None)
    check("word count: 30 words of 100 counts", diff.classify("words", 100, 130) == "up")
    check("word count: down counts too", diff.classify("words", 200, 100) == "down")
    check("empty and none are the same, so no change", diff.classify("title", None, None) is None)
    check("h1: an empty h1 does not count as an h1", diff.classify("h1", [], [""]) is None)
    check("added, removed, changed", [diff.classify("title", a, b) for a, b in ((None, "x"), ("x", None), ("x", "y"))]
          == ["added", "removed", "changed"])
    check("same page: slash and http/https", diff.ukey("http://www.forerunner.nl/a/") == diff.ukey("https://www.forerunner.nl/a"))
    check("home keeps its slash", diff.ukey("https://www.forerunner.nl/") == "www.forerunner.nl/")
    rem, add = diff.line_diff(["Geplaatst op 12 mei 2020 door de redactie", "Een vaste regel van meer dan twintig tekens"],
                              ["Geplaatst op 3 juni 2021 door de redactie", "Een vaste regel van meer dan twintig tekens"])
    check("date-only change cancels out", rem == [] and add == [])
    rem, add = diff.line_diff(["Een kort stukje", "Dit is een lange regel met veel woorden"], ["Een ander stukje"])
    check("lines under 20 characters are ignored", rem == ["Dit is een lange regel met veel woorden"] and add == [])


def test(tmp):
    units()
    X = build(tmp)
    P = X["P"]
    out = os.path.join(tmp, "out")
    r = run(["--old", X["old"], "--new", X["new"], "--out", out])
    check("diff.py exits 0 (%s)" % r.stderr.strip()[-200:], r.returncode == 0)
    D = json.loads(read(os.path.join(out, "diff.json")))
    md = read(os.path.join(out, "diff.md"))

    def urls_of(items, key="url"):
        return sorted(i[key] for i in items)

    # ---- totals
    check("only in old: exactly the dropped page", urls_of(D["urls"]["only_old"]) == [P["dropped"]])
    check("only in new: exactly the added page", urls_of(D["urls"]["only_new"]) == [P["onlynew"]])
    check("trailing slash: one pair reported as the same page, not as only old/new",
          [m["new"] for m in D["urls"]["matched_despite_spelling"]] == [P["slash"] + "/"]
          and P["slash"] not in urls_of(D["urls"]["only_old"]) and P["slash"] + "/" not in urls_of(D["urls"]["only_new"])
          and "written differently" in md)
    check("urls in both = records in old minus dropped", D["urls"]["in_both"] == len(D["old"]["files"]) * 0 + D["old"]["urls"] - 1)

    # ---- status
    sc = {(g["old"], g["new"]): g["urls"] for g in D["status_changes"]["groups"]}
    check("status groups are exactly 200>404, 302>301, 200>301, 404>200",
          sorted(sc) == [(200, 301), (200, 404), (302, 301), (404, 200)])
    check("200>404 once", sc[(200, 404)] == [P["status"]])
    check("302>301 once", sc[(302, 301)] == [P["redirect"]])
    check("200>301 once (the chain page)", sc[(200, 301)] == [P["chain"]])
    check("404>200 once (the revived page)", sc[(404, 200)] == [P["dead"]])
    check("status total 4", D["status_changes"]["total"] == 4)

    # ---- redirects
    red = {x["url"]: x for x in D["redirects"]}
    check("redirect changes: the 302>301 page and the chain page, once each",
          sorted(red) == sorted([P["redirect"], P["chain"]]) and len(D["redirects"]) == 2)
    check("chain page: old 0 hops, new 2 hops", red[P["chain"]]["old"]["hops"] == 0 and red[P["chain"]]["new"]["hops"] == 2)
    check("302>301 page: old and new chain keep one hop",
          red[P["redirect"]]["old"]["chain"][0][0] == 302 and red[P["redirect"]]["new"]["chain"][0][0] == 301)

    # ---- fields
    ch = {c["url"]: c["changes"] for c in D["pages"]["changes"]}
    check("exactly the four field-change pages changed fields", sorted(ch) == sorted([P["title"], P["desc"], P["h1"], P["words"]]))
    check("title: only the title changed, kind changed", list(ch[P["title"]]) == ["title"] and ch[P["title"]]["title"]["kind"] == "changed"
          and ch[P["title"]]["title"]["new"] == "A brand new title for the test")
    check("description removed", list(ch[P["desc"]]) == ["meta_description"] and ch[P["desc"]]["meta_description"]["kind"] == "removed")
    check("h1 removed", list(ch[P["h1"]]) == ["h1"] and ch[P["h1"]]["h1"]["kind"] == "removed")
    check("words down", list(ch[P["words"]]) == ["words"] and ch[P["words"]]["words"]["kind"] == "down")
    labels = {g["label"]: g["count"] for g in D["pages"]["groups"]}
    check("groups: one page each", labels == {"title changed": 1, "description removed": 1, "H1 removed": 1,
                                              "word count down": 1})
    check("new title appears once in diff.md", md.count("A brand new title for the test") == 1)

    # ---- text
    tp = {t["url"]: t for t in D["text"]["pages"]}
    check("text: only the text page has line detail", list(tp) == [P["text"]])
    check("text: one line added, one removed",
          tp[P["text"]]["added"] == ["Een nieuwe regel die alleen in de nieuwe versie van de test staat."]
          and tp[P["text"]]["removed"] == ["Een regel die alleen in de oude versie van de test staat."])
    check("text: the date-only change is ignored", D["text"]["ignored_whitespace_or_date"] == [P["date"]])
    check("text: the list page is listed without detail",
          [(x["url"], x["added"], x["removed"]) for x in D["text"]["list_pages"]] == [(P["list"], 1, 0)])
    check("added text line appears once in diff.md", md.count("alleen in de nieuwe versie van de test staat") == 1)
    check("date line is not in diff.md", "12 mei 2020" not in md and "13 mei 2020" not in md)
    check("list page text line is not in diff.md", "Een nieuw bericht in de lijst" not in md)

    # ---- links
    K = D["links"]
    tg = {t["target"]: t for t in K["targets"]}
    check("links: removed target reported once", tg[X["gone_target"]]["removed_on"] == 1 and tg[X["gone_target"]]["added_on"] == 0)
    check("links: added target reported once", tg[X["added_target"]]["added_on"] == 1 and tg[X["added_target"]]["removed_on"] == 0)
    check("links: targets are exactly removed, added, and the link to the 404 page",
          sorted(tg) == sorted([X["gone_target"], X["added_target"], P["status"]]))
    check("links: one source page changed", [s["source"] for s in K["sources"]] == [P["link"]])
    nd = K["new_dead"]
    check("links: the new dead target is the page that became 404, listed once, with the added link among its sources",
          [t["target"] for t in nd] == [P["status"]] and P["link"] in nd[0]["sources"]
          and K["new_dead_count"] == nd[0]["count"] == len(set(nd[0]["sources"])))
    check("links: fixed dead link is link2 -> dead page, once",
          [(t["target"], t["sources"]) for t in K["fixed_dead"]] == [(P["dead"], [P["link2"]])] and K["fixed_dead_count"] == 1)
    wh = K["watch_hosts"]["forerunner.info"]
    check("links: forerunner.info counted old and new (+1)", wh["new"]["links"] == wh["old"]["links"] + 1)
    check("links: one new mixed-host link",
          [(m["label"], m["source"]) for m in K["new_mixed_host"]] == [("forerunner.info", P["link2"])])

    # ---- sitemap
    S = D["sitemap"]
    check("sitemap: one added, one removed", S["added"] == ["https://forerunner.info/test-new-loc"]
          and S["removed"] == [X["removed_loc"]] and S["hosts_new"] == S["hosts_old"])

    # ---- detected
    det = D["detected"]["rules"]
    fl, nl = X["fixed_line"], X["new_line"]
    check("detected: the removed line is fixed once", det[fl["rule"]]["fixed"] == 1 and det[fl["rule"]]["fixed_urls"] == [fl["url"]])
    check("detected: the added line is new once", det["h1_missing"]["new"] == 1 and det["h1_missing"]["new_urls"] == [nl["url"]])
    check("detected: totals fixed 1, new 1", D["detected"]["totals"]["fixed"] == 1 and D["detected"]["totals"]["new"] == 1
          and sum(r["fixed"] for r in det.values()) == 1)

    # ---- regressions
    G = D["regressions"]
    check("regression: lost description once", urls_of(G["lost_description"]) == [P["desc"]])
    check("regression: lost h1 once", urls_of(G["lost_h1"]) == [P["h1"]])
    check("regression: lost words once", urls_of(G["lost_words"]) == [P["words"]])
    check("regression: no lost title (the title changed, it did not go)", G["lost_title"] == [])
    check("regression: new 404 once", urls_of(G["new_errors"]) == [P["status"]] and G["new_errors"][0]["in_old"])
    check("regression: new chain of two hops once", urls_of(G["new_long_redirects"]) == [P["chain"]])
    check("regression: new mixed-host link once", len(G["new_mixed_host_links"]) == 1)
    check("regression: total 6", G["total"] == 6)
    check("regressions come before the details in diff.md",
          md.index("## Possible regressions") < md.index("## URLs") < md.index("## Page fields"))

    # ---- same files on a second run
    out2 = os.path.join(tmp, "out2")
    run(["--old", X["old"], "--new", X["new"], "--out", out2])
    check("second run: identical diff.json and diff.md",
          read(os.path.join(out, "diff.json")) == read(os.path.join(out2, "diff.json"))
          and read(os.path.join(out, "diff.md")) == read(os.path.join(out2, "diff.md")))

    # ---- old == new: nothing
    out3 = os.path.join(tmp, "out3")
    r = run(["--old", X["old"], "--new", X["old"], "--out", out3])
    D3 = json.loads(read(os.path.join(out3, "diff.json")))
    check("old == new: no change anywhere",
          r.returncode == 0 and D3["status_changes"]["total"] == 0 and not D3["redirects"] and not D3["pages"]["changes"]
          and not D3["text"]["pages"] and not D3["text"]["list_pages"] and not D3["links"]["targets"]
          and not D3["sitemap"]["added"] and not D3["sitemap"]["removed"] and D3["detected"]["totals"]["fixed"] == 0
          and D3["detected"]["totals"]["new"] == 0 and D3["regressions"]["total"] == 0
          and not D3["urls"]["only_old"] and not D3["urls"]["only_new"])

    # ---- missing files
    lean = os.path.join(tmp, "lean")
    shutil.copytree(X["new"], lean, ignore=shutil.ignore_patterns("links.csv", "detected.jsonl", "inventory.csv"))
    out4 = os.path.join(tmp, "out4")
    r = run(["--old", X["old"], "--new", lean, "--out", out4])
    D4 = json.loads(read(os.path.join(out4, "diff.json")))
    check("no links.csv and no detected.jsonl in new: still exits 0 and gives status, fields and text",
          r.returncode == 0 and not D4["links"]["available"] and not D4["detected"]["available"]
          and D4["status_changes"]["total"] == 4 and len(D4["pages"]["changes"]) == 4 and len(D4["text"]["pages"]) == 1)
    check("the notes say what is missing", any("links.csv" in n for n in D4["notes"]) and any("detected.jsonl" in n for n in D4["notes"]))
    nopages = os.path.join(tmp, "nopages")
    shutil.copytree(X["new"], nopages, ignore=shutil.ignore_patterns("pages.jsonl"))
    out5 = os.path.join(tmp, "out5")
    r = run(["--old", X["old"], "--new", nopages, "--out", out5])
    D5 = json.loads(read(os.path.join(out5, "diff.json")))
    check("no pages.jsonl in new: still exits 0; status and links stay, fields and text are skipped",
          r.returncode == 0 and not D5["pages"]["available"] and D5["status_changes"]["total"] == 4
          and D5["links"]["available"] and "skipped" in read(os.path.join(out5, "diff.md")))
    check("a snapshot name that does not exist is refused", run(["--old", "no-such-snapshot", "--new", X["new"]]).returncode != 0)

    # ---- expectations
    exp = os.path.join(tmp, "expected.txt")
    gone = X["gone_target"].replace(B, "")
    info_pages = sorted(r["url"] for r in load_jsonl(os.path.join(X["new"], "pages.jsonl")) if r["links"]["info"])
    lines = [
        ("status %s 404" % short(P["status"]), True),
        ("status %s 200" % short(P["status"]), False),
        ("status /never-crawled 200", False),
        ("redirect %s -> /kind-sponsoren 301" % short(P["redirect"]), True),
        ("redirect %s -> /kind-sponsoren 302" % short(P["redirect"]), False),
        ("redirect %s -> /elsewhere 301" % short(P["redirect"]), False),
        ("redirect /never-crawled -> /x 301", False),
        ("no-link /test-removed-target-xyz", True),
        ("no-link %s" % gone, False),                       # other pages still link to it
        ("no-link %s on %s" % (gone, short(P["link"])), True),
        ("no-link /test-added-target", False),
        ("no-link /test-added-target except %s" % short(P["link"]), True),
        ("no-link /test-added-target on %s" % short(P["control"]), True),
        ("no-link forerunner.info", False),
        ("no-link forerunner.info except %s" % ",".join(short(u) for u in info_pages), True),
        ("no-link forerunner.info on %s" % short(P["link2"]), False),
        ("link %s -> /test-added-target" % short(P["link"]), True),
        ("link %s -> /test-added-target x2" % short(P["link"]), False),
        ("link %s -> %s" % (short(P["link"]), gone), False),
        ("link /not-a-page -> /x", False),
        ('text %s contains "alleen in de nieuwe versie"' % short(P["text"]), True),
        ('text %s contains "ALLEEN IN DE NIEUWE VERSIE"' % short(P["text"]), False),
        ('text %s lacks "alleen in de oude versie"' % short(P["text"]), True),
        ('text %s lacks "alleen in de nieuwe versie"' % short(P["text"]), False),
        ('text %s contains "nieuwe  regel die"' % short(P["text"]), True),
        ('text %s contains "x"' % short(P["status"]), False),
        ("# a comment and an empty line are skipped", None),
        ("", None),
        ("frobnicate /x", False),
        ("status /x", False),
    ]
    write(exp, "\n".join(l for l, _ in lines) + "\n")
    out6 = os.path.join(tmp, "out6")
    r = run(["--old", X["old"], "--new", X["new"], "--out", out6, "--expected", exp])
    E = json.loads(read(os.path.join(out6, "diff.json")))["expected"]
    want = [(l, ok) for l, ok in lines if ok is not None]
    got = [(x["line"], x["ok"]) for x in E["results"]]
    check("expectations: %d lines read, comments and empty lines skipped" % len(want), len(got) == len(want))
    for (line, ok), (gline, gok) in zip(want, got):
        check("expectation %s: %s" % ("passes" if ok else "fails", line), gok == ok)
    check("expectations: expected.md written with counts", "pass" in read(os.path.join(out6, "expected.md"))
          and E["pass"] == sum(1 for _, ok in want if ok))
    miss = [x for x in E["results"] if x["missing"]]
    check("expectations: not-crawled URLs are marked as not in the snapshot",
          sorted(x["line"] for x in miss) == sorted(["status /never-crawled 200", "redirect /never-crawled -> /x 301",
                                                     "link /not-a-page -> /x"]))
    check("--strict exits 1 on a failing line", run(["--old", X["old"], "--new", X["new"], "--out", out6,
                                                     "--expected", exp, "--strict"]).returncode == 1)
    # a probe file in the layout of fetch.py (indented JSON, one object after the other)
    probe = os.path.join(tmp, "probe.json")
    objs = [{"requested": B + "/never-crawled", "hops": [{"url": B + "/never-crawled", "status": 301, "location": B + "/x"},
                                                       {"url": B + "/x", "status": 200, "location": None}],
             "final_url": B + "/x", "final_status": 200, "headers": {}, "bytes": 1}]
    write(probe, "\n".join(json.dumps(o, indent=2) for o in objs) + "\n")
    exp2 = os.path.join(tmp, "expected2.txt")
    write(exp2, "redirect /never-crawled -> /x 301\nstatus /never-crawled 301\nstatus /never-crawled 200\n")
    out7 = os.path.join(tmp, "out7")
    run(["--old", X["old"], "--new", X["new"], "--out", out7, "--expected", exp2, "--probe", probe])
    E2 = json.loads(read(os.path.join(out7, "diff.json")))["expected"]
    check("probe file: fills a URL the crawl never requested (pass, pass, fail)",
          [x["ok"] for x in E2["results"]] == [True, True, False] and not any(x["missing"] for x in E2["results"]))

    print("ALL OK" if not FAILS else "FAILED: %d" % len(FAILS))
    return 1 if FAILS else 0


def short(url):
    return url[len(B):] if url.startswith(B) else url


if __name__ == "__main__":
    sys.exit(main())
