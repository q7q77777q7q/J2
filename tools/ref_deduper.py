#!/usr/bin/env python3
"""ref_deduper.py — OpenAPI $ref schema deduplicator / structural-merge analyzer.

Vimeo's spec (and mirrors like APIs.guru) can contain structurally identical
schemas under different names. This tool hashes each components.schemas entry
structurally (ignoring descriptions), reports duplicates, and can emit a
deduplicated spec with $ref redirects.

Usage:
  python3 ref_deduper.py --spec spec.json --report duplicates.json [--rewrite deduped.json]
"""
import argparse, hashlib, json, sys

try:
    import yaml
except ImportError:
    yaml = None


def load(path):
    with open(path, encoding="utf-8") as f:
        if path.endswith((".yaml", ".yml")):
            return yaml.safe_load(f)
        return json.load(f)


def structural_hash(node):
    def norm(x):
        if isinstance(x, dict):
            return {k: norm(v) for k, v in sorted(x.items()) if k not in ("description", "title")}
        if isinstance(x, list):
            return sorted((norm(i) for i in x), key=lambda z: json.dumps(z, sort_keys=True))
        return x
    return hashlib.sha256(json.dumps(norm(node), sort_keys=True).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="OpenAPI $ref deduper")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--report", default="schema_duplicates.json")
    ap.add_argument("--rewrite", help="write a deduplicated spec (refs redirected to canonical names)")
    a = ap.parse_args()
    spec = load(a.spec)
    schemas = (spec.get("components") or {}).get("schemas") or {}
    groups = {}
    for name, s in schemas.items():
        groups.setdefault(structural_hash(s), []).append(name)
    dups = {h: names for h, names in groups.items() if len(names) > 1}
    with open(a.report, "w", encoding="utf-8") as f:
        json.dump({"total_schemas": len(schemas), "duplicate_groups": len(dups),
                   "groups": list(dups.values())}, f, ensure_ascii=False, indent=1)
    print("schemas=%d duplicate_groups=%d" % (len(schemas), len(dups)))
    if dups and a.rewrite:
        canon = {h: names[0] for h, names in dups.items()}
        remap = {}
        for h, names in dups.items():
            for n in names[1:]:
                remap[n] = canon[h]
        txt = json.dumps(spec, ensure_ascii=False)
        for old, new in remap.items():
            txt = txt.replace("#/components/schemas/%s" % old, "#/components/schemas/%s" % new)
        out = json.loads(txt)
        for old in remap:
            out["components"]["schemas"].pop(old, None)
        with open(a.rewrite, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print("rewrote %s (removed %d duplicate schemas)" % (a.rewrite, len(remap)))


if __name__ == "__main__":
    main()
