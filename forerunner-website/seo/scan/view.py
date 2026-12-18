#!/usr/bin/env python3
"""view.py: query a snapshot without reading pages.jsonl whole (standard library only).

Joins crawl/NAME/pages.jsonl with inventory.csv (class, in_sitemap, indexable, ...) and, when
link-pages.csv exists, link data (inlinks, click depth). Read only: it never writes anything.
Output is small on purpose: at most --limit rows (default 60), values cut at 160 characters.
The last line is always "rows: shown N of M".

Examples:
  view.py --snapshot NAME --classes
  view.py --snapshot NAME --class post --fields url,title,words --where "words < 300" --sort words
  view.py --snapshot NAME --count-by class
  view.py --snapshot NAME --url https://www.forerunner.nl/anbi
"""
import argparse
import csv
import json
import os
import sys
from collections import Counter

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common

INV_KEEP = ("class", "in_sitemap", "indexable", "why_not", "structure", "random_slug",
            "canonical_issue", "canonical_self")
LINK_MAP = (  # link-pages.csv column -> field name
    ("inlink_sources", "inlinks"), ("inlinks_content", "inlinks_content"),
    ("inlinks_nav", "inlinks_nav"), ("inlinks_footer", "inlinks_footer"),
    ("depth", "click_depth"), ("depth_content_only", "click_depth_content_only"),
    ("depth_with_info_links", "click_depth_with_info_links"),
    ("outlinks_internal", "outlinks_internal"), ("outlinks_info", "outlinks_info"),
    ("outlinks_external", "outlinks_external"))
DERIVED = ("h1_count", "h2_count", "title_len", "meta_description_len", "internal_links",
           "info_links", "external_links", "donate_count", "raw_path")
OPS = ("==", "!=", "<=", ">=", "<", ">", "contains", "empty", "notempty")
EMPTY = (None, "", [], {})


# ---------------------------------------------------------------- loading

def read_csv(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def to_int(text):
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def build_rows(snap, all_urls):
    """Return (rows, notes). One dict per page; with all_urls one per inventory row."""
    notes = []
    pages = common.read_jsonl(os.path.join(snap, "pages.jsonl"))
    if not pages:
        sys.exit("no pages in %s/pages.jsonl: run extract.py first" % snap)
    inv = read_csv(os.path.join(snap, "inventory.csv"))
    inv_by = {r["url"]: r for r in inv or []}
    if inv is None:
        notes.append("note: inventory.csv missing (run census.py): class, in_sitemap, indexable are empty")
    lp = read_csv(os.path.join(snap, "link-pages.csv"))
    lp_by = {r["url"]: r for r in lp or []}
    if lp is None:
        notes.append("note: link-pages.csv missing (run links.py): inlinks and click_depth are empty")
    page_by = {p["url"]: p for p in pages}
    missing = [u for u in page_by if inv is not None and u not in inv_by]
    if missing:
        notes.append("note: %d page(s) have no inventory row (stale inventory.csv?), for example %s"
                     % (len(missing), missing[0]))
    rows = []
    for url in ([r["url"] for r in inv] if (all_urls and inv) else list(page_by)):
        row = dict(page_by.get(url) or {})
        irow = inv_by.get(url)
        if not row:
            row["url"] = url
            if irow:
                row["status"] = to_int(irow.get("status"))
                row["final_url"] = irow.get("final_url") or None
        row["in_pages"] = url in page_by
        for key in INV_KEEP:
            row[key] = irow.get(key) if irow else None
        row["inv_source"] = irow.get("source") if irow else None
        lrow = lp_by.get(url)
        for src, name in LINK_MAP:
            row[name] = to_int(lrow.get(src)) if lrow else None
        add_derived(row, snap)
        rows.append(row)
    return rows, notes


def add_derived(row, snap):
    h1, h2 = row.get("h1"), row.get("h2")
    row["h1_count"] = len(h1) if isinstance(h1, list) else None
    row["h2_count"] = len(h2) if isinstance(h2, list) else None
    t, d = row.get("title"), row.get("meta_description")
    row["title_len"] = len(t) if isinstance(t, str) else None
    row["meta_description_len"] = len(d) if isinstance(d, str) else None
    counts = row.get("link_counts") if isinstance(row.get("link_counts"), dict) else None
    links = row.get("links") if isinstance(row.get("links"), dict) else None
    for key, name in (("internal", "internal_links"), ("info", "info_links"),
                      ("external", "external_links")):
        val = None
        if links is not None and isinstance(links.get(key), list):
            val = len(links[key])
        row[name] = val
    row["donate_count"] = len(row["donate"]) if isinstance(row.get("donate"), list) else None
    rf = row.get("raw_file")
    row["raw_path"] = os.path.join(snap, rf) if rf else None


# ---------------------------------------------------------------- field access

def get(row, field):
    """Field value; a dotted path (og.title, images.no_alt) goes into nested objects."""
    if field in row:
        return row[field]
    cur = row
    for part in field.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def is_empty(v):
    return v in EMPTY if not isinstance(v, (int, float, bool)) else False


def num(text):
    try:
        return float(text)
    except ValueError:
        return None


def parse_where(spec):
    """"field op value" (or "field<value" without spaces) -> (field, op, value)."""
    usage = 'bad --where %r: use "field op value" (ops: %s)' % (spec, " ".join(OPS))
    first = spec.strip().split(None, 1)
    if not first:
        sys.exit(usage)
    for op in ("<=", ">=", "==", "!=", "<", ">"):
        if op in first[0] and not first[0].startswith(op):
            f2, _, v2 = spec.strip().partition(op)
            return f2.strip(), op, v2.strip()
    if len(first) < 2:
        sys.exit(usage)
    field, rest = first[0], first[1].strip()
    if rest in ("empty", "notempty"):
        return field, rest, ""
    for op in ("<=", ">=", "==", "!=", "<", ">"):
        if rest.startswith(op):
            return field, op, rest[len(op):].strip()
    if rest.startswith("contains "):
        return field, "contains", rest[9:].strip()
    sys.exit(usage)


def match(row, cond):
    field, op, value = cond
    v = get(row, field)
    if op == "empty":
        return is_empty(v)
    if op == "notempty":
        return not is_empty(v)
    if op == "contains":
        needle = value.lower()
        if isinstance(v, list):
            return any(needle in as_text(x).lower() for x in v)
        return v is not None and needle in as_text(v).lower()
    if value.lower() in ("null", "none") and op in ("==", "!="):
        return (v is None) == (op == "==")
    if isinstance(v, (list, dict)):
        v = len(v)  # lists and objects compare by length
    if v is None:
        return op == "!="
    if isinstance(v, bool):
        return (str(v).lower() == value.lower()) == (op == "==") if op in ("==", "!=") else False
    n = num(value)
    if isinstance(v, (int, float)):
        if n is None:
            return op == "!="
        a, b = float(v), n
    else:
        s = str(v)
        sn = num(s) if n is not None else None
        if sn is not None:
            a, b = sn, n  # a numeric string (inventory columns) against a number
        else:
            a, b = s, value
    return {"==": a == b, "!=": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]


def as_text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    return str(v)


def cut(text, full, width=160):
    return text if full or len(text) <= width else text[:width - 3] + "..."


def cell(v, full):
    return cut(as_text(v).replace("\t", " ").replace("\r", " ").replace("\n", " "), full)


def sort_key(row, field):
    """Numbers before text, empty values last."""
    v = get(row, field)
    if isinstance(v, (list, dict)):
        v = len(v)
    if v is None:
        return (2, 0, "")
    if isinstance(v, bool):
        v = int(v)
    if isinstance(v, (int, float)):
        return (0, v, "")
    return (1, 0, str(v))


# ---------------------------------------------------------------- output

def emit_table(header, body, fmt):
    if fmt == "md":
        print("| " + " | ".join(header) + " |")
        print("| " + " | ".join("---" for _ in header) + " |")
        for r in body:
            print("| " + " | ".join(c.replace("|", "\\|") for c in r) + " |")
    else:
        print("\t".join(header))
        for r in body:
            print("\t".join(r))


def do_classes(rows, snap, fmt):
    inv = read_csv(os.path.join(snap, "inventory.csv")) or []
    in_pages = Counter(r.get("class") or "(none)" for r in rows if r.get("in_pages"))
    in_inv = Counter(r.get("class") or "(none)" for r in inv)
    names = sorted(set(in_pages) | set(in_inv), key=lambda k: (-in_inv.get(k, 0), -in_pages.get(k, 0), k))
    body = [[n, str(in_pages.get(n, 0)), str(in_inv.get(n, 0))] for n in names]
    emit_table(["class", "pages", "inventory"], body, fmt)
    print("rows: shown %d of %d" % (len(body), len(body)))


def do_list_fields(rows):
    names, example = [], {}

    def see(name, val):
        if name not in example:
            names.append(name)
            example[name] = ""
        if example[name] == "" and not is_empty(val):
            example[name] = val

    sub = {}
    for r in rows:
        for k, v in r.items():
            see(k, v)
            if isinstance(v, dict) and len(v) <= 20 and k not in ("evidence", "external_hosts"):
                for k2, v2 in v.items():
                    sub.setdefault(k + "." + k2, v2)
                    if is_empty(sub[k + "." + k2]) and not is_empty(v2):
                        sub[k + "." + k2] = v2
    for k, v in sub.items():
        see(k, v)
    names.sort()
    print("field\texample")
    for n in names:
        tag = "  (derived)" if n in DERIVED or n in ("in_pages", "inv_source") else ""
        print("%s%s\t%s" % (n, tag, cell(example[n], False)[:80]))
    print("rows: shown %d of %d" % (len(names), len(names)))


def do_url(rows, url, fields, snap):
    row = next((r for r in rows if r["url"] == url), None)
    if row is None:
        near = [r["url"] for r in rows if url.rstrip("/").split("/")[-1] and
                url.rstrip("/").split("/")[-1] in r["url"]][:5]
        sys.stderr.write("no page with url %s in pages.jsonl (an exact match is needed)\n" % url)
        if near:
            sys.stderr.write("similar: " + " ".join(near) + "\n")
        print("rows: shown 0 of 0")
        sys.exit(1)
    out = dict(row) if not fields else {f: get(row, f) for f in fields}
    if not fields:
        out["raw_path_rel"] = common.rel_evidence(snap, row["raw_file"]) if row.get("raw_file") else None
        out["inlinks_from"] = inlink_sources(snap, row["url"])
    print(json.dumps(out, ensure_ascii=False, indent=2))
    print("rows: shown 1 of 1")


def inlink_sources(snap, url):
    """Up to 10 distinct pages that link to this URL, from links.csv (empty if the file is missing)."""
    path = os.path.join(snap, "links.csv")
    seen = []
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r.get("target") == url and r.get("source") != url and r["source"] not in seen:
                    seen.append(r["source"])
    return {"count_listed": min(len(seen), 10), "distinct_total": len(seen), "sources": seen[:10]}


def do_count_by(rows, field, limit, fmt):
    c = Counter()
    for r in rows:
        v = get(r, field)
        if isinstance(v, list) and all(not isinstance(x, (dict, list)) for x in v):
            for x in (v or [None]):
                c[as_text(x)] += 1
        elif isinstance(v, dict):
            for x in (list(v) or [None]):
                c[as_text(x)] += 1
        else:
            c[as_text(v)] += 1
    items = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))
    shown = items if limit == 0 else items[:limit]
    body = [[cut(k if k != "" else "(empty)", False), str(n)] for k, n in shown]
    emit_table([field, "count"], body, fmt)
    print("rows: shown %d of %d" % (len(body), len(items)))


# ---------------------------------------------------------------- main

def parser():
    p = argparse.ArgumentParser(
        description="Query a snapshot: pages.jsonl joined with inventory.csv and link-pages.csv. "
                    "Read only. Output stays small (default 60 rows, values cut at 160 characters).",
        epilog="Fields: see --list-fields. A dotted name goes into an object (og.title, images.no_alt). "
               "Derived fields: " + ", ".join(DERIVED) + ". Link fields (inlinks, click_depth, ...) are "
               "empty for a URL that is not in link-pages.csv. In --where a list or object compares by "
               "length for == != < > <= >=; contains is case-insensitive and looks in list items; "
               "empty is null, empty text, [] or {}; a number 0 is not empty; null/none after == or != "
               'tests for no value. Example: --where "h1_count == 0" --where "title contains Forerunner".',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--snapshot", required=True, help="folder name under $FR_SEO_DATA/crawl/")
    p.add_argument("--class", dest="class_filter", metavar="C[,C]", help="keep these classes (see --classes)")
    p.add_argument("--url-contains", metavar="S", help="keep URLs that contain S (case-sensitive)")
    p.add_argument("--url", help="exact URL: print ALL fields of that page as JSON, plus the raw file path "
                                 "(--fields then restricts the output)")
    p.add_argument("--fields", help="comma list, default url,class,status,title")
    p.add_argument("--where", action="append", default=[], metavar='"field op value"',
                   help="simple filter, repeatable (all must hold). ops: " + " ".join(OPS))
    p.add_argument("--count-by", metavar="FIELD", help="count the rows per value of FIELD (a list counts "
                   "per item) instead of listing them")
    p.add_argument("--sort", metavar="FIELD", help="sort by FIELD; FIELD:desc or --sort=-FIELD for "
                   "descending; empty values last")
    p.add_argument("--limit", type=int, default=60, help="max rows shown, 0 = all (default 60)")
    p.add_argument("--format", choices=("tsv", "md"), default="tsv")
    p.add_argument("--full", action="store_true", help="do not cut long values at 160 characters")
    p.add_argument("--all-urls", action="store_true", help="start from every row of inventory.csv "
                   "(files, sitemap-only URLs too); page fields are empty where no page was fetched")
    p.add_argument("--list-fields", action="store_true", help="print every field name with one example value")
    p.add_argument("--classes", action="store_true", help="counts per class (pages and inventory rows)")
    return p


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    args = parser().parse_args()
    snap = common.snapshot_dir(args.snapshot)
    rows, notes = build_rows(snap, args.all_urls)
    for n in notes:
        sys.stderr.write(n + "\n")
    sys.stderr.write(common.crawl_state(snap) + "\n")

    if args.list_fields:
        return do_list_fields(rows)
    if args.classes:
        return do_classes(rows, snap, args.format)
    fields = [f.strip() for f in (args.fields or "").split(",") if f.strip()]
    if args.url:
        return do_url(rows, args.url, fields, snap)
    fields = fields or ["url", "class", "status", "title"]

    sel = rows
    if args.class_filter:
        wanted = {c.strip() for c in args.class_filter.split(",") if c.strip()}
        sel = [r for r in sel if r.get("class") in wanted]
        if not sel:
            known = sorted({r.get("class") for r in rows if r.get("class")})
            sys.stderr.write("note: no row with class %s; classes in this view: %s%s\n" % (
                ",".join(sorted(wanted)), ", ".join(known),
                "" if args.all_urls else " (files and sitemap-only URLs need --all-urls)"))
    if args.url_contains:
        sel = [r for r in sel if args.url_contains in r["url"]]
    for spec in args.where:
        cond = parse_where(spec)
        sel = [r for r in sel if match(r, cond)]
    if args.count_by:
        return do_count_by(sel, args.count_by, args.limit, args.format)
    if args.sort:
        field, desc = args.sort, False
        if field.startswith("-"):
            field, desc = field[1:], True
        elif field.endswith(":desc"):
            field, desc = field[:-5], True
        elif field.endswith(":asc"):
            field = field[:-4]
        present = [r for r in sel if sort_key(r, field)[0] < 2]
        absent = [r for r in sel if sort_key(r, field)[0] == 2]
        present.sort(key=lambda r: sort_key(r, field), reverse=desc)
        sel = present + absent
    shown = sel if args.limit == 0 else sel[:max(args.limit, 0)]
    body = [[cell(get(r, f), args.full) for f in fields] for r in shown]
    emit_table(fields, body, args.format)
    print("rows: shown %d of %d" % (len(shown), len(sel)))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.stderr.close()
