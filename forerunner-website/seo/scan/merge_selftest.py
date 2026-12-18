#!/usr/bin/env python3
"""Offline test of merge.py: builds a throw-away scan folder under the system temp folder, runs
merge.py --root on it, checks the outputs. Never touches ROOT. Prints ALL OK."""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def finding(lid, **kw):
    d = {"local_id": lid, "title": "T " + lid, "type": "defect", "area": "technical",
         "cause_key": "meta-description-empty@template:page", "funnel_step": "follow",
         "audiences": ["P1"], "scope": "template", "url_selector": "page_type=page", "url_count": 26,
         "urls_sample": ["https://www.forerunner.nl/anbi"],
         "evidence": [{"file": "crawl/test/raw/a.html", "quote": '<meta name="description" content="" />'}],
         "observed": '26 pages have content=""', "inferred": None, "confidence": "high",
         "snapshot": "test", "fix_status": "none"}
    d.update(kw)
    return d


def main():
    tmp = tempfile.mkdtemp(prefix="merge-selftest-")
    try:
        root = os.path.join(tmp, ".plan", "seo-data")
        for sub in ("findings", "coverage", "crawl/test/raw"):
            os.makedirs(os.path.join(root, sub))
        with open(os.path.join(root, "crawl/test/raw/a.html"), "w", encoding="utf-8") as fh:
            fh.write('<head>\n<title>Stichting — Forerunner</title>\n<meta name="description" '
                     'content="" />\n<link rel="canonical"   href="https://www.forerunner.nl/anbi"/>\n'
                     '</head><body><p>Het werk is ‘mooi’.</p></body>')
        absolute = os.path.join(root, "crawl/test/raw/a.html")
        rows = [
            finding("TST-001", evidence=[
                {"file": "crawl/test/raw/a.html", "quote": '<link rel="canonical" href="https://www.forerunner.nl/anbi"/>'},
                {"file": "crawl/test/raw/a.html", "quote": "Het werk is 'mooi'."}]),                 # normalised
            finding("TST-002", area="seo", funnel_step="later", observed=None),                     # invalid
            finding("TST-003", cause_key="title-suffix@site:all", scope="site", evidence=[
                {"file": "crawl/test/raw/a.html", "quote": "<title>Stichting — Forerunner</title>"}]),
            finding("TST-004", cause_key="h1-missing@page:anbi", scope="page", evidence=[
                {"file": "crawl/test/raw/a.html", "quote": "<h1>BANKREKENING</h1>"}]),             # absent
            finding("TST-005", type="question", evidence=[], cause_key="new:donate-flow", scope="site",
                    url_count=None),
            finding("TST-006", cause_key="x@page:a", scope="page", evidence=[
                {"file": "crawl/test/raw/missing.html", "quote": "x"}]),                            # no file
            finding("TST-007", cause_key="y@page:a", scope="page", evidence=[
                {"file": absolute, "quote": "<title>Stichting"}]),                                  # absolute
            finding("TST-008", cause_key="z@page:a", scope="page", evidence=[
                {"file": "/etc/hosts", "quote": "localhost"}]),                                     # outside
            finding("TST-001", title="duplicate local id"),
            finding("TST-009", type="defect", evidence=[], cause_key="w@page:a", scope="page"),     # no evidence
        ]
        with open(os.path.join(root, "findings/TST.jsonl"), "w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")
            fh.write("{not json}\n\n")
        other = finding("OTH-001", observed='40 pages have content=""', url_count=40, audiences=["P2"],
                        evidence=[{"file": "seo-data/crawl/test/raw/a.html",
                                   "quote": '<meta name="description" content="" />'}])  # relative to ROOT
        with open(os.path.join(root, "findings/OTH.jsonl"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps(other) + "\n")
        with open(os.path.join(root, "coverage/TST.csv"), "w") as fh:
            fh.write("url,checked,finding ids\nu1,yes,\nu2,true,\nu3,1,\nu4,no,\n")

        for _ in range(2):   # the second run must give the same result
            out = subprocess.run([sys.executable, os.path.join(HERE, "merge.py"), "--root", root],
                                 capture_output=True, text=True)
            assert out.returncode == 0, out.stderr
        first = open(os.path.join(root, "findings.jsonl"), encoding="utf-8").read()
        fs = {(f["agent"], f["local_id"]): f for f in map(json.loads, first.splitlines())}
        assert [f["id"] for f in map(json.loads, first.splitlines())] == \
            ["F-%04d" % i for i in range(1, len(fs) + 1)], "ids"
        assert fs[("OTH", "OTH-001")]["id"] == "F-0001", "agent order"
        assert fs[("OTH", "OTH-001")]["quote_check"] == "all_found", "relative to ROOT parent"
        assert fs[("TST", "TST-001")]["quote_check"] == "all_found", "normalised quote"
        assert fs[("TST", "TST-003")]["quote_check"] == "all_found"
        assert fs[("TST", "TST-007")]["quote_check"] == "all_found", "absolute path under ROOT"
        assert fs[("TST", "TST-004")]["quote_check"] == "some_missing"
        assert fs[("TST", "TST-004")]["verification"] == {"by": "merge.py", "result": "quote_not_found"}
        assert fs[("TST", "TST-006")]["quote_check"] == "file_missing"
        assert fs[("TST", "TST-008")]["quote_check"] == "file_missing", "outside ROOT"
        assert fs[("TST", "TST-005")]["quote_check"] == "no_evidence", "question without evidence"
        assert ("TST", "TST-002") not in fs and ("TST", "TST-009") not in fs
        assert fs[("OTH", "OTH-001")]["conflict_with"] == [fs[("TST", "TST-001")]["id"]]
        report = open(os.path.join(root, "merge-report.md"), encoding="utf-8").read()
        for needle in ("area='seo' is not one of", "funnel_step='later'", "'observed' must be a non-empty string",
                       "already used on line", "invalid JSON", "needs at least one evidence item",
                       "quote not found", "path is outside", "file not found", "| TST | 11 | 7 | 4 |"):
            assert needle in report, needle
        assert "| 4 | 3 | 75% |" in report, "coverage"
        clusters = open(os.path.join(root, "clusters.md"), encoding="utf-8").read()
        assert "**CONFLICT**" in clusters and "## Proposed new keys" in clusters
        assert "### `new:donate-flow`" in clusters.split("## Proposed new keys")[1]
        assert "new:donate-flow" not in clusters.split("## Proposed new keys")[0]
        print("ALL OK")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
