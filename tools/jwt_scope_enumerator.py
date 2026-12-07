#!/usr/bin/env python3
"""jwt_scope_enumerator.py — Vimeo JWT scope extractor and enumerator.

Decodes (without verifying) a Vimeo web JWT (HS256), extracts the scopes string,
flags undocumented scopes against the official documented list, and optionally
probes which scopes the token actually holds by calling endpoints that
require specific scopes.

Usage:
  python3 jwt_scope_enumerator.py --jwt "$JWT" [--probe]
"""
import argparse, base64, json, sys

OFFICIAL = ["public", "private", "purchased", "create", "edit", "delete",
            "interact", "stats", "upload", "promo_codes", "video_files"]
# 'email' observed in web JWT payloads but absent from documentation (shadow scope).


def decode(jwt):
    parts = jwt.split(".")
    if len(parts) < 2:
        sys.exit("not a JWT")
    pad = "=" * (-len(parts[1]) % 4)
    payload = base64.urlsafe_b64decode(parts[1] + pad)
    return json.loads(payload)


def probe_token(base, token):
    """Crude probe: /me requires an authenticated token; a 403 implies missing scope."""
    import requests
    r = requests.get(base + "/me", params={"fields": "uri"},
                     headers={"Authorization": "bearer " + token,
                              "Accept": "application/vnd.vimeo.*+json;version=3.4"}, timeout=30)
    return {"status": r.status_code, "body": r.text[:300]}


def main():
    ap = argparse.ArgumentParser(description="Vimeo JWT scope enumerator")
    ap.add_argument("--jwt", required=True)
    ap.add_argument("--probe", action="store_true", help="also probe the public API with the token")
    ap.add_argument("--base", default="https://api.vimeo.com")
    a = ap.parse_args()
    p = decode(a.jwt)
    scopes = (p.get("scopes") or "").split()
    out = {
        "payload_keys": sorted(p.keys()),
        "user_id": p.get("user_id"), "app_id": p.get("app_id"),
        "exp": p.get("exp"), "jti": p.get("jti"),
        "scopes": scopes,
        "undocumented_scopes": [s for s in scopes if s not in OFFICIAL],
        "official_scopes_not_granted": [s for s in OFFICIAL if s not in scopes],
        "note": "web-surface JWTs observed with scheme 'Authorization: jwt <token>' (not Bearer)",
    }
    if a.probe:
        out["probe"] = probe_token(a.base, a.jwt)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
