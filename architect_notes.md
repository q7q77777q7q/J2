# Architect Notes — Vimeo API Knowledge Graph (Graphifi)

Generated: 2026-12-06 — Chief Architect / multi-agent orchestration (7 clusters).

## What this graph is
Wire-level knowledge graph of the COMPLETE Vimeo API surface, provenance-first:
every node/edge carries `provenance` (EXTRACTED | INFERRED), `confidence` (0-1), `source_url`.
Sources: official OpenAPI spec (vimeo/openapi @ master, sha256 ea882e0224a4032c), APIs.guru mirror, apis.io registry,
developer.vimeo.com guides (authentication, common-formats, rate-limiting, changelog, tus upload, oEmbed),
help.vimeo.com deprecated-APIs article, dev.vhx.tv OTT reference, official SDK sources, Arquivo.pt archaeology,
and live observations of the internal web surface (Session B).

## Coverage snapshot
- Public REST (api.vimeo.com): 537 operations from 181 paths (OpenAPI 3.0.2, version 3.4), all 68 domains tagged.
- Wire detail: HTTPRequestSpec per endpoint (Accept versioning, Authorization), 2644 parameters, 1335 response specs, 245 schemas + 1314 schema fields (dot-paths, $ref-linked).
- OAuth: 5 grant/token endpoints (incl. device-code grant, implicit), 14 scopes: 13 in the spec securitySchemes (incl. email, purchase) + ai from the live reference; the auth guide documents only 11 (scope-drift triangle).
- Rate limiting: two-tier (global 9000 + X-ActionLimit 10xxx codes 10045-10053); fields filtering DOUBLES quota.
- OTT (api.vhx.tv): 37 endpoints, Basic auth (key:), HAL hypermedia, 27 webhook topics (the only documented webhook system found).
- Shadow/legacy: Simple API v2 + Advanced API v2 (REMOVED), PUT streaming upload (REPLACED_BY tus), internal web surface (JWT, 'jwt' scheme) with 1 observed + 9 candidate mirrors; Live events + AI API EXTRACTED from the live reference (only /me live variants remain INFERRED candidates).

## The five most important bespoke behaviors (architect's call)
1. **Internal JWT scheme** — vimeo.com/api/v3 uses `Authorization: jwt <token>`, NOT `Bearer`. Any client normalizing to Bearer breaks. Treat the internal surface as unstable and non-contractual.
2. **fields validation oracle** — invalid `fields` values trigger errors that enumerate valid fields (observed with `fields=aab`). This makes schema discovery a *mechanized* process; see tools/fields_validator_prober.py.
3. **Scope drift triangle** — the spec securitySchemes list 13 scopes (incl. `email` and `purchase`); the auth guide documents 11; apis.io's derived registry lists 6; the web JWT carries email/interact/stats/video_files. Trust the spec + per-operation security requirements, not any single doc.
4. **Two-tier rate limiting** — plan for X-ActionLimit units (comments 10/min, uploads 200/h + 1000/day, live creation 10/h + 50/day, OAuth 60/h per app+user, AI API 10/min), not just the global 60s window.
5. **OTT is a different planet** — api.vhx.tv: Basic auth with EMPTY password, HAL `_links`, JSONP, 402 Payment Required. Do not reuse Vimeo API clients against it.

## Gaps and open leads (honesty ledger)
- The LIVE reference (embedded per-group OpenAPI 3.4.9, 26 groups) contributes 202 operations absent from the archived spec — AI API (12), Live events (68), Lead Capture Forms (27), App Webhooks CRUD (5), Teams (8), Analytics, Payments, Person Profiles (9), Files, Search, Subscription Plans — all EXTRACTED with per-operation OAuth scopes. The archived vimeo/openapi repo alone would have missed this entire post-archive surface.
- Live events: the /me/* variants remain INFERRED shadow candidates (live reference documents /users/{user_id}/*; x-mill-path-aliases confirm aliasing).
- Main-API webhook events: 20 hyphenated event names EXTRACTED from the api-apps reference group; the classic dotted names are no longer publicly documented and the app-webhooks guide is login-gated.
- GET https://api.vimeo.com/ returns the full OpenAPI spec but requires auth (401 error 8003 anonymously).
- Endpoint-specific action-limit categories are visible on the public rate-limiting guide, but detailed limits live in an internal (non-public) API reference.
- web.archive.org was unreachable during harvest; Wayback evidence came from Arquivo.pt (13 findings).
- Official Ruby and .NET SDK repos have been deleted from github.com/vimeo (404, verified) — SDK deprecation finding.
- The Categories API and Albums are NOT deprecated as of 2026-12-06 (they remain in the live spec; no sunset entries found).
- Scope-per-endpoint edges: EXTRACTED (1.0) where the live reference declares per-operation security; INFERRED (0.7, heuristic from documented scope semantics) for archived-spec-only /me/* operations — always verify critical operations against the endpoint's doc page.
- Vimeo also ships an MCP server (https://mcp.vimeo.com/mcp, OAuth) — modeled as adjacent APISurface, out of scope for the REST graph.

## How to use this graph
- Neo4j: import graph/graphifi.cypher (constraints + MERGE per node/edge).
- Generic: graph/graphifi.graphml (networkx/Gephi).
- Programmatic: graph/graphifi_nodes.jsonl + graphifi_edges.jsonl (one record per line).
- Lighter views: wire_specs/*.jsonl (curl-ready), auth_security_graph.jsonl, workflows_and_hateoas.jsonl, shadow_registry.json.

## Provenance policy
EXTRACTED (1.0) = verbatim from a cited source. INFERRED (0.5-0.95) = derived (heuristic scope mapping, mirror candidates, shadow hypotheses, session observations of undocumented behavior). Every SHADOW node lists a verification path (tools/).
