#!/usr/bin/env python3
"""extract.py: one line per HTML page in crawl/NAME/pages.jsonl.

    python3 extract.py --snapshot NAME [--jobs 4]

Reads crawl/NAME/fetched.jsonl and the saved bodies in raw/. Never writes there.
Overwrites only crawl/NAME/pages.jsonl (written to a temp file, then renamed), so it is
safe to run again on a partial or a complete snapshot. Standard library only.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from html.parser import HTMLParser
from multiprocessing import Pool
from urllib.parse import urljoin, urlsplit

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common

REGION_TAGS = ("header", "nav", "footer", "main")
SKIP_TEXT_TAGS = ("script", "style", "noscript", "template", "svg", "head")
BLOCK_TAGS = {"p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "br", "section",
              "article", "aside", "tr", "td", "th", "table", "blockquote", "figure", "figcaption",
              "header", "footer", "nav", "main", "form", "dt", "dd", "pre", "hr", "details", "summary"}
EV_MAX = 400  # evidence quotes are cut to this many characters (a prefix stays an exact quote)


def cut(text):
    return text[:EV_MAX] if text else text


def is_empty(value):
    return value is None or (isinstance(value, str) and not value.strip()) \
        or (isinstance(value, (list, dict)) and len(value) == 0)


def walk_jsonld(node, path, types_out, empties_out):
    """Collect @type values and the properties whose value is empty (dotted paths)."""
    if isinstance(node, list):
        for item in node:
            walk_jsonld(item, path, types_out, empties_out)
    elif isinstance(node, dict):
        t = node.get("@type")
        label = path
        if t:
            ts = t if isinstance(t, list) else [t]
            types_out.extend(str(x) for x in ts)
            label = str(ts[0]) if not path else path
        for key, value in node.items():
            if key.startswith("@"):
                continue
            here = (label + "." + key) if label else key
            if is_empty(value):
                empties_out.append(here)
            else:
                walk_jsonld(value, here, types_out, empties_out)


class PageParser(HTMLParser):
    def __init__(self, page_url):
        super().__init__(convert_charrefs=True)
        self.page_url = page_url
        self.base = None
        # head
        self.title = None
        self.title_count = 0
        self.in_title = False
        self.title_parts = []
        self.meta = {}              # name or property -> list of (content, tag text)
        self.canonicals = []        # (href, tag)
        self.hreflang = []
        self.html_lang = None
        self.html_tag = None
        self.jsonld_raw = []
        self.in_jsonld = False
        self.jsonld_buf = []
        # state
        self.in_head = False
        self.skip = {t: 0 for t in SKIP_TEXT_TAGS}
        self.region = {t: 0 for t in REGION_TAGS}
        self.region_stack = []
        self.seen_main = False
        # text
        self.text_parts = []
        self.text_in_main = []     # text seen inside main
        self.text_outside = []     # body text outside header/nav/footer (used when no main)
        # headings
        self.headings = {"h1": [], "h2": []}
        self.h3_count = 0
        self.h_open = None         # (tag, parts)
        self.h1_tags = []
        self.h1_areas = []
        # images, iframes, links, forms
        self.img_total = 0
        self.img_alt_missing = 0
        self.img_alt_empty = 0
        self.img_no_alt_tags = []
        self.iframes = []
        self.links = []            # dicts, area may be "other" until the end
        self.a_open = None
        self.forms_total = 0
        self.forms = []
        self.fragment_only = 0
        self.other_schemes = {}

    # ----- helpers
    def area(self):
        if self.region["footer"]:
            return "footer"
        if self.region["main"]:
            return "content"
        if self.region["header"] or self.region["nav"]:
            return "nav"
        return "other"

    def resolve(self, href):
        base = self.base or self.page_url
        return urljoin(base, href.strip())

    def text_allowed(self):
        return not any(self.skip[t] for t in ("script", "style", "noscript", "template", "svg", "head"))

    # ----- parser events
    def block_break(self):
        """A block-level tag ends a word: add a space to the text lists."""
        self.text_in_main.append(" ")
        self.text_outside.append(" ")

    def handle_starttag(self, tag, attrs):
        if tag in BLOCK_TAGS:
            self.block_break()
        a = {k: (v if v is not None else "") for k, v in attrs}
        raw_tag = self.get_starttag_text() or ""
        if tag == "html":
            if self.html_tag is None:
                self.html_tag = raw_tag
                self.html_lang = a.get("lang") or a.get("xml:lang") or None
                if "lang" not in a and "xml:lang" not in a:
                    self.html_lang = None
        elif tag == "head":
            self.in_head = True
            self.skip["head"] += 1
        elif tag == "body":
            self.in_head = False
            self.skip["head"] = 0
        elif tag == "base":
            if a.get("href", "").strip() and self.base is None:
                self.base = urljoin(self.page_url, a["href"].strip())
        elif tag == "title":
            if self.in_head and not self.skip["svg"]:
                self.title_count += 1
                if self.title is None:
                    self.in_title = True
                    self.title_parts = []
        elif tag == "meta":
            key = (a.get("property") or a.get("name") or a.get("http-equiv") or "").lower()
            if key and "content" in a:
                self.meta.setdefault(key, []).append((a["content"], raw_tag))
            elif key == "description" or key == "robots":
                self.meta.setdefault(key, []).append(("", raw_tag))
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append((a.get("href", ""), raw_tag))
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang.append({"hreflang": a["hreflang"], "href": a.get("href", "")})
        elif tag == "script":
            self.skip["script"] += 1
            if "ld+json" in a.get("type", "").lower():
                self.in_jsonld = True
                self.jsonld_buf = []
        elif tag in ("style", "noscript", "template", "svg"):
            self.skip[tag] += 1
        elif tag in REGION_TAGS:
            self.region[tag] += 1
            self.region_stack.append(tag)
            if tag == "main":
                self.seen_main = True
        elif tag in ("h1", "h2", "h3"):
            self.close_heading()
            if tag == "h3":
                self.h3_count += 1
            self.h_open = (tag, [])
            if tag == "h1":
                self.h1_tags.append(cut(raw_tag))
                self.h1_areas.append(self.area())
        elif tag == "img":
            if not self.skip["noscript"] and not self.skip["svg"]:
                self.img_total += 1
                alt = a.get("alt")
                if alt is None:
                    self.img_alt_missing += 1
                    flag = True
                elif not alt.strip():
                    self.img_alt_empty += 1
                    flag = True
                else:
                    flag = False
                if flag and len(self.img_no_alt_tags) < 3:
                    self.img_no_alt_tags.append(cut(raw_tag))
                if self.a_open is not None and alt and alt.strip():
                    self.a_open["img_alt"] = alt.strip()
                elif self.a_open is not None:
                    self.a_open["has_img"] = True
        elif tag == "iframe":
            src = a.get("src") or a.get("data-src") or ""
            if src.strip():
                url = self.resolve(src)
                parts = urlsplit(url)
                self.iframes.append({"src": url, "host": (parts.hostname or "").lower(),
                                     "path": parts.path, "area": self.area()})
        elif tag == "form":
            self.forms_total += 1
            action = a.get("action", "")
            cls = a.get("class", "")
            blob = (action + " " + cls + " " + a.get("data-form-type", "") + " " + a.get("id", "")).lower()
            if "newsletter" in blob or "list-manage" in blob or "mailchimp" in blob:
                self.forms.append({"action": action, "class": cls[:120], "area": self.area(),
                                   "tag": cut(raw_tag)})
        elif tag in ("a", "area"):
            if tag == "a":
                self.close_anchor()
            href = a.get("href")
            if href is not None and href.strip():
                entry = {"href": href.strip(), "rel": a.get("rel", ""), "area": self.area(),
                         "tag": cut(raw_tag), "parts": [], "img_alt": "", "has_img": False}
                if tag == "area":
                    entry["img_alt"] = a.get("alt", "").strip()
                    self.finish_link(entry)
                else:
                    self.a_open = entry

    def handle_startendtag(self, tag, attrs):
        # <x/> carries no end tag; only void-like tags matter here
        self.handle_starttag(tag, attrs)
        if tag in ("a", "h1", "h2", "h3", "script", "style", "noscript", "template", "svg",
                   "header", "nav", "footer", "main", "title", "head"):
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in BLOCK_TAGS:
            self.block_break()
        if tag == "head":
            self.in_head = False
            self.skip["head"] = max(0, self.skip["head"] - 1)
        elif tag == "title":
            if self.in_title:
                self.title = "".join(self.title_parts)
                self.in_title = False
        elif tag == "script":
            if self.in_jsonld:
                self.jsonld_raw.append("".join(self.jsonld_buf))
                self.in_jsonld = False
            self.skip["script"] = max(0, self.skip["script"] - 1)
        elif tag in ("style", "noscript", "template", "svg"):
            self.skip[tag] = max(0, self.skip[tag] - 1)
        elif tag in REGION_TAGS:
            if tag in self.region_stack:
                # pop the innermost entry of this tag
                for i in range(len(self.region_stack) - 1, -1, -1):
                    if self.region_stack[i] == tag:
                        del self.region_stack[i]
                        break
                self.region[tag] = max(0, self.region[tag] - 1)
        elif tag in ("h1", "h2", "h3"):
            if self.h_open and self.h_open[0] == tag:
                self.close_heading()
        elif tag == "a":
            self.close_anchor()

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if self.in_jsonld:
            self.jsonld_buf.append(data)
            return
        if self.h_open is not None and not self.skip["script"] and not self.skip["style"]:
            self.h_open[1].append(data)
        if self.a_open is not None:
            self.a_open["parts"].append(data)
        if not self.text_allowed():
            return
        if self.region["main"] and not self.region["footer"]:
            self.text_in_main.append(data)
        if not (self.region["header"] or self.region["nav"] or self.region["footer"]):
            self.text_outside.append(data)

    # ----- closers
    def close_heading(self):
        if self.h_open is None:
            return
        tag, parts = self.h_open
        self.h_open = None
        if tag in self.headings:
            self.headings[tag].append(re.sub(r"\s+", " ", "".join(parts)).strip())

    def close_anchor(self):
        if self.a_open is None:
            return
        entry, self.a_open = self.a_open, None
        self.finish_link(entry)

    def finish_link(self, entry):
        text = re.sub(r"\s+", " ", "".join(entry["parts"])).strip()
        if not text and entry["img_alt"]:
            text = "[img] " + entry["img_alt"]
        elif not text and entry["has_img"]:
            text = "[img]"
        entry["anchor"] = text[:200]
        del entry["parts"], entry["img_alt"], entry["has_img"]
        self.links.append(entry)

    def close(self):
        super().close()
        self.close_heading()
        self.close_anchor()


def fix_area(area, no_main):
    """Outside main and footer is site chrome (nav), for example the floating cart. A page
    without <main> has no content area to tell apart, so the rest counts as content."""
    if area == "other":
        return "content" if no_main else "nav"
    return area


def decode(body, content_type):
    m = re.search(r"charset=([\w-]+)", content_type or "", re.I)
    for enc in ([m.group(1)] if m else []) + ["utf-8"]:
        try:
            return body.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return body.decode("utf-8", errors="replace")


def first_meta(meta, key):
    values = meta.get(key)
    return values[0] if values else (None, None)


def build_row(snap, rec):
    """Parse the raw body of one fetched record and return the pages.jsonl row."""
    final_url = rec.get("final_url") or rec["url"]
    hops = rec.get("hops") or []
    row = {"url": rec["url"], "final_url": final_url,
           "status": common.own_status(rec), "final_status": rec.get("status"),
           "redirect_hops": max(0, len(hops) - 1),
           "redirect_chain": [{"url": h.get("url"), "status": h.get("status"),
                               "location": h.get("location")} for h in hops],
           "is_redirect_source": len(hops) > 1,
           "via": rec.get("via"), "content_type": rec.get("content_type"),
           "bytes": rec.get("bytes"), "sha256": rec.get("sha256"),
           "raw_file": rec.get("file"), "fetched_line": rec.get("line"),
           "found_on": rec.get("found_on"), "depth_crawl": rec.get("depth"),
           "truncated": bool(rec.get("truncated"))}
    full = os.path.join(snap, rec["file"])
    if not os.path.exists(full):
        row["error"] = "raw file missing"
        return row
    with open(full, "rb") as fh:
        body = fh.read()
    row["bytes_on_disk"] = len(body)
    text = decode(body, rec.get("content_type"))
    p = PageParser(final_url)
    try:
        p.feed(text)
        p.close()
    except Exception as exc:  # parser trouble on broken HTML: keep what we have
        row["parse_error"] = "%s: %s" % (type(exc).__name__, exc)
    no_main = not p.seen_main

    title = p.title
    row["title"] = re.sub(r"\s+", " ", title).strip() if title is not None else None
    row["title_count"] = p.title_count
    desc, desc_tag = first_meta(p.meta, "description")
    row["meta_description"] = desc.strip() if desc is not None else None
    row["meta_description_count"] = len(p.meta.get("description", []))
    row["canonical"] = p.canonicals[0][0].strip() if p.canonicals else None
    row["canonical_count"] = len(p.canonicals)
    robots = [c for c, _ in p.meta.get("robots", [])]
    row["meta_robots"] = ", ".join(x.strip() for x in robots) if robots else None
    googlebot = [c for c, _ in p.meta.get("googlebot", [])]
    row["meta_googlebot"] = ", ".join(x.strip() for x in googlebot) if googlebot else None
    # the crawl keeps only content-type, not the response headers
    row["x_robots_tag"] = None
    row["x_robots_tag_source"] = "not captured by crawl.py (fetched.jsonl has no headers)"
    row["html_lang"] = p.html_lang.strip() if p.html_lang else None
    row["hreflang"] = p.hreflang
    og = {}
    for key in ("title", "description", "image", "url"):
        value, _ = first_meta(p.meta, "og:" + key)
        og[key] = value.strip() if value is not None else None
    og["image_count"] = len(p.meta.get("og:image", []))
    row["og"] = og

    blocks = []
    for i, raw in enumerate(p.jsonld_raw):
        block = {"block": i, "types": [], "empty_properties": [], "error": None,
                 "chars": len(raw)}
        try:
            data = json.loads(raw, strict=False)
            walk_jsonld(data, "", block["types"], block["empty_properties"])
        except ValueError as exc:
            block["error"] = str(exc)[:200]
        blocks.append(block)
    row["jsonld"] = blocks

    row["h1"] = p.headings["h1"]
    row["h1_areas"] = [fix_area(x, no_main) for x in p.h1_areas]
    row["h2"] = p.headings["h2"]
    row["h3_count"] = p.h3_count

    # main text: inside <main>; without <main>, the body outside header, nav and footer
    parts = p.text_in_main if not no_main else p.text_outside
    main_text = re.sub(r"\s+", " ", "".join(parts)).strip()
    row["main_text_source"] = "main" if not no_main else "body-without-nav-footer"
    row["words"] = len(main_text.split())
    row["text_chars"] = len(main_text)
    row["text_hash"] = hashlib.sha256(main_text.encode("utf-8")).hexdigest()

    row["images"] = {"count": p.img_total, "no_alt": p.img_alt_missing + p.img_alt_empty,
                     "alt_missing": p.img_alt_missing, "alt_empty": p.img_alt_empty}
    row["iframes"] = [dict(f, area=fix_area(f["area"], no_main)) for f in p.iframes]

    links = {"internal": [], "info": [], "external": []}
    external_hosts = {}
    donate, newsletter_links = [], []
    for ln in p.links:
        href = ln["href"]
        area = fix_area(ln["area"], no_main)
        if href.startswith("#"):
            p.fragment_only += 1
            continue
        url = p.resolve(href)
        scheme = urlsplit(url).scheme.lower()
        if scheme not in ("http", "https"):
            p.other_schemes[scheme] = p.other_schemes.get(scheme, 0) + 1
            continue
        host = (urlsplit(url).hostname or "").lower()
        kind = common.host_kind(host)
        item = {"target": common.norm_url(url), "href": href, "anchor": ln["anchor"],
                "rel": ln["rel"], "area": area}
        if kind == "info":
            item["tag"] = ln["tag"]
        links[kind].append(item)
        if kind == "external":
            external_hosts[host] = external_hosts.get(host, 0) + 1
        if common.is_donate_host(host):
            donate.append({"kind": "link", "url": url, "host": host,
                           "project_code": common.project_code(url), "area": area})
        if common.is_newsletter_url(url):
            newsletter_links.append({"url": url, "anchor": ln["anchor"], "area": area})
    for f in row["iframes"]:
        if common.is_donate_host(f["host"]):
            donate.append({"kind": "iframe", "url": f["src"], "host": f["host"],
                           "project_code": common.project_code(f["src"]), "area": f["area"]})
        if common.is_newsletter_url(f["src"]):
            newsletter_links.append({"url": f["src"], "anchor": "[iframe]", "area": f["area"]})
    row["links"] = links
    row["link_counts"] = {"internal": len(links["internal"]), "info": len(links["info"]),
                          "external": len(links["external"]), "fragment_only": p.fragment_only,
                          "other_schemes": p.other_schemes}
    row["external_hosts"] = dict(sorted(external_hosts.items(), key=lambda kv: (-kv[1], kv[0])))
    row["donate"] = donate
    row["newsletter"] = {"links": newsletter_links, "forms": [dict(f, area=fix_area(f["area"], no_main)) for f in p.forms], "forms_total": p.forms_total}

    ev = {"html": cut(p.html_tag), "meta_description": cut(desc_tag),
          "canonical": cut(p.canonicals[0][1]) if p.canonicals else None,
          "og_image": cut(first_meta(p.meta, "og:image")[1]),
          "meta_robots": cut(first_meta(p.meta, "robots")[1]),
          "h1": p.h1_tags[:3], "img_no_alt": p.img_no_alt_tags}
    row["evidence"] = ev
    return row


def _work(args):
    snap, rec = args
    try:
        return build_row(snap, rec)
    except Exception as exc:  # one bad page must not stop the run
        return {"url": rec.get("url"), "final_url": rec.get("final_url"),
                "status": common.own_status(rec), "raw_file": rec.get("file"),
                "fetched_line": rec.get("line"), "error": "%s: %s" % (type(exc).__name__, exc)}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write crawl/NAME/pages.jsonl, one line per HTML page.")
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--jobs", type=int, default=4, help="parallel workers (default 4)")
    args = ap.parse_args(argv)
    snap = common.snapshot_dir(args.snapshot)
    records = [r for r in common.read_fetched(snap) if common.is_html_record(r)]
    work = [(snap, r) for r in records]
    if args.jobs > 1 and len(work) > 8:
        with Pool(args.jobs) as pool:
            rows = list(pool.imap(_work, work, chunksize=4))
    else:
        rows = [_work(w) for w in work]
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    common.write_atomic(os.path.join(snap, "pages.jsonl"), text)
    errors = sum(1 for r in rows if r.get("error") or r.get("parse_error"))
    print("%d HTML pages -> %s (%d with an error) | crawl: %s"
          % (len(rows), os.path.join(snap, "pages.jsonl"), errors, common.crawl_state(snap)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
