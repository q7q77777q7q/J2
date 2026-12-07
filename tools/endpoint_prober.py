#!/usr/bin/env python3
"""endpoint_prober.py — verify SHADOW endpoints (internal web surface / live leads).

Probes candidate endpoints (default: the internal vimeo.com/api/v3/* mirror set)
with the bespoke JWT scheme, classifies responses, and updates lifecycle
confidence. Read-only: GET requests only.

Usage:
  python3 endpoint_prober.py --jwt "$JWT" [--base https://vimeo.com/api/v3] [--paths /me /me/videos ...]
"""
import argparse, json, sys

import requests  # pip install requests

DEFAULT_PATHS = ["/me", "/me/videos", "/me/feed", "/me/likes", "/me/followers",
                 "/me/followings", "/me/albums", "/me/projects", "/me/preferences",
                 "/me/notifications"]


def classify(status):
    return {200: "EXISTS", 301: "REDIRECT", 400: "EXISTS (validation error — fields oracle)",
            401: "EXISTS (auth scheme required)", 403: "EXISTS (forbidden)",
            404: "ABSENT", 405: "EXISTS (method not allowed)", 429: "EXISTS (rate limited)",
            460: "EXISTS (Cloudflare)", 999: "CLOUDFLARE_GATE"}.get(status, "UNKNOWN(%d)" % status)


def probe(base, path, jwt):
    headers = {"Authorization": "jwt " + jwt,
               "Accept": "application/vnd.vimeo.*+json;version=3.4",
               "vimeo-page": "/home", "referer": "https://vimeo.com/home"}
    try:
        r = requests.get(base.rstrip("/") + path, params={"fields": "uri"},
                         headers=headers, timeout=30)
        return {"path": path, "status": r.status_code, "classification": classify(r.status_code),
                "server": r.headers.get("server", ""), "cf_ray": bool(r.headers.get("cf-ray")),
                "body_head": r.text[:160]}
    except Exception as ex:
        return {"path": path, "status": None, "classification": "ERROR", "error": str(ex)[:200]}


def main():
    ap = argparse.ArgumentParser(description="Vimeo shadow endpoint prober (read-only GET)")
    ap.add_argument("--jwt", required=True)
    ap.add_argument("--base", default="https://vimeo.com/api/v3")
    ap.add_argument("--paths", nargs="*", default=DEFAULT_PATHS)
    a = ap.parse_args()
    results = [probe(a.base, p, a.jwt) for p in a.paths]
    print(json.dumps({"base": a.base, "results": results}, indent=2, ensure_ascii=False))
    for r in results:
        print("%-40s %s" % (r["path"], r["classification"]), file=sys.stderr)


if __name__ == "__main__":
    main()
