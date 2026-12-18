#!/usr/bin/env python3
"""links.py: crawl/NAME/links.csv, link-pages.csv and link-report.md.

    python3 links.py --snapshot NAME

Needs pages.jsonl (run extract.py first). Overwrites only links.csv, link-pages.csv and
link-report.md. Standard library only.

The crawl's "depth" is NOT the click depth: sitemap URLs sit at depth 1. The click depth
is computed here, by a breadth-first search from "/" over the links of the fetched pages.
"""
import argparse
import collections
import os
import sys
from urllib.parse import urlsplit

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import census
import common

TOP = 40       # rows in the "top anchors" tables
CAP = 100      # rows in a long list inside the report (the full data is in link-pages.csv)


def build(snap):
    records = common.read_fetched(snap)
    pages = [p for p in common.read_pages(snap) if not p.get("error")]
    sitemap = common.load_sitemap(snap, records)
    # redirect map: normalised URL -> normalised final URL
    redirect = {}
    for rec in records:
        hops = rec.get("hops") or []
        if len(hops) > 1:
            redirect.setdefault(common.norm_url(rec["url"]), common.norm_url(rec["final_url"]))

    def resolve(url):
        seen = 0
        while url in redirect and seen < 10:
            nxt = redirect[url]
            if nxt == url:
                break
            url, seen = nxt, seen + 1
        return url

    # pages whose links count: a page answering itself (no redirect), one row per URL
    sources = {}
    for p in pages:
        if p.get("is_redirect_source") or "links" not in p:
            continue
        key = common.norm_url(p["final_url"])
        sources.setdefault(key, p)
    edges = []   # (source, target, resolved target, kind, area, anchor, rel, href, source status)
    for src, p in sources.items():
        for kind in ("internal", "info", "external"):
            for ln in p["links"][kind]:
                tgt = ln["target"]
                res = resolve(tgt) if kind != "external" else tgt
                edges.append((src, tgt, res, kind, ln["area"], ln["anchor"], ln["rel"],
                              ln["href"], p.get("status")))
    return records, pages, sitemap, sources, edges, resolve


def bfs(start, adjacency):
    depth = {start: 0}
    queue = collections.deque([start])
    while queue:
        node = queue.popleft()
        for nxt in adjacency.get(node, ()):
            if nxt not in depth:
                depth[nxt] = depth[node] + 1
                queue.append(nxt)
    return depth


def table(header, rows):
    return census.table(header, rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write links.csv, link-pages.csv and link-report.md.")
    ap.add_argument("--snapshot", required=True)
    args = ap.parse_args(argv)
    snap = common.snapshot_dir(args.snapshot)
    name = os.path.basename(snap)
    records, pages, sitemap, sources, edges, resolve = build(snap)
    home = common.BASE + "/"
    home_res = resolve(home)

    # ---- links.csv
    header = ["source", "target", "anchor", "rel", "area", "kind", "href", "source_status"]
    common.write_atomic(os.path.join(snap, "links.csv"), common.csv_text(
        [[e[0], e[1], e[5], e[6], e[4], e[3], e[7], e[8]] for e in edges], header))

    # ---- graphs. adjacency over resolved targets, never from a page to itself
    adj_internal, adj_content, adj_info = (collections.defaultdict(set) for _ in range(3))
    for src, tgt, res, kind, area, *_ in edges:
        if kind == "external" or res == src:
            continue
        if kind == "internal":
            adj_internal[src].add(res)
            adj_info[src].add(res)
            if area == "content":
                adj_content[src].add(res)
        else:  # a link to forerunner.info: the same path on www
            adj_info[src].add(res)
    depth_all = bfs(home_res, adj_internal)
    depth_content = bfs(home_res, adj_content)
    depth_info = bfs(home_res, adj_info)

    # ---- inlinks per URL
    direct = collections.defaultdict(lambda: collections.Counter())
    resolved_src = collections.defaultdict(set)
    resolved_src_internal = collections.defaultdict(set)
    area_count = collections.defaultdict(collections.Counter)
    info_in = collections.Counter()
    for src, tgt, res, kind, area, *_ in edges:
        if kind == "external":
            continue
        if tgt != src:
            direct[tgt][src] += 1
        if res != src:
            resolved_src[res].add(src)
            area_count[res][area] += 1
            if kind == "internal":
                resolved_src_internal[res].add(src)
            else:
                info_in[res] += 1

    status_of = {}
    for rec in records:
        status_of.setdefault(common.norm_url(rec["url"]), common.own_status(rec))
    sm_keys = {common.BASE + k if k != "/" else common.BASE + "/" for k in sitemap["paths"]}
    universe = set(sources) | sm_keys | set(resolved_src) | set(status_of)
    # only pages of the site: no files, no other hosts
    universe = {u for u in universe if common.host_kind(urlsplit(u).hostname) == "internal"}
    classes = census.classify_all(universe)
    html_urls = {common.norm_url(p["url"]) for p in pages}   # URLs that answered with an HTML body

    def sm_has(url):
        return common.path_key(url) in sitemap["paths"]

    # ---- link-pages.csv
    fields = ["url", "class", "in_sitemap", "status", "fetched", "inlink_sources", "inlinks_content",
              "inlinks_nav", "inlinks_footer", "inlink_sources_www_only", "inlinks_from_info_links",
              "direct_inlink_sources", "depth", "depth_content_only", "depth_with_info_links",
              "outlinks_internal", "outlinks_info", "outlinks_external"]
    rows = []
    for u in sorted(universe):
        src_row = sources.get(u)
        rows.append([u, classes[u][0], "yes" if sm_has(u) else "no", status_of.get(u, ""),
                     "yes" if (u in status_of) else "no", len(resolved_src.get(u, ())),
                     area_count[u]["content"], area_count[u]["nav"], area_count[u]["footer"],
                     len(resolved_src_internal.get(u, ())), info_in[u], len(direct.get(u, ())),
                     depth_all.get(u, ""), depth_content.get(u, ""), depth_info.get(u, ""),
                     src_row["link_counts"]["internal"] if src_row else "",
                     src_row["link_counts"]["info"] if src_row else "",
                     src_row["link_counts"]["external"] if src_row else ""])
    common.write_atomic(os.path.join(snap, "link-pages.csv"), common.csv_text(rows, fields))
    idx = {f: i for i, f in enumerate(fields)}

    # ---- the report
    L = ["# Link report of snapshot " + name, "",
         "Crawl: " + common.crawl_state(snap), "",
         "Pages with links (one row per URL that answered itself): %d. Links in links.csv: %d."
         % (len(sources), len(edges)), ""]
    kinds = collections.Counter((e[3], e[4]) for e in edges)
    L += ["## Links by kind and area", ""]
    L.append(table(["kind", "nav", "footer", "content", "total"],
                   [[k] + [kinds[(k, a)] for a in ("nav", "footer", "content")]
                    + [sum(kinds[(k, a)] for a in ("nav", "footer", "content"))]
                    for k in ("internal", "info", "external")]))
    L += ["", "Area: `nav` is outside `<main>` and `<footer>` (header, menu, floating cart); `footer` is inside "
          "`<footer>`; `content` is inside `<main>`. A page without `<main>` counts the rest as content. "
          "Links to `#fragment`, `mailto:` and `tel:` are not in links.csv.", ""]

    L += ["## Method of the click depth", "",
          "The crawl's `depth` field is not the click depth: URLs from the sitemap sit at depth 1. "
          "Here the click depth is the shortest number of clicks from `/`, by breadth-first search "
          "over the links in links.csv. A link to a URL that redirects counts as a link to the "
          "page it ends on. Three columns in link-pages.csv:", "",
          "- `depth`: links to www.forerunner.nl, every area.",
          "- `depth_content_only`: only links in the content area (no menu, no footer).",
          "- `depth_with_info_links`: also links to forerunner.info, read as the same path on "
          "www.forerunner.nl (the crawl does the same).", ""]
    dist = collections.Counter(depth_all.get(u, "unreachable") for u in universe
                               if u in html_urls)
    dist_c = collections.Counter(depth_content.get(u, "unreachable") for u in universe
                                 if u in html_urls)
    keys = sorted({k for k in list(dist) + list(dist_c) if k != "unreachable"}) + ["unreachable"]
    L += ["## Click depth of the fetched pages", ""]
    L.append(table(["depth", "pages (all links)", "pages (content links only)"],
                   [[k, dist.get(k, 0), dist_c.get(k, 0)] for k in keys]))
    L.append("")
    deepest = sorted((u for u in universe if u in depth_all), key=lambda u: (-depth_all[u], u))[:CAP]
    if deepest and depth_all[deepest[0]] >= 3:
        L += ["Deepest pages (all links, at most %d):" % CAP, ""]
        L.append(table(["url", "depth"], [[u, depth_all[u]] for u in deepest if depth_all[u] >= 3]))
        L.append("")
    unreachable = sorted(u for u in universe if u in html_urls and u not in depth_all)
    L += ["Fetched pages not reachable from `/` by www links: %d%s." % (
        len(unreachable), (" (first %d below)" % CAP) if len(unreachable) > CAP else ""), ""]
    if unreachable:
        L.append(table(["url", "depth with info links"],
                       [[u, depth_info.get(u, "unreachable")] for u in unreachable[:CAP]]))
        L.append("")

    # inlinks
    fetched_rows = [r for r in rows if r[0] in html_urls]
    counts = [r[idx["inlink_sources"]] for r in fetched_rows]
    bands = [("0", lambda n: n == 0), ("1", lambda n: n == 1), ("2-5", lambda n: 2 <= n <= 5),
             ("6-20", lambda n: 6 <= n <= 20), ("21-100", lambda n: 21 <= n <= 100),
             ("more than 100", lambda n: n > 100)]
    L += ["## Inlinks per page", "",
          "Inlinks are counted as distinct source pages (www links and forerunner.info links, "
          "through redirects, without self-links), for fetched pages. Nav and footer links count. "
          "The full table, per URL, is `link-pages.csv`.", ""]
    L.append(table(["distinct source pages", "fetched HTML pages"],
                   [[label, sum(1 for n in counts if fn(n))] for label, fn in bands]))
    L.append("")
    top = sorted(fetched_rows, key=lambda r: (-r[idx["inlink_sources"]], r[0]))[:25]
    L += ["Most linked pages (25):", ""]
    L.append(table(["url", "class", "sources", "content links", "nav links", "footer links"],
                   [[r[0], r[1], r[idx["inlink_sources"]], r[idx["inlinks_content"]],
                     r[idx["inlinks_nav"]], r[idx["inlinks_footer"]]] for r in top]))
    L.append("")
    low = sorted((r for r in fetched_rows if r[idx["inlinks_content"]] == 0 and r[0] != home_res),
                 key=lambda r: (r[idx["inlink_sources"]], r[0]))
    L += ["Fetched pages with no link from any content area (%d%s). They are linked from the menu or "
          "footer only, or not at all:" % (len(low), ", first %d" % CAP if len(low) > CAP else ""), ""]
    L.append(table(["url", "class", "sources", "nav links", "footer links"],
                   [[r[0], r[1], r[idx["inlink_sources"]], r[idx["inlinks_nav"]],
                     r[idx["inlinks_footer"]]] for r in low[:CAP]]) if low else "none")
    L.append("")

    # orphans
    orphans = sorted(u for u in sm_keys if u != home_res and not resolved_src.get(u))
    not_fetched_sm = sum(1 for u in sm_keys if u not in status_of)
    L += ["## Orphans: in the sitemap, linked from no other page", "",
          "Sitemap URLs: %d, of which not fetched yet: %d. An orphan has no link from any fetched "
          "page. On a partial crawl the list is too long, because the pages that would link to a "
          "URL may not be fetched yet." % (len(sm_keys), not_fetched_sm), "",
          "Orphans: %d%s." % (len(orphans), " (first %d below)" % CAP if len(orphans) > CAP else ""), ""]
    if orphans:
        oc = collections.Counter(classes[u][0] for u in orphans)
        L.append(table(["class", "orphans"], [[k, v] for k, v in sorted(oc.items())]))
        L.append("")
        L.append(table(["url", "class", "fetched", "status"],
                       [[u, classes[u][0], "yes" if u in status_of else "no", status_of.get(u, "")]
                        for u in orphans[:CAP]]))
        L.append("")

    # links to forerunner.info
    info_edges = [e for e in edges if e[3] == "info"]
    per_page = collections.defaultdict(collections.Counter)
    for e in info_edges:
        per_page[e[0]][e[4]] += 1
    L += ["## Pages that link to forerunner.info", "",
          "Links to forerunner.info: %d, on %d pages (content %d, nav %d, footer %d)."
          % (len(info_edges), len(per_page), sum(1 for e in info_edges if e[4] == "content"),
             sum(1 for e in info_edges if e[4] == "nav"), sum(1 for e in info_edges if e[4] == "footer")), ""]
    if per_page:
        order = sorted(per_page, key=lambda s: (-sum(per_page[s].values()), s))
        L.append(table(["page", "content", "nav", "footer", "total"],
                       [[s, per_page[s]["content"], per_page[s]["nav"], per_page[s]["footer"],
                         sum(per_page[s].values())] for s in order[:CAP]]))
        if len(order) > CAP:
            L.append("\n(first %d of %d pages)" % (CAP, len(order)))
        L.append("")
        tc = collections.Counter(e[1] for e in info_edges)
        L += ["Targets on forerunner.info (distinct %d, top %d):" % (len(tc), TOP), ""]
        L.append(table(["target (read as www path)", "links"], [[k, v] for k, v in tc.most_common(TOP)]))
        L.append("")

    # anchors
    def anchors(kind, area=None):
        c = collections.Counter()
        for e in edges:
            if e[3] == kind and (area is None or e[4] == area):
                c[e[5].strip().lower() or "(empty)"] += 1
        return c

    L += ["## Top anchors", "", "Anchor text, lower case, counted per link occurrence.", ""]
    for title, c in (("Internal links, all areas", anchors("internal")),
                     ("Internal links, content area", anchors("internal", "content")),
                     ("Links to forerunner.info", anchors("info")),
                     ("External links", anchors("external"))):
        L += ["### " + title, ""]
        L.append(table(["anchor", "links"], [[a.replace("|", "/"), n] for a, n in c.most_common(TOP)])
                 if c else "none")
        L.append("")
    common.write_atomic(os.path.join(snap, "link-report.md"), "\n".join(L))
    print("links.csv: %d links; link-pages.csv: %d URLs; link-report.md written | crawl: %s"
          % (len(edges), len(rows), common.crawl_state(snap)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
