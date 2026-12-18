#!/usr/bin/env python3
"""merge.py: validate the findings of all agents, check their quotes, group them by cause.

Reads   ROOT/findings/*.jsonl      one file per agent, one JSON object per line
        ROOT/coverage/<AGENT>.csv  url, checked, finding ids
Writes  ROOT/findings.jsonl        valid findings, global ids F-0001..., quote check result
        ROOT/clusters.md           findings grouped by cause_key
        ROOT/merge-report.md       per agent counts, every rejection and quote problem with its reason
ROOT is the scan folder (default: $FR_SEO_DATA). Evidence paths are resolved against
ROOT first, then against the parent of ROOT (the .plan folder); an absolute path must lie under that
parent. Nothing else is read or written. Safe to run again: every output is rebuilt from the inputs.
Schema: section 9 of deep-scan-plan.md. Exit code is 0 even when lines are rejected.
"""
import argparse
import csv
import datetime
import functools
import glob
import json
import os
import re
import sys
import unicodedata
from collections import OrderedDict

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common

ENUMS = OrderedDict([
    ("type", ("defect", "opportunity", "risk", "strength", "question", "data_gap", "conflict")),
    ("area", ("technical", "content", "conversion", "offsite", "measurement", "demand", "serp",
              "peers", "ai")),
    ("funnel_step", ("follow", "give_once", "long_term", "none")),
    ("scope", ("site", "template", "page_type", "page")),
    ("confidence", ("high", "medium", "low")),
    ("fix_status", ("none", "planned", "live_verified", "live_unverified", "regressed",
                    "not_applicable")),
])
REQUIRED = ("local_id", "title", "type", "area", "cause_key", "funnel_step", "audiences", "scope",
            "url_count", "evidence", "observed", "confidence")
OPTIONAL_DEFAULTS = OrderedDict([
    ("url_selector", None), ("urls_sample", []), ("inferred", None), ("snapshot", None),
    ("data_used", []), ("data_missing", []), ("research_refs", []), ("fix_id", None),
    ("fix_status", "none"), ("verification", {"by": None, "result": "not_checked", "date": None}),
])
NO_EVIDENCE_OK = ("question", "data_gap")
TRUE_VALUES = ("yes", "true", "1", "y", "x")
SAMPLE_WARN = 10   # a non-page finding with more sample URLs than this gets a warning

QUOTE_MAP = {ord(c): "'" for c in "‘’‚‛′ʼ"}
QUOTE_MAP.update({ord(c): '"' for c in "“”„‟″"})


def norm_text(text):
    """Whitespace collapsed to single spaces, Unicode quotes made plain, NFC."""
    text = unicodedata.normalize("NFC", text).translate(QUOTE_MAP)
    return " ".join(text.split())


def natural_key(text):
    return [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", str(text))]


# ---------------------------------------------------------------- reading

def read_findings(path):
    """Yield (line_number, object_or_None, error_or_None) per non-blank line."""
    with open(path, "rb") as fh:
        for n, raw in enumerate(fh, start=1):
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError as exc:
                yield n, None, "invalid JSON (%s)" % exc
                continue
            if not isinstance(obj, dict):
                yield n, None, "line is not a JSON object"
                continue
            yield n, obj, None


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def str_list(v):
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


def validate(obj):
    """Return (errors, warnings) for one finding."""
    errs, warns = [], []
    for key in REQUIRED:
        if key not in obj:
            errs.append("missing required field '%s'" % key)
    for key, allowed in ENUMS.items():
        if key in obj and obj[key] not in allowed:
            errs.append("%s=%r is not one of: %s" % (key, obj[key], " | ".join(allowed)))
    for key in ("local_id", "title", "cause_key", "observed"):
        if key in obj and (not isinstance(obj[key], str) or not obj[key].strip()):
            errs.append("'%s' must be a non-empty string" % key)
    ck = obj.get("cause_key")
    if isinstance(ck, str) and ck.strip() and not ck.startswith("new:"):
        if not re.match(r"^[^@:\s]+@[^:\s]+:\S+$", ck):
            errs.append("cause_key %r must look like <rule>@<scope>:<selector> or new:<rule>" % ck)
    elif isinstance(ck, str) and ck == "new:":
        errs.append("cause_key 'new:' needs a rule name after the colon")
    if "audiences" in obj and not str_list(obj["audiences"]):
        errs.append("'audiences' must be a list of strings")
    if "url_count" in obj and obj["url_count"] is not None and \
            (not is_int(obj["url_count"]) or obj["url_count"] < 0):
        errs.append("'url_count' must be an integer >= 0, or null when no URLs are counted")
    if "inferred" in obj and obj["inferred"] is not None and not isinstance(obj["inferred"], str):
        errs.append("'inferred' must be a string or null")
    for key in ("urls_sample", "data_used", "data_missing", "research_refs"):
        if key in obj and not str_list(obj[key]):
            errs.append("'%s' must be a list of strings" % key)
    for key in ("url_selector", "snapshot", "fix_id"):
        if key in obj and obj[key] is not None and not isinstance(obj[key], str):
            errs.append("'%s' must be a string or null" % key)
    if "verification" in obj and not isinstance(obj["verification"], dict):
        errs.append("'verification' must be an object")
    ev = obj.get("evidence")
    if "evidence" in obj:
        if not isinstance(ev, list):
            errs.append("'evidence' must be a list of {file, quote}")
        else:
            for i, item in enumerate(ev):
                if not isinstance(item, dict):
                    errs.append("evidence[%d] must be an object {file, quote}" % i)
                    continue
                if not isinstance(item.get("file"), str) or not item["file"].strip():
                    errs.append("evidence[%d] needs a 'file' (path relative to the data root)" % i)
                if absence(item):
                    continue
                if not isinstance(item.get("quote"), str) or not norm_text(item["quote"]):
                    errs.append("evidence[%d] needs a non-empty 'quote' (for the absence of something, "
                                "set \"kind\": \"absence\" and quote null)" % i)
            if not ev and obj.get("type") not in NO_EVIDENCE_OK and obj.get("type") in ENUMS["type"]:
                errs.append("type '%s' needs at least one evidence item (only question and data_gap "
                            "may have none)" % obj.get("type"))
    if obj.get("scope") in ("site", "template", "page_type") and isinstance(obj.get("urls_sample"), list) \
            and len(obj["urls_sample"]) > SAMPLE_WARN:
        warns.append("scope=%s lists %d sample URLs; give a selector and about 3 samples"
                     % (obj["scope"], len(obj["urls_sample"])))
    return errs, warns


def absence(item):
    return item.get("kind") == "absence" or item.get("quote_kind") == "absence"


# ---------------------------------------------------------------- quote check

class Evidence:
    def __init__(self, root):
        self.root = os.path.realpath(root)
        self.parent = os.path.dirname(self.root)

    def under(self, path):
        return path == self.parent or path.startswith(self.parent + os.sep)

    def resolve(self, rel):
        """Existing file path, or (None, reason). ".." is resolved by name, so a symlink inside the
        tree is fine but a path that climbs out of the parent folder is refused. An absolute path
        counts as under the parent by its own name or by its real path (/tmp is /private/tmp)."""
        cands = [rel] if os.path.isabs(rel) else [os.path.join(self.root, rel),
                                                  os.path.join(self.parent, rel)]
        outside = False
        for c in cands:
            path = os.path.normpath(c)
            if not (self.under(path) or self.under(os.path.realpath(path))):
                outside = True
                continue
            if os.path.isfile(path):
                return path, None
        if outside:
            return None, "path is outside %s" % self.parent
        return None, "file not found (looked in %s and %s)" % (self.root, self.parent)

    @functools.lru_cache(maxsize=48)
    def text(self, real):
        with open(real, "rb") as fh:
            return norm_text(fh.read().decode("utf-8", errors="replace"))

    def check(self, finding):
        """Return (status, problems). status: all_found | some_missing | file_missing | no_evidence."""
        ev = finding.get("evidence") or []
        if not ev:
            return "no_evidence", []
        problems, missing_file, missing_quote = [], 0, 0
        for i, item in enumerate(ev):
            real, why = self.resolve(item["file"])
            if real is None:
                missing_file += 1
                problems.append({"index": i, "file": item["file"], "quote": item.get("quote"),
                                 "reason": why})
                continue
            if absence(item):
                continue
            if norm_text(item["quote"]) not in self.text(real):
                missing_quote += 1
                problems.append({"index": i, "file": item["file"], "quote": item["quote"],
                                 "reason": "quote not found in the file (after whitespace and quote "
                                           "normalising)"})
        if not problems:
            return "all_found", problems
        if missing_file == len(ev):
            return "file_missing", problems
        return "some_missing", problems


# ---------------------------------------------------------------- coverage

def read_coverage(path):
    """Return dict rows, checked, unique_urls, problem."""
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        table = [r for r in csv.reader(fh) if any(c.strip() for c in r)]
    out = {"rows": 0, "checked": 0, "unique_urls": 0, "problem": None}
    if not table:
        out["problem"] = "empty file"
        return out
    head = [c.strip().lower() for c in table[0]]
    if head and head[0].startswith("http"):
        head, body = ["url", "checked", "finding ids"], table  # no header row
    else:
        body = table[1:]
    if "checked" not in head:
        out["problem"] = "no 'checked' column in the header: %s" % ",".join(head)
        out["rows"] = len(body)
        return out
    ci, ui = head.index("checked"), (head.index("url") if "url" in head else 0)
    urls = set()
    for r in body:
        out["rows"] += 1
        if ci < len(r) and r[ci].strip().lower() in TRUE_VALUES:
            out["checked"] += 1
        if ui < len(r):
            urls.add(r[ui].strip())
    out["unique_urls"] = len(urls)
    return out


# ---------------------------------------------------------------- main merge

def short(text, n=140):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n - 3] + "..."


def esc(text):
    return str(text).replace("|", "\\|")


def run(root):
    findings_dir, cov_dir = os.path.join(root, "findings"), os.path.join(root, "coverage")
    ev = Evidence(root)
    agents = OrderedDict()   # agent -> stats
    valid = []               # finding dicts with "agent"

    def stats(agent):
        return agents.setdefault(agent, {"lines": 0, "valid": 0, "rejected": [], "warnings": [],
                                         "quote_problems": [], "coverage": None, "has_findings": False,
                                         "has_coverage": False})

    for path in sorted(glob.glob(os.path.join(findings_dir, "*.jsonl"))):
        agent = os.path.basename(path)[:-len(".jsonl")]
        st = stats(agent)
        st["has_findings"] = True
        seen_ids = {}
        for n, obj, err in read_findings(path):
            st["lines"] += 1
            if err:
                st["rejected"].append({"line": n, "local_id": None, "reasons": [err]})
                continue
            errs, warns = validate(obj)
            lid = obj.get("local_id") if isinstance(obj.get("local_id"), str) else None
            if lid and lid in seen_ids and not errs:
                errs.append("local_id %r already used on line %d of this file" % (lid, seen_ids[lid]))
            if errs:
                st["rejected"].append({"line": n, "local_id": lid, "reasons": errs})
                continue
            seen_ids[lid] = n
            for w in warns:
                st["warnings"].append("line %d (%s): %s" % (n, lid, w))
            obj["_line"] = n
            obj["agent"] = agent
            valid.append(obj)

    valid.sort(key=lambda f: (f["agent"], natural_key(f["local_id"]), f["_line"]))
    out_findings = []
    for i, f in enumerate(valid, start=1):
        status, problems = ev.check(f)
        rec = OrderedDict([("id", "F-%04d" % i), ("agent", f["agent"])])
        for k, v in f.items():
            if k not in ("agent", "_line"):
                rec[k] = v
        for k, default in OPTIONAL_DEFAULTS.items():
            if k not in rec:
                rec[k] = json.loads(json.dumps(default))
        rec["quote_check"] = status
        if problems:
            rec["verification"] = {"by": "merge.py", "result": "quote_not_found"}
            agents[f["agent"]]["quote_problems"].append(
                {"id": rec["id"], "local_id": f["local_id"], "line": f["_line"], "status": status,
                 "problems": problems})
        agents[f["agent"]]["valid"] += 1
        out_findings.append(rec)

    # conflicts: same cause_key, different observed
    by_key = OrderedDict()
    for rec in out_findings:
        by_key.setdefault(rec["cause_key"], []).append(rec)
    conflicts = []
    for key, items in by_key.items():
        variants = OrderedDict()
        for rec in items:
            variants.setdefault(norm_text(rec["observed"]), []).append(rec["id"])
        if len(variants) > 1:
            conflicts.append(key)
            for rec in items:
                rec["conflict_with"] = [o["id"] for o in items
                                        if norm_text(o["observed"]) != norm_text(rec["observed"])]

    # coverage
    for path in sorted(glob.glob(os.path.join(cov_dir, "*.csv"))):
        agent = os.path.basename(path)[:-len(".csv")]
        st = stats(agent)
        st["has_coverage"] = True
        st["coverage"] = read_coverage(path)

    return agents, out_findings, by_key, conflicts


# ---------------------------------------------------------------- writing

def write_clusters(path, by_key, conflicts, total, rejected):
    lines = ["# Clusters by cause_key", "",
             "Built by merge.py on %s. %d valid findings in %d clusters; %d lines rejected "
             "(see merge-report.md). Rebuilt on every run." % (datetime.date.today().isoformat(), total,
                                                               len(by_key), rejected), ""]
    new = [k for k in by_key if k.startswith("new:")]
    regular = [k for k in by_key if not k.startswith("new:")]
    lines += ["## Conflicts (same cause_key, different observed)", ""]
    if conflicts:
        for key in sorted(conflicts):
            lines.append("- `%s`: %s" % (key, ", ".join(r["id"] for r in by_key[key])))
    else:
        lines.append("None.")
    lines.append("")

    def max_count(items):
        known = [r["url_count"] for r in items if r["url_count"] is not None]
        return max(known) if known else "null"

    def block(key):
        items = by_key[key]
        agents = sorted({r["agent"] for r in items})
        auds = sorted({a for r in items for a in r["audiences"]})
        counts = ", ".join("%s=%s" % (r["id"], "null" if r["url_count"] is None else r["url_count"])
                           for r in items)
        types = sorted({r["type"] for r in items})
        scopes = sorted({r["scope"] for r in items})
        steps = sorted({r["funnel_step"] for r in items})
        out = ["### `%s`" % key, "",
               "- findings: %s" % ", ".join(r["id"] for r in items),
               "- agents: %s" % ", ".join(agents),
               "- type: %s" % ", ".join(types),
               "- scope: %s" % ", ".join(scopes),
               "- url_count: %s (%s)" % (max_count(items), counts),
               "- funnel step: %s" % ", ".join(steps),
               "- audiences: %s" % (", ".join(auds) if auds else "none")]
        if key in conflicts:
            out.append("- **CONFLICT**: the findings give a different `observed`:")
            for r in items:
                out.append("  - %s (%s): %s" % (r["id"], r["agent"], short(r["observed"], 300)))
        bad = [r["id"] for r in items if r["quote_check"] not in ("all_found", "no_evidence")]
        if bad:
            out.append("- quote problem in: %s" % ", ".join(bad))
        out.append("- titles:")
        for r in items:
            out.append("  - %s (%s, %s): %s" % (r["id"], r["agent"], r["local_id"], short(r["title"], 200)))
        out.append("")
        return out

    lines += ["## Clusters", ""]
    if regular:
        for key in sorted(regular):
            lines += block(key)
    else:
        lines += ["None.", ""]
    lines += ["## Proposed new keys (start with `new:`, synthesis normalises them)", ""]
    if new:
        for key in sorted(new):
            lines += block(key)
    else:
        lines += ["None.", ""]
    common.write_atomic(path, "\n".join(lines).rstrip() + "\n")


def write_report(path, agents, total, rejected_total, qp_total, root):
    L = ["# Merge report", "",
         "Built by merge.py on %s from `%s`. An agent repairs its own file from the lists below, "
         "then merge.py runs again." % (datetime.date.today().isoformat(), root), "",
         "Totals: %d valid findings, %d rejected lines, %d findings with a quote problem." %
         (total, rejected_total, qp_total), "",
         "## Per agent", "",
         "| agent | lines | valid | rejected | quote problems | coverage rows | checked | checked % |",
         "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for a, st in agents.items():
        cov = st["coverage"]
        if cov is None:
            cells = ["no file", "", ""]
        else:
            pct = "%.0f%%" % (100.0 * cov["checked"] / cov["rows"]) if cov["rows"] else "n/a"
            cells = [str(cov["rows"]), str(cov["checked"]), pct]
        findings_cell = str(st["lines"]) if st["has_findings"] else "no file"
        L.append("| %s | %s | %d | %d | %d | %s |" % (a, findings_cell, st["valid"], len(st["rejected"]),
                                                      len(st["quote_problems"]), " | ".join(cells)))
    if not agents:
        L.append("| (no findings or coverage files found) | | | | | | | |")
    L += ["", "A quote problem means: some quote not in its file, or a file missing. The finding is kept "
          "and marked `quote_not_found` in findings.jsonl.", "", "## Rejections", ""]
    any_rej = False
    for a, st in agents.items():
        for r in st["rejected"]:
            any_rej = True
            L.append("- **%s** line %d%s:" % (a, r["line"], " (%s)" % r["local_id"] if r["local_id"] else ""))
            for reason in r["reasons"]:
                L.append("  - %s" % reason)
    if not any_rej:
        L.append("None.")
    L += ["", "## Quote problems", ""]
    any_q = False
    for a, st in agents.items():
        for q in st["quote_problems"]:
            any_q = True
            L.append("- **%s** %s (local_id %s, line %d): %s" % (a, q["id"], q["local_id"], q["line"],
                                                                 q["status"]))
            for p in q["problems"]:
                L.append("  - evidence[%d] `%s`: %s%s" % (
                    p["index"], p["file"], p["reason"],
                    "; quote: `%s`" % short(p["quote"], 120) if p["quote"] else ""))
    if not any_q:
        L.append("None.")
    L += ["", "## Warnings", ""]
    any_w = False
    for a, st in agents.items():
        msgs = list(st["warnings"])
        if st["has_coverage"] and not st["has_findings"]:
            msgs.append("coverage file without findings file (a run with zero findings must write an "
                        "empty findings file)")
        if st["has_findings"] and not st["has_coverage"]:
            msgs.append("findings file without coverage file")
        if st["coverage"] and st["coverage"]["problem"]:
            msgs.append("coverage: " + st["coverage"]["problem"])
        if st["coverage"] and st["coverage"]["rows"] != st["coverage"]["unique_urls"] and \
                not st["coverage"]["problem"]:
            msgs.append("coverage has %d rows but %d distinct URLs" %
                        (st["coverage"]["rows"], st["coverage"]["unique_urls"]))
        for m in msgs:
            any_w = True
            L.append("- **%s**: %s" % (a, m))
    if not any_w:
        L.append("None.")
    common.write_atomic(path, "\n".join(L).rstrip() + "\n")


def main():
    ap = argparse.ArgumentParser(
        description="Validate findings/*.jsonl, check quotes against the evidence files, assign global "
                    "ids F-0001..., group by cause_key, count coverage. Writes findings.jsonl, "
                    "clusters.md and merge-report.md in ROOT. Exit code 0 even with rejections.",
        epilog="Required fields: %s. Optional (filled with a default): %s. Enumerations: %s. "
               "Evidence quote: found after whitespace and Unicode-quote normalising; an item with "
               "\"kind\": \"absence\" and no quote only needs an existing file. question and data_gap may "
               "have no evidence; every other type needs some." % (
                   ", ".join(REQUIRED), ", ".join(OPTIONAL_DEFAULTS),
                   "; ".join("%s: %s" % (k, "|".join(v)) for k, v in ENUMS.items())))
    ap.add_argument("--root", default=common.SCAN, metavar="DIR",
                    help="scan folder with findings/ and coverage/ (default: %s). Evidence paths are "
                         "relative to DIR or to its parent; absolute paths must lie under the parent. "
                         "Use another DIR for a test." % common.SCAN)
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        sys.exit("--root %s is not a folder" % root)

    agents, findings, by_key, conflicts = run(root)
    total = len(findings)
    rejected = sum(len(s["rejected"]) for s in agents.values())
    qp = sum(len(s["quote_problems"]) for s in agents.values())

    text = "".join(json.dumps(f, ensure_ascii=False) + "\n" for f in findings)
    common.write_atomic(os.path.join(root, "findings.jsonl"), text)
    write_clusters(os.path.join(root, "clusters.md"), by_key, conflicts, total, rejected)
    write_report(os.path.join(root, "merge-report.md"), agents, total, rejected, qp, root)
    covered = sum(1 for s in agents.values() if s["coverage"])
    print("merge: %d agents, %d valid findings, %d rejected lines, %d quote problems, %d clusters, "
          "%d conflicts, %d coverage files" % (len(agents), total, rejected, qp, len(by_key),
                                               len(conflicts), covered))


if __name__ == "__main__":
    main()
