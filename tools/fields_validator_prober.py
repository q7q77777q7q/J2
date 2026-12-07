#!/usr/bin/env python3
"""fields_validator_prober.py — Vimeo schema-enumeration oracle.

Vimeo endpoints validate the `fields` partial-response parameter. Sending an
invalid field name (e.g. `aab`) returns a 400 whose message enumerates valid
fields. This tool mechanizes that oracle for schema discovery.

Works against:
  - public API  https://api.vimeo.com  (Authorization: bearer <token>)
  - internal web surface https://vimeo.com/api/v3/* (Authorization: jwt <token>)

Usage:
  python3 fields_validator_prober.py --base https://vimeo.com/api/v3 --path /me/preferences --jwt "$JWT"
  python3 fields_validator_prober.py --path /me/videos --token "$TOKEN"  # public API
"""
import argparse, json, re, sys

import requests  # pip install requests

ACCEPT = "application/vnd.vimeo.*+json;version=3.4"


def probe(base, path, token=None, jwt=None, garbage="aab"):
    url = base.rstrip("/") + path
    headers = {"Accept": ACCEPT}
    if jwt:
        headers["Authorization"] = "jwt " + jwt
        headers["vimeo-page"] = "/home"
        headers["referer"] = "https://vimeo.com/home"
    else:
        headers["Authorization"] = "bearer " + (token or "")
    r = requests.get(url, params={"fields": garbage}, headers=headers, timeout=30)
    out = {"url": url, "status": r.status_code, "oracle": garbage}
    body = {}
    try:
        body = r.json()
    except Exception:
        out["body"] = r.text[:400]
        return out
    msg = (body.get("developer_message") or body.get("error") or "")
    fields = re.findall(r"'([a-zA-Z0-9_.]+)'", msg)
    if not fields:
        fields = re.findall(r'"([a-zA-Z0-9_.]+)"', msg)
    out["error_code"] = body.get("error_code")
    out["message"] = msg[:600]
    out["valid_fields"] = sorted(set(fields))
    out["invalid_field_echo"] = garbage in msg
    return out


def main():
    ap = argparse.ArgumentParser(description="Vimeo fields-validation oracle prober")
    ap.add_argument("--base", default="https://api.vimeo.com")
    ap.add_argument("--path", required=True)
    ap.add_argument("--token", help="public API bearer token")
    ap.add_argument("--jwt", help="internal web surface JWT")
    ap.add_argument("--garbage", default="aab")
    a = ap.parse_args()
    if not (a.token or a.jwt):
        sys.exit("provide --token (public) or --jwt (internal)")
    res = probe(a.base, a.path, token=a.token, jwt=a.jwt, garbage=a.garbage)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
