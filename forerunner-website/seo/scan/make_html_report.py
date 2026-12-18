#!/usr/bin/env python3
"""Build one self-contained HTML report from the scan outputs in $FR_SEO_DATA.

Reads report-baseline.md, findings.jsonl and x1-compare.md next to this
tool's parent folder, and writes report-baseline.html there. The page uses
no outside file: styles, script and data are inline.

Usage: python3 make_html_report.py
"""
import html
import json
import re
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

SCAN = Path(common.SCAN)      # data root ($FR_SEO_DATA)
ROOT_PATH = str(SCAN.parent)  # absolute path of the parent folder; kept out of the page
REPO_PATH = str(SCAN.parent.parent)

PRIORITIES = ["Do first", "Do", "Maybe", "Strength", "Not ranked", "Outside SEO", "Unranked"]


def read(name):
    return (SCAN / name).read_text(encoding="utf-8").replace(ROOT_PATH, ".plan/seo").replace(REPO_PATH + "/", "")


# ---------------------------------------------------------------- markdown

def split_sections(md):
    """Return (preamble, [(title, body)]) split on '## ' headings."""
    parts = re.split(r"^## +(.+)$", md, flags=re.M)
    pre = parts[0]
    secs = [(parts[i].strip(), parts[i + 1].strip("\n")) for i in range(1, len(parts), 2)]
    return pre, secs


def cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def is_sep(line):
    return bool(re.fullmatch(r"\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?", line.strip()))


class Inline:
    def __init__(self, finding_ids, claim_ids):
        self.fids = finding_ids
        self.cids = claim_ids

    def __call__(self, text):
        out = html.escape(text, quote=False)
        out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
        out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)

        def fid(m):
            f = "F-" + m.group(0)
            if f in self.fids:
                return '<a class="ref" href="#" data-f="%s">%s</a>' % (f, m.group(0))
            return m.group(0)

        def cid(m):
            if m.group(0) in self.cids:
                return '<a class="ref xref" href="#" data-x="%s">%s</a>' % (m.group(0), m.group(0))
            return m.group(0)

        # finding ids are written as four digits starting with 0; years start with 2
        parts = re.split(r"(<code>.*?</code>)", out)
        for i in range(0, len(parts), 2):
            parts[i] = re.sub(r"(?<![\w/.])(?<![A-Za-z]-)0\d{3}(?![\w%])", fid, parts[i])
            parts[i] = re.sub(r"\bX-\d{2}\b", cid, parts[i])
        return "".join(parts)


def render_md(body, inline):
    lines = body.split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        # table
        if line.lstrip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            head = cells(line)
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            out.append(render_table(head, rows, inline))
            continue
        # bullet list
        if re.match(r"^- ", line):
            items = []
            while i < len(lines) and re.match(r"^- ", lines[i]):
                items.append(lines[i][2:])
                i += 1
            out.append("<ul>" + "".join("<li>%s</li>" % inline(x) for x in items) + "</ul>")
            continue
        # numbered list
        m = re.match(r"^(\d+)\. ", line)
        if m:
            start = int(m.group(1))
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append(re.sub(r"^\d+\. ", "", lines[i]))
                i += 1
            out.append('<ol start="%d">' % start + "".join("<li>%s</li>" % inline(x) for x in items) + "</ol>")
            continue
        # a short line directly above a list is a small heading
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        bold_only = re.fullmatch(r"\*\*[^*]+\*\*(\s*\([^)]*\))?", line.strip())
        if bold_only or (len(line) < 40 and re.match(r"^(\d+\. |- )", nxt)):
            out.append("<h3>%s</h3>" % inline(line.strip().replace("**", "")))
        else:
            out.append("<p>%s</p>" % inline(line.strip()))
        i += 1
    return "\n".join(out)


def render_table(head, rows, inline, cls=""):
    h = "".join("<th>%s</th>" % inline(c) for c in head)
    body = []
    for r in rows:
        body.append("<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>")
    return '<div class="tablewrap"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        cls, h, "".join(body))


def first_table(body):
    lines = body.split("\n")
    for i, line in enumerate(lines):
        if line.lstrip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            head = cells(line)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(cells(lines[j]))
                j += 1
            return head, rows, "\n".join(lines[:i]), "\n".join(lines[j:])
    return None, [], body, ""


def bucket(state):
    s = state.lower()
    if "skipped" in s:
        return "skipped"
    if "progress live" in s:
        return "partly live"
    if "partly" in s or "mostly" in s or "waits for pr" in s or "app in pr" in s:
        return "partly live"
    if "fixed live" in s or "checked live" in s or "verified" in s:
        return "live"
    if "built" in s:
        return "built, not live"
    if "planned" in s:
        return "planned"
    return "open"


def expand_ids(text):
    """'0020, 0101, 0108-0110' -> ['F-0020', 'F-0101', 'F-0108', 'F-0109', 'F-0110']."""
    ids = []
    for a, b in re.findall(r"(?<![\w/.-])(0\d{3})(?:-(0\d{3}))?(?![\w%])", text):
        lo, hi = int(a), int(b or a)
        ids.extend("F-%04d" % n for n in range(lo, hi + 1))
    return ids


# ------------------------------------------------------------------- build

def main():
    findings = [json.loads(l) for l in read("findings.jsonl").splitlines() if l.strip()]
    fids = {f["id"] for f in findings}

    # counter-check table
    xhead, xrows, xintro, _ = first_table(read("x1-compare.md"))
    claims = []
    for r in xrows:
        if len(r) > 7:  # a pipe inside a cell: fold the surplus into 'measured'
            r = r[:4] + [" | ".join(r[4:len(r) - 2])] + r[-2:]
        r = r + [""] * (7 - len(r))
        claims.append(dict(zip(["id", "where", "field", "claimed", "measured", "verdict", "note"], r)))
    cids = {c["id"] for c in claims}
    inline = Inline(fids, cids)

    pre, secs = split_sections(read("report-baseline.md"))
    sec = {re.sub(r"^\d+\.\s*", "", t): b for t, b in secs}

    # priority and group per finding, from the report itself
    prio, group = {}, {}

    def assign(ids, p, g):
        for f in ids:
            if f in fids and f not in prio:
                prio[f], group[f] = p, g

    df_head, df_rows, df_before, df_after = first_table(sec["Do first"])
    for r in df_rows:
        assign(expand_ids(r[-1]), "Do first", r[0])
    do_head, do_rows, do_before, do_after = first_table(sec["Do"])
    for r in do_rows:
        assign(expand_ids(r[-1]), "Do", r[0])
    for line in sec["Maybe"].split("\n"):
        if line.startswith("- "):
            m = re.search(r"\(([^()]*)\)\.?\s*$", line)
            name = re.split(r"[:;]", line[2:])[0].strip()
            assign(expand_ids(m.group(1) if m else line), "Maybe", name)
    assign(["F-0085"], "Outside SEO", "Fixed override password in the donation code")
    assign(["F-0105", "F-0131"], "Not ranked", "Search Console security issue (owner decided to wait)")
    for f in findings:
        if f["id"] not in prio:
            prio[f["id"]] = "Strength" if f["type"] == "strength" else "Unranked"
            group[f["id"]] = ""

    # claim -> findings is not recorded; link the other way through the report text
    data = []
    for f in findings:
        data.append({
            "id": f["id"], "p": prio[f["id"]], "g": group[f["id"]], "agent": f["agent"],
            "type": f["type"], "area": f["area"], "step": f["funnel_step"],
            "aud": f.get("audiences") or [], "scope": f["scope"], "n": f.get("url_count"),
            "conf": f.get("confidence") or "", "title": f["title"],
            "obs": f.get("observed") or "", "inf": f.get("inferred") or "",
            "ev": [{"file": e.get("file", ""), "quote": e.get("quote", "")} for e in f.get("evidence") or []],
            "urls": f.get("urls_sample") or [], "sel": f.get("url_selector") or "",
            "refs": f.get("research_refs") or [], "missing": f.get("data_missing") or [],
            "cause": f.get("cause_key") or "", "conflict": f.get("conflict_with") or [], "st": "", "who": "",
            "qc": f.get("quote_check") or "",
        })

    # progress, from fix-tracker.md
    tracker = read("fix-tracker.md")
    thead, trows, tbefore, tafter = first_table(tracker)
    state_of, who_of = {}, {}
    for r in trows:
        if len(r) < 6:
            continue
        for f in expand_ids(r[2]):
            state_of[f], who_of[f] = bucket(r[4]), r[3]
    for d in data:
        d["st"] = state_of.get(d["id"], "strength" if d["type"] == "strength" else "not planned")
        d["who"] = who_of.get(d["id"], "")
    bcount = {}
    for r in trows:
        if len(r) >= 6:
            bcount[bucket(r[4])] = bcount.get(bucket(r[4]), 0) + 1
    lhead, lrows, _, _ = first_table(tracker.split("## Live changes by the scan session")[1]) if "## Live changes" in tracker else (None, [], "", "")

    counts = {p: sum(1 for d in data if d["p"] == p) for p in PRIORITIES}
    verdicts = {}
    for c in claims:
        v = "weaker" if c["verdict"].startswith("weaker") else ("confirmed" if c["verdict"].startswith("confirmed") else c["verdict"])
        verdicts[v] = verdicts.get(v, 0) + 1

    # ---- sections
    draft = re.search(r"\*\*DRAFT\.\*\*(.+)", pre)
    draft_text = draft.group(1).strip() if draft else ""
    audience_line = [l for l in pre.split("\n") if l.startswith("For the owner")]

    cards = []
    for n, r in enumerate(df_rows, 1):
        cards.append(
            '<article class="card"><div class="cardnum">%d</div><h3>%s</h3><p>%s</p>'
            '<dl><div><dt>Audience, step</dt><dd>%s</dd></div><div><dt>Effort</dt><dd>%s</dd></div>'
            '<div><dt>Who decides</dt><dd>%s</dd></div><div><dt>Findings</dt><dd>%s</dd></div></dl></article>'
            % (n, inline(r[0]), inline(r[1]), inline(r[2]), inline(r[3]), inline(r[4]), inline(r[5])))

    xtable = []
    for c in claims:
        v = c["verdict"]
        cls = "weaker" if v.startswith("weaker") else ("note" if "note" in v else "ok")
        where = html.escape(c["where"])
        if where.startswith("http"):
            where = '<a href="%s" rel="noopener noreferrer" target="_blank">%s</a>' % (where, where)
        xtable.append(
            '<tr id="%s"><td class="nowrap"><strong>%s</strong></td><td>%s<div class="sub">%s</div></td>'
            '<td>%s</td><td>%s</td><td><span class="pill v-%s">%s</span>%s</td></tr>'
            % (c["id"], c["id"], html.escape(c["field"]), where, html.escape(c["claimed"]),
               html.escape(c["measured"]), cls, html.escape(v),
               '<div class="sub">%s</div>' % html.escape(c["note"]) if c["note"] else ""))

    def section(anchor, title, inner, cls=""):
        return '<section id="%s" class="%s"><h2>%s</h2>%s</section>' % (anchor, cls, html.escape(title), inner)

    nav = [("progress", "Progress"), ("state", "State"), ("first", "Do first"), ("do", "Do"), ("maybe", "Maybe"),
           ("strengths", "Strengths"), ("findings", "All findings"), ("added", "Added checks"), ("check", "Counter-check"),
           ("changed", "Changes"), ("questions", "Questions"), ("missing", "Missing data"),
           ("decisions", "Decisions")]

    tiles = [
        ("240", "pages fetched", "219 answer 200 themselves"),
        (str(len(data)), "findings", "from %d agents and checks" % len({d["agent"] for d in data})),
        (str(len(df_rows)), "do first", "%d findings behind them" % counts["Do first"]),
        (str(len(do_rows)), "do", "%d findings" % counts["Do"]),
        ("%d / %d" % (verdicts.get("confirmed", 0), len(claims)), "claims confirmed",
         "%d weaker, 0 wrong" % verdicts.get("weaker", 0)),
    ]

    body = []
    body.append('<header class="top"><div class="wrap"><p class="eyebrow">SEO baseline · snapshot 2026-11-21-night · report of 2026-11-22</p>'
                '<h1>forerunner.nl: what the scan found</h1>'
                '<p class="draft"><span class="pill p-draft">Draft</span> %s</p>%s'
                '<div class="tiles">%s</div></div></header>'
                % (inline(draft_text),
                   "".join('<p class="lede">%s</p>' % inline(l) for l in audience_line),
                   "".join('<div class="tile"><div class="tnum">%s</div><div class="tlab">%s</div><div class="tsub">%s</div></div>' % t for t in tiles)))
    body.append('<nav class="nav"><div class="wrap">%s</div></nav>'
                % "".join('<a href="#%s">%s</a>' % n for n in nav))
    body.append('<main class="wrap">')
    body.append(section("state", "The state in ten lines", render_md(sec["The state in ten lines"], inline), "prose"))
    body.append(section("first", "Do first",
                        '<div class="prose">%s</div><div class="cards">%s</div><div class="prose">%s</div>'
                        % (render_md(df_before, inline), "".join(cards), render_md(df_after, inline))))
    body.append(section("do", "Do", '<div class="prose">%s</div>%s<div class="prose">%s</div>' % (
        render_md(do_before, inline), render_table(do_head, do_rows, inline, "dotable"), render_md(do_after, inline))))
    order = ["live", "partly live", "built, not live", "planned", "open", "skipped"]
    ptiles = "".join('<div class="tile"><div class="tnum">%d</div><div class="tlab"><span class="pill s-%s">%s</span></div><div class="tsub">groups</div></div>'
                     % (bcount.get(b, 0), b.split(",")[0].replace(" ", "-"), b) for b in order if bcount.get(b))
    prow = []
    for r in trows:
        if len(r) < 6:
            continue
        b = bucket(r[4])
        prow.append('<tr><td><span class="pill p-%s">%s</span></td><td><strong>%s</strong></td><td>%s</td><td>%s</td>'
                    '<td><span class="pill s-%s">%s</span><div class="sub">%s</div></td><td>%s</td></tr>'
                    % (re.sub(r"[^a-z]+", "-", r[0].lower()), html.escape(r[0]), inline(r[1]), inline(r[2]), inline(r[3]),
                       b.split(",")[0].replace(" ", "-"), b, inline(r[4]), inline(r[5])))
    who_md = "\n".join(l for l in tbefore.split("\n") if l.startswith("- "))
    progress = ('<div class="prose"><p>State of the fixes at the end of 2026-11-22, per group of findings. "Live" means changed on www.forerunner.nl and checked there. '
                '"Built, not live" means it exists on the local copy of the site or in a pull request and waits for a person.</p></div>'
                '<div class="tiles">%s</div><div class="prose"><h3>Who does what</h3>%s</div>'
                '<div class="tablewrap"><table class="ptable"><thead><tr><th>Priority</th><th>Group</th><th>Findings</th><th>Who</th><th>State</th><th>Note</th></tr></thead><tbody>%s</tbody></table></div>'
                '<h3>Changed on the live site</h3>%s'
                % (ptiles, render_md(who_md, inline), "".join(prow), render_table(lhead, lrows, inline) if lrows else ""))
    body.insert(3, section("progress", "Progress on the fixes", progress))
    body.append(section("maybe", "Maybe", render_md(sec["Maybe"], inline), "prose"))
    body.append(section("strengths", "Strengths to keep", render_md(sec["Strengths to keep"], inline), "prose"))

    body.append(section("findings", "All %d findings" % len(data),
                        '<p class="prose">Every finding the agents wrote, with its evidence. The priority comes from the '
                        'group the finding belongs to in this report; "Unranked" means the report put it in no group. '
                        'Click a row to open it.</p>'
                        '<div class="filters"><input id="q" type="search" placeholder="Search title, text, URL or id" aria-label="Search findings">'
                        '<select id="f-p" aria-label="Priority"></select><select id="f-st" aria-label="Fix state"></select><select id="f-type" aria-label="Type"></select>'
                        '<select id="f-area" aria-label="Area"></select><select id="f-step" aria-label="Funnel step"></select>'
                        '<select id="f-agent" aria-label="Agent"></select><select id="f-conf" aria-label="Confidence"></select>'
                        '<button id="reset" type="button">Reset</button></div>'
                        '<p id="count" class="count" aria-live="polite"></p><div id="list" class="flist"></div>'))

    body.append(section("check", "Blind counter-check",
                        '<div class="prose">%s<p>The checker got the question and the place to look, not the claimed value.</p></div>'
                        '<div class="tablewrap"><table class="xtable"><thead><tr><th>Claim</th><th>What was measured</th>'
                        '<th>Claimed</th><th>Measured blind</th><th>Verdict</th></tr></thead><tbody>%s</tbody></table></div>'
                        '<div class="prose">%s</div>'
                        % (render_md("\n".join(l for l in xintro.split("\n") if not l.startswith("#") and not l.startswith("Built by")), inline),
                           "".join(xtable),
                           render_md(sec["Contradictions and what the counter-check changed"], inline))))
    added = [k for k in sec if k.startswith("Added on")]
    if added:
        body.append(section("added", added[0], render_md(re.sub(r"^### +(.+)$", lambda m: "**" + m.group(1).replace("*", "") + "**", sec[added[0]], flags=re.M), inline), "prose"))
    body.append(section("changed", "What changed on 2026-11-21 and what the snapshot shows",
                        render_md(sec["What changed on 2026-11-21 and what the snapshot shows"], inline), "prose"))
    body.append(section("questions", "Open questions for people", render_md(sec["Open questions for people"], inline), "prose"))
    body.append(section("missing", "Data still missing and what was not scanned",
                        render_md(sec["Data still missing"], inline) + "<h3>Not scanned</h3>" +
                        render_md("\n".join(l for l in sec["What this is"].split("\n") if l.startswith("- ")), inline), "prose"))
    body.append(section("decisions", "The decisions that are the owner's",
                        render_md(sec["The decisions that are the owner's"], inline) +
                        "<h3>Outside SEO</h3>" + render_md(sec["Outside SEO"], inline), "prose"))
    body.append('</main><footer class="wrap foot">Built from report-baseline.md, findings.jsonl and x1-compare.md. '
                'No ranking is promised. Donations are not attributable to any page or search.</footer>')
    body.append('<dialog id="dlg"><button class="close" type="button" aria-label="Close">×</button><div id="dlgbody"></div></dialog>')

    payload = json.dumps({"findings": data, "claims": claims, "priorities": PRIORITIES},
                         ensure_ascii=False).replace("</", "<\\/")
    page = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            "<meta name=\"robots\" content=\"noindex\">"
            "<title>SEO baseline report · forerunner.nl</title><style>%s</style></head><body>%s"
            "<script id=\"data\" type=\"application/json\">%s</script><script>%s</script></body></html>"
            % (CSS, "\n".join(body), payload, JS))
    out = SCAN / "report-baseline.html"
    out.write_text(page, encoding="utf-8")
    print("wrote", out.name, len(page), "bytes")
    print("priority counts:", counts)
    print("claims:", len(claims), verdicts)


CSS = r"""
:root{--bg:#f6f4ef;--panel:#fffdf9;--ink:#1d2327;--mute:#5d676d;--line:#dcd7cc;--accent:#0f5e63;--accent-soft:#e2efee;
--first:#a8321f;--first-bg:#f9e4df;--do:#8a5a00;--do-bg:#f8ecd0;--maybe:#4a5560;--maybe-bg:#e7eaed;--good:#1f6b3a;--good-bg:#dff0e4;
--other:#5b4a86;--other-bg:#ebe6f5;--code:#efece4;--shadow:0 1px 2px rgba(30,30,20,.06),0 6px 20px rgba(30,30,20,.05)}
@media (prefers-color-scheme:dark){:root{--bg:#14181a;--panel:#1c2124;--ink:#e7e9e8;--mute:#9aa5aa;--line:#2f373b;--accent:#6fc3c2;--accent-soft:#1d3335;
--first:#ff9c8a;--first-bg:#40201b;--do:#f0c36a;--do-bg:#3a2d12;--maybe:#b5c0c8;--maybe-bg:#2a3136;--good:#86d6a0;--good-bg:#17321f;
--other:#c1b2ee;--other-bg:#2b2542;--code:#262d30;--shadow:none}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-text-size-adjust:100%}
.wrap{max-width:1160px;margin:0 auto;padding:0 24px}
a{color:var(--accent)}code{background:var(--code);padding:.1em .35em;border-radius:4px;font:.88em ui-monospace,SFMono-Regular,Menlo,monospace;overflow-wrap:anywhere}
.top{padding:44px 0 28px;border-bottom:1px solid var(--line);background:var(--panel)}
.eyebrow{margin:0 0 10px;color:var(--mute);font-size:.82rem;letter-spacing:.06em;text-transform:uppercase}
h1{margin:0 0 14px;font:600 2.3rem/1.15 ui-serif,Georgia,"Iowan Old Style",serif;letter-spacing:-.01em;text-wrap:balance}
.draft,.lede{max-width:78ch;margin:0 0 10px;color:var(--mute)}.draft{color:var(--ink)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin-top:26px}
.tile{border:1px solid var(--line);border-radius:10px;padding:14px 16px;background:var(--bg)}
.tnum{font:600 1.9rem/1.1 ui-serif,Georgia,serif;font-variant-numeric:tabular-nums}.tlab{font-weight:600;margin-top:2px}.tsub{color:var(--mute);font-size:.85rem}
.nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.nav .wrap{display:flex;gap:4px;overflow-x:auto;padding-top:8px;padding-bottom:8px}
.nav a{white-space:nowrap;text-decoration:none;color:var(--mute);padding:6px 10px;border-radius:6px;font-size:.9rem}
.nav a:hover,.nav a:focus-visible{background:var(--accent-soft);color:var(--accent)}
section{padding:40px 0 8px}h2{margin:0 0 16px;font:600 1.55rem/1.2 ui-serif,Georgia,serif}
h3{margin:22px 0 8px;font-size:1rem;letter-spacing:.01em}
.prose p,.prose ul,.prose ol,p.prose{max-width:82ch}.prose li{margin:.3em 0}ul,ol{padding-left:1.3em}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin:18px 0}
.card{position:relative;background:var(--panel);border:1px solid var(--line);border-top:4px solid var(--first);border-radius:10px;padding:18px 18px 12px;box-shadow:var(--shadow)}
.card h3{margin:0 44px 8px 0;font:600 1.12rem/1.3 ui-serif,Georgia,serif}.card p{margin:0 0 12px}
.cardnum{position:absolute;top:14px;right:16px;width:30px;height:30px;border-radius:50%;background:var(--first-bg);color:var(--first);display:grid;place-items:center;font-weight:700}
.card dl{margin:0;border-top:1px solid var(--line)}.card dl div{display:grid;grid-template-columns:120px 1fr;gap:8px;padding:6px 0;border-bottom:1px solid var(--line);font-size:.9rem}
.card dl div:last-child{border-bottom:0}dt{color:var(--mute)}dd{margin:0}
.tablewrap{overflow-x:auto;margin:14px 0;border:1px solid var(--line);border-radius:10px;background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:.92rem}th,td{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid var(--line)}
th{font-size:.78rem;letter-spacing:.05em;text-transform:uppercase;color:var(--mute);background:var(--bg);white-space:nowrap}
tr:last-child td{border-bottom:0}.dotable td:first-child{font-weight:600;min-width:180px}.dotable td:nth-child(2){min-width:280px}
.xtable td:nth-child(3),.xtable td:nth-child(4){min-width:240px}.sub{color:var(--mute);font-size:.85em;margin-top:3px;overflow-wrap:anywhere}.nowrap{white-space:nowrap}
.ref{text-decoration:none;font-variant-numeric:tabular-nums;border-bottom:1px dotted currentColor}.ref:hover{background:var(--accent-soft)}
.pill{display:inline-block;padding:1px 9px;border-radius:999px;font-size:.78rem;font-weight:600;white-space:nowrap;background:var(--maybe-bg);color:var(--maybe)}
.p-draft,.p-do-first,.v-weaker{background:var(--first-bg);color:var(--first)}.p-do,.v-note{background:var(--do-bg);color:var(--do)}
.p-strength,.v-ok{background:var(--good-bg);color:var(--good)}.p-outside-seo,.p-not-ranked{background:var(--other-bg);color:var(--other)}
.s-live{background:var(--good-bg);color:var(--good)}.s-partly-live{background:var(--accent-soft);color:var(--accent)}.s-built{background:var(--do-bg);color:var(--do)}
.s-planned,.s-not-planned,.s-strength{background:var(--maybe-bg);color:var(--maybe)}.s-open{background:var(--first-bg);color:var(--first)}.s-skipped{background:var(--other-bg);color:var(--other)}
.ptable td:nth-child(2){min-width:190px}.ptable td:nth-child(6){min-width:300px}.ptable td:nth-child(5){min-width:150px}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 6px}
.filters input,.filters select,.filters button{font:inherit;font-size:.92rem;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 10px}
.filters input{flex:1 1 260px;min-width:200px}.filters button{cursor:pointer}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.count{color:var(--mute);font-size:.88rem;margin:6px 0 10px}
.flist{border:1px solid var(--line);border-radius:10px;background:var(--panel);overflow:hidden}
.frow{border-bottom:1px solid var(--line)}.frow:last-child{border-bottom:0}
.frow>summary{display:grid;grid-template-columns:64px 96px 1fr auto;gap:12px;align-items:baseline;padding:10px 14px;cursor:pointer;list-style:none}
.frow>summary::-webkit-details-marker{display:none}.frow>summary:hover{background:var(--accent-soft)}
.fid{color:var(--mute);font:.85rem ui-monospace,Menlo,monospace}.ftitle{font-weight:500}.fmeta{color:var(--mute);font-size:.82rem;white-space:nowrap}
.fbody{padding:4px 14px 16px 186px;font-size:.94rem}.fbody h4{margin:14px 0 4px;font-size:.76rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}
.fbody p{margin:0;max-width:84ch}.fbody ul{margin:0}.fbody li{overflow-wrap:anywhere}
.quote{font:.84rem/1.45 ui-monospace,Menlo,monospace;background:var(--code);border-radius:6px;padding:6px 9px;margin:4px 0;white-space:pre-wrap;overflow-wrap:anywhere}
.quote small{display:block;color:var(--mute);font-family:ui-sans-serif,system-ui,sans-serif;margin-bottom:2px}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}.tag{font-size:.78rem;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:var(--mute)}
dialog{border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--ink);max-width:min(820px,92vw);width:100%;padding:22px 24px;box-shadow:0 20px 60px rgba(0,0,0,.3)}
dialog::backdrop{background:rgba(10,15,15,.5)}dialog .fbody{padding:0}dialog h3{margin:8px 36px 4px 0;font:600 1.15rem/1.3 ui-serif,Georgia,serif}
.close{position:absolute;top:10px;right:12px;border:0;background:none;color:var(--mute);font-size:1.6rem;line-height:1;cursor:pointer}
.foot{color:var(--mute);font-size:.85rem;padding-top:36px;padding-bottom:48px}
@media (max-width:720px){h1{font-size:1.7rem}.frow>summary{grid-template-columns:56px 1fr;row-gap:2px}.frow>summary .fmeta{grid-column:2}.frow>summary .ftitle{grid-column:1/-1}.fbody{padding-left:14px}.card dl div{grid-template-columns:1fr;gap:0}}
@media print{.nav,.filters,.close{display:none}body{background:#fff}.top{background:#fff}section{break-inside:auto}.card,.frow{break-inside:avoid}}
"""

JS = r"""
(function(){
var D=JSON.parse(document.getElementById('data').textContent),F=D.findings,C=D.claims,byId={},cById={};
F.forEach(function(f){byId[f.id]=f});C.forEach(function(c){cById[c.id]=c});
function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
function slug(s){return s.toLowerCase().replace(/[^a-z]+/g,'-')}
function label(s){return String(s).replace(/_/g,' ')}
function block(parent,head,text){if(!text)return;parent.appendChild(el('h4','',head));parent.appendChild(el('p','',text))}
function details(f){
  var b=el('div','fbody');
  if(f.g){var g=el('p');g.appendChild(el('span','pill p-'+slug(f.p),f.p));g.appendChild(document.createTextNode(' '+f.g));b.appendChild(g)}
  block(b,'Observed',f.obs);block(b,'Inferred',f.inf);
  if(f.ev.length){b.appendChild(el('h4','','Evidence'));f.ev.forEach(function(e){var q=el('div','quote');q.appendChild(el('small','',e.file));q.appendChild(document.createTextNode(e.quote));b.appendChild(q)})}
  if(f.urls.length){b.appendChild(el('h4','','Sample URLs'+(f.n?' ('+f.n+' in scope)':'')));var ul=el('ul');f.urls.forEach(function(u){var li=el('li');
    if(/^https?:\/\//.test(u)){var a=el('a','',u);a.href=u;a.target='_blank';a.rel='noopener noreferrer';li.appendChild(a)}else li.textContent=u;ul.appendChild(li)});b.appendChild(ul)}
  if(f.missing.length)block(b,'Data missing',f.missing.join(', '));
  if(f.conflict.length)block(b,'Conflicts with',f.conflict.join(', '));
  var t=el('div','tags');
  [['fix state',f.st],['who',f.who],['agent',f.agent],['type',label(f.type)],['area',f.area],['step',label(f.step)],['scope',label(f.scope)],['audience',f.aud.join(', ')],
   ['confidence',f.conf],['selector',f.sel],['research',f.refs.join(', ')],['cause',f.cause],['quotes',label(f.qc)]].forEach(function(p){
    if(p[1])t.appendChild(el('span','tag',p[0]+': '+p[1]))});
  b.appendChild(t);return b}
function row(f){
  var d=el('details','frow');d.id=f.id;var s=el('summary');
  s.appendChild(el('span','fid',f.id.slice(2)));var pw=el('span');pw.appendChild(el('span','pill p-'+slug(f.p),f.p));s.appendChild(pw);
  var tt=el('span','ftitle',f.title+' ');tt.appendChild(el('span','pill s-'+f.st.split(',')[0].replace(/ /g,'-'),f.st));s.appendChild(tt);s.appendChild(el('span','fmeta',label(f.type)+' · '+f.agent+' · '+f.conf));
  d.appendChild(s);d.addEventListener('toggle',function(){if(d.open&&d.children.length<2)d.appendChild(details(f))});return d}
var sel={p:['Priority',D.priorities],st:['Fix state',['live','partly live','built, not live','planned','open','skipped','not planned','strength']],type:['Type'],area:['Area'],step:['Funnel step'],agent:['Agent'],conf:['Confidence',['high','medium','low']]};
var key={p:'p',st:'st',type:'type',area:'area',step:'step',agent:'agent',conf:'conf'};
Object.keys(sel).forEach(function(k){
  var s=document.getElementById('f-'+k),vals=sel[k][1]||Array.from(new Set(F.map(function(f){return f[key[k]]}))).sort();
  var o=el('option','',sel[k][0]+': all');o.value='';s.appendChild(o);
  vals.forEach(function(v){var n=F.filter(function(f){return f[key[k]]===v}).length;if(!n)return;var o=el('option','',label(v)+' ('+n+')');o.value=v;s.appendChild(o)});
  s.addEventListener('change',draw)});
var q=document.getElementById('q'),list=document.getElementById('list'),count=document.getElementById('count');
q.addEventListener('input',draw);
document.getElementById('reset').addEventListener('click',function(){q.value='';Object.keys(sel).forEach(function(k){document.getElementById('f-'+k).value=''});draw()});
F.forEach(function(f){f._t=(f.id+' '+f.title+' '+f.obs+' '+f.inf+' '+f.g+' '+f.urls.join(' ')+' '+f.cause).toLowerCase()});
var order={};D.priorities.forEach(function(p,i){order[p]=i});
function draw(){
  var terms=q.value.toLowerCase().split(/\s+/).filter(Boolean),flt={};
  Object.keys(sel).forEach(function(k){flt[k]=document.getElementById('f-'+k).value});
  var hit=F.filter(function(f){
    for(var k in flt)if(flt[k]&&f[key[k]]!==flt[k])return false;
    return terms.every(function(t){return f._t.indexOf(t)>-1})});
  hit.sort(function(a,b){return order[a.p]-order[b.p]||a.id.localeCompare(b.id)});
  list.textContent='';hit.forEach(function(f){list.appendChild(row(f))});
  count.textContent=hit.length+' of '+F.length+' findings';
  if(!hit.length)list.appendChild(el('p','count','  No finding matches these filters.'))}
draw();
var dlg=document.getElementById('dlg'),body=document.getElementById('dlgbody');
dlg.querySelector('.close').addEventListener('click',function(){dlg.close()});
dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a.ref');if(!a)return;e.preventDefault();body.textContent='';
  if(a.dataset.f){var f=byId[a.dataset.f];body.appendChild(el('span','fid',f.id+' · '+label(f.type)+' · '+f.agent));body.appendChild(el('h3','',f.title));body.appendChild(details(f))}
  else{var c=cById[a.dataset.x];body.appendChild(el('span','fid','Counter-check '+c.id));body.appendChild(el('h3','',c.field));var b=el('div','fbody');
    block(b,'Where',c.where);block(b,'Claimed',c.claimed);block(b,'Measured blind',c.measured);block(b,'Verdict',c.verdict);block(b,'Note',c.note);body.appendChild(b)}
  dlg.showModal()});
})();
"""

if __name__ == "__main__":
    main()
