#!/usr/bin/env python3
"""detect.py: mechanical findings in crawl/NAME/detected.jsonl and detected-summary.md.

    python3 detect.py --snapshot NAME

Needs pages.jsonl (run extract.py first). Overwrites only detected.jsonl and
detected-summary.md. Standard library only. No judgement and no priority: a line says
that a rule matched, what was observed, in which file, and quotes the evidence.

Line format (JSON): rule, url, class, observed, evidence_file (relative to $FR_SEO_DATA),
evidence_line (for fetched.jsonl), quote (exact text from the evidence file, or null for
an absence), quote_kind ("exact" or "absence"), context (for example "noindex-meta").
Content rules apply to pages that answered 200 themselves (no redirect). A redirect
source and a non-200 page get only the rules about redirects and the sitemap.
"""
import argparse
import collections
import json
import os
import re
import sys
from urllib.parse import urlsplit

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import census
import common

RULES = [
    ("meta_description_empty", "meta description missing or empty"),
    ("h1_missing", "no h1 in the page"),
    ("h1_multiple", "more than one h1 in the page"),
    ("title_missing_or_suffix_only", "title missing, empty, or equal to the site-wide suffix only"),
    ("redirect_302", "a redirect hop answered 302"),
    ("info_link_in_content", "link to forerunner.info in the content area (one line per target)"),
    ("canonical_not_www_or_not_self", "canonical is not on www.forerunner.nl or is not the page itself"),
    ("canonical_missing", "no canonical tag (extra rule, to keep a missing tag visible)"),
    ("not_in_sitemap", "page answers 200 and its path is not in the sitemap"),
    ("in_sitemap_not_200", "sitemap path answered something other than 200 (status of the www URL)"),
    ("image_without_alt", "page has images with a missing or empty alt (one line per page)"),
    ("jsonld_property_empty", "JSON-LD property with an empty value (one line per block and property)"),
    ("og_image_missing_or_http", "og:image missing, empty, or starting with http://"),
    ("html_lang_missing", "no lang attribute on <html>"),
    ("page_over_2000000_bytes", "HTML page larger than 2,000,000 bytes"),
    ("sitemap_host_not_www", "extra: sitemap <loc> is not on www.forerunner.nl"),
    ("jsonld_parse_error", "extra: a JSON-LD block that is not valid JSON"),
]
RULE_NAMES = [r for r, _ in RULES]
LD_RE = re.compile(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", re.S | re.I)
TITLE_RE = re.compile(r"<title[^>]*>.*?</title>", re.S | re.I)


def derive_suffix(pages):
    """The site-wide title suffix: the most common part after the last dash separator."""
    counts, with_sep = collections.Counter(), 0
    for p in pages:
        title = (p.get("title") or "").strip()
        m = re.search(r"\s[—–|\-]\s([^—–|]+)$", title)
        if m:
            with_sep += 1
            counts[m.group(1).strip()] += 1
    if counts:
        suffix, n = counts.most_common(1)[0]
        if n >= 3 and n >= 0.2 * len(pages):
            return suffix
    return "Forerunner"


class Detector:
    def __init__(self, snap):
        self.snap = snap
        self.name = os.path.basename(snap)
        self.records = common.read_fetched(snap)
        self.pages = [p for p in common.read_pages(snap) if not p.get("error")]
        self.sitemap = common.load_sitemap(snap, self.records)
        self.findings = []
        self._raw_cache = {}
        urls = [p["url"] for p in self.pages] + [common.BASE + k for k in self.sitemap["paths"]]
        self.classes = census.classify_all(set(urls))
        self.suffix = derive_suffix([p for p in self.pages if p.get("status") == 200])
        self.by_key = {}
        for rec in self.records:   # prefer the https record of a path
            if common.host_kind(urlsplit(rec["url"]).hostname) not in ("internal", "info"):
                continue
            key = common.path_key(rec["url"])
            if key not in self.by_key or (rec["url"].startswith("https://www.") and
                                          not self.by_key[key]["url"].startswith("https://www.")):
                self.by_key[key] = rec

    # ---- helpers
    def raw(self, rel):
        if rel not in self._raw_cache:
            if len(self._raw_cache) > 3:
                self._raw_cache.clear()
            self._raw_cache[rel] = common.read_text(os.path.join(self.snap, rel))
        return self._raw_cache[rel]

    def cls(self, url):
        return self.classes.get(url, census.classify_all([url])[url])[0]

    def add(self, rule, url, observed, evidence, quote, line=None, context=""):
        self.findings.append({
            "rule": rule, "url": url, "class": self.cls(url), "observed": observed,
            "evidence_file": common.rel_evidence(self.snap, evidence),
            "evidence_line": line, "quote": quote,
            "quote_kind": "exact" if quote else "absence", "context": context})

    # ---- rules
    def page_rules(self, p):
        url, raw = p["url"], p["raw_file"]
        ev = p.get("evidence") or {}
        ctx = "noindex-meta" if "noindex" in ((p.get("meta_robots") or "") + (p.get("meta_googlebot") or "")).lower() else ""
        add = lambda rule, observed, quote, evidence=raw, line=None: self.add(
            rule, url, observed, evidence, quote, line, ctx)

        desc = p.get("meta_description")
        if desc is None:
            add("meta_description_empty", "missing", None)
        elif not desc.strip():
            add("meta_description_empty", "empty", ev.get("meta_description"))

        n1 = len(p.get("h1") or [])
        if n1 == 0:
            add("h1_missing", "0 h1", None)
        elif n1 > 1:
            texts = " | ".join(t[:60] for t in p["h1"][:3])
            tags = ev.get("h1") or []
            add("h1_multiple", "%d h1: %s%s" % (n1, texts, " | ..." if n1 > 3 else ""),
                tags[1] if len(tags) > 1 else None)

        title = p.get("title")
        if title is None or not title.strip():
            quote = None
            m = TITLE_RE.search(self.raw(raw)) if title is not None else None
            if m:
                quote = m.group(0)[:400]
            add("title_missing_or_suffix_only", "missing" if title is None else "empty", quote)
        else:
            core = re.sub(r"^[\s—–|\-]+|[\s—–|\-]+$", "", title)
            if core.lower() == self.suffix.lower() or not core:
                m = TITLE_RE.search(self.raw(raw))
                add("title_missing_or_suffix_only", "title is only the suffix: " + title,
                    m.group(0)[:400] if m else None)

        seen = set()
        for ln in p["links"]["info"]:
            if ln["area"] == "content" and ln["target"] not in seen:
                seen.add(ln["target"])
                add("info_link_in_content", ln["href"], ln.get("tag"))

        issue = common.canonical_issue(p.get("canonical"), p["final_url"])
        if issue == "missing":
            add("canonical_missing", "no canonical tag", None)
        elif issue:
            add("canonical_not_www_or_not_self", "%s: %s" % (issue, p.get("canonical")),
                ev.get("canonical"))

        if self.sitemap["paths"] and common.path_key(p["final_url"]) not in self.sitemap["paths"]:
            add("not_in_sitemap", "path %s is not in the sitemap" % common.path_key(p["final_url"]),
                None, evidence=self.sitemap["files"][0])

        img = p.get("images") or {}
        if img.get("no_alt"):
            tags = ev.get("img_no_alt") or []
            add("image_without_alt", "%d of %d images without alt (missing %d, empty %d)" % (
                img["no_alt"], img["count"], img["alt_missing"], img["alt_empty"]),
                tags[0] if tags else None)

        for block in p.get("jsonld") or []:
            if block.get("error"):
                add("jsonld_parse_error", "block %d: %s" % (block["block"], block["error"]), None)
            for prop in block.get("empty_properties") or []:
                add("jsonld_property_empty", prop, self.jsonld_quote(raw, block["block"], prop))

        og = (p.get("og") or {}).get("image")
        if og is None:
            add("og_image_missing_or_http", "missing", None)
        elif not og.strip():
            add("og_image_missing_or_http", "empty", ev.get("og_image"))
        elif og.strip().lower().startswith("http://"):
            add("og_image_missing_or_http", "http: " + og, ev.get("og_image"))

        if not p.get("html_lang"):
            add("html_lang_missing", "no lang attribute", ev.get("html"))

        if isinstance(p.get("bytes"), int) and p["bytes"] > 2000000:
            line_no = p.get("fetched_line")
            add("page_over_2000000_bytes", "%d bytes" % p["bytes"], '"bytes": %d' % p["bytes"],
                evidence="fetched.jsonl", line=line_no)

    def jsonld_quote(self, raw, block_no, prop):
        blocks = LD_RE.findall(self.raw(raw))
        if block_no >= len(blocks):
            return None
        key = prop.rsplit(".", 1)[-1]
        m = re.search(r'"%s"\s*:\s*(?:""|null|\[\s*\]|\{\s*\})' % re.escape(key), blocks[block_no])
        return m.group(0) if m else None

    def redirect_rules(self):
        for rec in self.records:
            if rec.get("via"):
                continue
            for hop in rec.get("hops") or []:
                if hop.get("status") == 302:
                    quote = json.dumps(hop, ensure_ascii=False)
                    self.add("redirect_302", rec["url"], "302 -> %s" % hop.get("location"),
                             "fetched.jsonl", quote, rec["line"])
                    break

    def sitemap_rules(self):
        for key, info in self.sitemap["paths"].items():
            url = common.BASE + key
            if info["host"] not in common.INTERNAL_HOSTS[:1]:
                self.add("sitemap_host_not_www", url, "host " + info["host"], info["file"], info["quote"])
            rec = self.by_key.get(key)
            if rec is None:
                continue
            status = common.own_status(rec)
            if status != 200:
                self.add("in_sitemap_not_200", url, "status %s%s" % (
                    status, (" -> " + rec["final_url"]) if rec.get("final_url") != rec["url"] else ""),
                    info["file"], info["quote"])

    def run(self):
        for p in self.pages:
            if p.get("is_redirect_source") or p.get("status") != 200:
                continue
            self.page_rules(p)
        self.redirect_rules()
        self.sitemap_rules()
        order = {r: i for i, r in enumerate(RULE_NAMES)}
        self.findings.sort(key=lambda f: (order[f["rule"]], f["url"], f["observed"]))

    def verify_quotes(self):
        """Every exact quote must be a substring of its evidence file (or fetched.jsonl line)."""
        ok = bad = 0
        bad_rows = []
        by_file = collections.defaultdict(list)
        for f in self.findings:
            if f["quote"]:
                by_file[f["evidence_file"]].append(f)
        for rel, items in by_file.items():
            path = os.path.join(common.SCAN, rel)
            if rel.endswith("fetched.jsonl"):
                with open(path, encoding="utf-8") as fh:
                    lines = fh.read().split("\n")
                for f in items:
                    text = lines[f["evidence_line"] - 1] if f["evidence_line"] else ""
                    if f["quote"] in text:
                        ok += 1
                    else:
                        bad += 1
                        bad_rows.append(f)
            else:
                text = common.read_text(path)
                for f in items:
                    if f["quote"] in text:
                        ok += 1
                    else:
                        bad += 1
                        bad_rows.append(f)
        return ok, bad, bad_rows


def summary(det, quote_check):
    f = det.findings
    L = ["# Mechanical findings of snapshot " + det.name, "",
         "Crawl: " + common.crawl_state(det.snap), "",
         "Findings: %d, in detected.jsonl. No judgement and no priority: a rule matched or it did "
         "not. Content rules apply to the %d pages that answered 200 themselves." % (
             len(f), sum(1 for p in det.pages if not p.get("is_redirect_source") and p.get("status") == 200)),
         "Title suffix used by the title rule (the most common part after the last dash): `%s`." % det.suffix,
         "Sitemap: %s; %d paths." % (", ".join(det.sitemap["files"]) or "NOT FOUND, so the two sitemap rules "
                                     "did not run", len(det.sitemap["paths"])),
         "Quote check: %d of %d exact quotes are a substring of the evidence file; %d are not." % (
             quote_check[0], quote_check[0] + quote_check[1], quote_check[1]),
         "Class comes from census.py (URL rules). The response headers are not in the snapshot, so "
         "no rule looks at `X-Robots-Tag`.", "",
         "## Count per rule", ""]
    per_rule = collections.Counter(x["rule"] for x in f)
    pages = len({x["url"] for x in f})
    L.append(census.table(["rule", "findings", "distinct URLs", "meaning"],
                          [[r, per_rule[r], len({x["url"] for x in f if x["rule"] == r}), d]
                           for r, d in RULES]))
    L.append("")
    L.append("Distinct URLs with at least one finding: %d." % pages)
    L.append("")
    L.append("## Per rule and class, with 3 sample URLs")
    for rule, desc in RULES:
        items = [x for x in f if x["rule"] == rule]
        L += ["", "### %s (%d)" % (rule, len(items)), "", desc, ""]
        if not items:
            L.append("none")
            continue
        by_cls = collections.defaultdict(list)
        for x in items:
            by_cls[x["class"]].append(x)
        rows = []
        for cls in census.CLASSES:
            if cls in by_cls:
                urls = []
                for x in by_cls[cls]:
                    if x["url"] not in urls:
                        urls.append(x["url"])
                    if len(urls) == 3:
                        break
                rows.append([cls, len(by_cls[cls]), "<br>".join(urls)])
        L.append(census.table(["class", "findings", "sample URLs (3)"], rows))
    L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write detected.jsonl and detected-summary.md.")
    ap.add_argument("--snapshot", required=True)
    args = ap.parse_args(argv)
    snap = common.snapshot_dir(args.snapshot)
    det = Detector(snap)
    det.run()
    quote_check = det.verify_quotes()[:2]
    common.write_atomic(os.path.join(snap, "detected.jsonl"),
                        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in det.findings))
    common.write_atomic(os.path.join(snap, "detected-summary.md"), summary(det, quote_check))
    print("%d findings -> detected.jsonl; quotes exact %d of %d | crawl: %s" % (
        len(det.findings), quote_check[0], sum(quote_check), common.crawl_state(snap)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
