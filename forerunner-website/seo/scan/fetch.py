#!/usr/bin/env python3
"""Fetch one URL and show the evidence: every redirect hop, the headers, the raw body.

Redirects are followed BY HAND (urllib never follows them), at most 10 hops.
The raw body is saved unchanged. A JSON report goes to stdout.

Also used as a library by crawl.py (request_once, follow, save_body).
Standard library only. GET and HEAD only. No cookie is ever sent or kept.
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from urllib.parse import urljoin, urldefrag

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))  # also works under python3 -I
import common

USER_AGENT = "Mozilla/5.0 (compatible; site-audit)"
MAX_HOPS = 10
TIMEOUT = 30
MAX_BYTES = 50 * 1024 * 1024
REDIRECT_CODES = (301, 302, 303, 307, 308)
DEFAULT_OUT = os.path.join(common.SCAN, "fetch")  # $FR_SEO_DATA/fetch


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Return None so urllib raises HTTPError for a 3xx instead of following it."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _opener():
    # No HTTPCookieProcessor: no cookie is stored or sent.
    return urllib.request.build_opener(_NoRedirect)


def headers_to_dict(pairs):
    """Header pairs to a dict. A repeated header becomes a list."""
    out = {}
    for name, value in pairs:
        key = name.lower()
        if key in out:
            if not isinstance(out[key], list):
                out[key] = [out[key]]
            out[key].append(value)
        else:
            out[key] = value
    return out


def request_once(url, method="GET", timeout=TIMEOUT, max_bytes=MAX_BYTES):
    """One request, no redirect. Returns a dict: status, headers, body, truncated, error."""
    req = urllib.request.Request(url, method=method, headers={
        "User-Agent": USER_AGENT,
        "Accept": "*/*",
        "Accept-Encoding": "identity",  # so the body is the raw body
    })
    result = {"status": 0, "headers": {}, "body": b"", "truncated": False, "error": None}
    try:
        resp = _opener().open(req, timeout=timeout)
    except urllib.error.HTTPError as exc:  # 3xx, 4xx, 5xx: still a response
        resp = exc
    except Exception as exc:  # DNS, TLS, timeout, reset
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result
    try:
        result["status"] = resp.getcode()
        result["headers"] = headers_to_dict(resp.headers.items())
        if method != "HEAD":
            data = resp.read(max_bytes + 1)
            if len(data) > max_bytes:
                data, result["truncated"] = data[:max_bytes], True
            result["body"] = data
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        resp.close()
    return result


def follow(url, method="GET", max_hops=MAX_HOPS, before_request=None, on_response=None,
           next_url=None, allow=None, lookup=None):
    """Request url and follow redirects by hand.

    Hooks (all optional, used by crawl.py):
      before_request()       called before every request (rate limit)
      on_response(url, st)   called after every response; may raise to abort
      next_url(url)          rewrite a redirect target (for example drop the query)
      allow(url)             return a reason string to stop before requesting url
      lookup(url)            return a finished result for url to reuse (no request)

    Returns: requested, hops [{url, status, location}], final_url, status, headers, body,
    truncated, stopped (None or a reason), error, cached (a lookup result or None).
    """
    hops, visited, current = [], set(), url
    res = {"requested": url, "hops": hops, "final_url": url, "status": 0, "headers": {},
           "body": b"", "truncated": False, "stopped": None, "error": None, "cached": None}
    while True:
        visited.add(current)
        r = request_once_hook(current, method, before_request)
        hop = {"url": current, "status": r["status"], "location": None}
        hops.append(hop)
        res.update(final_url=current, status=r["status"], headers=r["headers"],
                   body=r["body"], truncated=r["truncated"], error=r["error"])
        if on_response:
            on_response(current, r["status"] if not r["error"] else -1)
        loc = r["headers"].get("location")
        if r["status"] not in REDIRECT_CODES or not loc or r["error"]:
            return res
        target = urldefrag(urljoin(current, loc if isinstance(loc, str) else loc[0]))[0]
        hop["location"] = target
        if next_url:
            target = next_url(target)
        if len(hops) >= max_hops:
            res["stopped"] = "too-many-redirects"
            return res
        if target in visited:
            res["stopped"] = "redirect-loop"
            return res
        reason = allow(target) if allow else None
        if reason:
            res.update(final_url=target, stopped=reason)
            return res
        cached = lookup(target) if lookup else None
        if cached:
            res.update(final_url=cached["final_url"], status=cached["status"],
                       headers={}, body=b"", cached=cached)
            hops.extend(cached["hops"])
            return res
        current = target


def request_once_hook(url, method, before_request):
    if before_request:
        before_request()
    return request_once(url, method)


def is_html(headers):
    ctype = str(headers.get("content-type", "")).lower()
    return "html" in ctype


def save_body(out_dir, final_url, body, headers):
    """Save the raw body as <sha1 of url>.html or .bin. Returns the path."""
    name = hashlib.sha1(final_url.encode("utf-8")).hexdigest()
    path = os.path.join(out_dir, name + (".html" if is_html(headers) else ".bin"))
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(body)
    return os.path.abspath(path)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Fetch one URL. Follows redirects by hand (max 10 hops), saves the "
                    "raw body unchanged and prints a JSON report: requested URL, each hop "
                    "(url, status, Location), final URL, final status, response headers, "
                    "bytes, sha256 and the path of the saved body.")
    ap.add_argument("url", help="the URL to fetch (GET)")
    ap.add_argument("--out", default=DEFAULT_OUT,
                    help="directory for the saved body (default: $FR_SEO_DATA/fetch)")
    args = ap.parse_args(argv)

    res = follow(args.url)
    body = res["body"]
    report = {
        "requested": res["requested"],
        "hops": res["hops"],
        "final_url": res["final_url"],
        "final_status": res["status"],
        "headers": res["headers"],
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "body_path": save_body(args.out, res["final_url"], body, res["headers"]),
        "truncated": res["truncated"],
        "stopped": res["stopped"],
        "error": res["error"],
    }
    json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0 if not res["error"] else 1


if __name__ == "__main__":
    sys.exit(main())
