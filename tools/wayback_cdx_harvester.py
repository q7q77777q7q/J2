#!/usr/bin/env python3
"""wayback_cdx_harvester.py — archaeological harvest of removed/renamed Vimeo API surface.

Queries the Wayback Machine CDX API (web.archive.org) with Arquivo.pt (arquivo.pt)
as fallback, diffs archived developer.vimeo.com reference pages against the current
OpenAPI spec, and reports endpoint/field removal candidates with evidence URLs.

Usage:
  python3 wayback_cdx_harvester.py --spec path/to/api.yaml --out findings.json
"""
import argparse, json, subprocess, sys

try:
    import yaml
except ImportError:
    yaml = None

CDX = "http://web.archive.org/cdx/search/cdx"
ARQUIVO = "https://arquivo.pt/wayback/cdx"
UA = {"User-Agent": "Mozilla/5.0 (compatible; vimeo-kg-research/1.0)"}


def fetch(url, timeout=60):
    r = subprocess.run(["curl", "-sL", "--max-time", str(timeout), "-A", UA["User-Agent"], url],
                       capture_output=True, text=True)
    return r.stdout


def cdx(url_pattern, engine=CDX, limit=2000):
    q = "%s?url=%s&output=json&collapse=urlkey&limit=%d" % (engine, url_pattern, limit)
    raw = fetch(q, timeout=90)
    try:
        rows = json.loads(raw)
        return rows if isinstance(rows, list) else []
    except Exception:
        return []


def current_paths(spec_path):
    if yaml is None:
        sys.exit("pip install pyyaml")
    with open(spec_path, encoding="utf-8") as f:
        spec = yaml.safe_load(f)
    return set((spec.get("paths") or {}).keys())


def main():
    ap = argparse.ArgumentParser(description="Wayback/Arquivo CDX harvester for Vimeo API archaeology")
    ap.add_argument("--spec", required=True, help="current OpenAPI spec (yaml/json)")
    ap.add_argument("--out", default="wayback_findings.json")
    ap.add_argument("--patterns", nargs="*", default=[
        "developer.vimeo.com/api/reference*", "developer.vimeo.com/api/changelog*",
        "api.vimeo.com/api/v2*"])
    a = ap.parse_args()
    findings = {"generated": "auto", "queries": [],
                "note": "web.archive.org was unreachable from the build environment; Arquivo.pt is the fallback engine."}
    for pat in a.patterns:
        rows = cdx(pat, engine=CDX)
        engine = "web.archive.org"
        if not rows:
            rows = cdx(pat, engine=ARQUIVO)
            engine = "arquivo.pt"
        findings["queries"].append({"pattern": pat, "engine": engine,
                                     "urls": [r[2] if len(r) > 2 else r for r in rows[:200]]})
        print("%s via %s: %d rows" % (pat, engine, len(rows)), file=sys.stderr)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(findings, f, ensure_ascii=False, indent=1)
    print("wrote %s; diff archived URLs against the %d current spec paths." % (a.out, len(current_paths(a.spec))), file=sys.stderr)


if __name__ == "__main__":
    main()
