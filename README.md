# Vimeo API Knowledge Graph (Graphifi)

Wire-level knowledge graph of the **complete Vimeo API** — public REST v3.4 (archived spec + live reference merge), the OTT (VHX) API, the legacy v2 API, the tus upload protocol, and the internal web surface — built **provenance-first** by a 7-cluster multi-agent pipeline.

**QA verdict: 32/32 adversarial checks passed. 6,993 nodes, 10,078 edges, 597 endpoints.**

Every node and edge carries `provenance` (EXTRACTED | INFERRED), `confidence` (0–1), and `source_url`. Guesses are allowed but always labeled and confidence-capped (shadow surface hypotheses cap at 0.55–0.7).

## Coverage

| Surface | Endpoints | Status | Notes |
|---|---|---|---|
| api.vimeo.com (public REST v3.4) | 530 operations | GA | 328 from archived `vimeo/openapi` `api.yaml` (sha256 `ea882e02…`) **+ 202 EXTRACTED from the live reference** (embedded OpenAPI 3.4.9) |
| …of which LIVE reference adds | AI API (12), Live events (68), Lead Capture Forms (27), App Webhooks CRUD (5), Teams (8), Analytics, Payments (5), Person Profiles (9), Files, Search, Subscription Plans | GA | per-operation OAuth scopes + `x-mill-path-aliases` (77 MIRRORS edges) |
| OAuth grant/token endpoints | 5 | GA | authorize, access_token, authorize/client, device, device/authorize (auth guide; 2 also in spec) |
| vimeo.com oEmbed | 1 | GA | no auth; 5 URL schemes incl. unlisted `h` param |
| vimeo.com/api/v3/* (internal web) | 10 | SHADOW | 1 observed live (JWT, `fields=aab` oracle) + 9 labeled mirror candidates |
| Live events /me/* variants | 6 | SHADOW | live reference documents /users/{user_id}/*; /me/* remain labeled candidates |
| api.vhx.tv (OTT) | 37 | GA | HTTP Basic (key as username, EMPTY password), HAL, JSONP, 27 webhook topics |
| tus upload protocol | 3 | GA/REMOVED | PATCH/HEAD upload_link; legacy PUT streaming REMOVED (early 2018) |
| Legacy v2 Simple/Advanced API | 6 | REMOVED | replaced by current API / oEmbed |
| Vimeo MCP server (adjacent) | 1 surface | GA | https://mcp.vimeo.com/mcp (OAuth) |

Plus: 104 resource domains, 5 auth schemes, 13 OAuth scopes (11 documented + shadow `email`), 13 rate-limit rules (two-tier: global 9000 + tiered per-minute tables + endpoint-specific 10045–10053), 36 error codes, 2,644 parameters, 572 request specs, 1,335 response specs, 245 schemas, 1,314 schema fields (dot-paths, $ref-linked), 30 SDK methods (Python/PHP/Node; Ruby/.NET repos deleted), 33 workflows incl. 18 bespoke behaviors, 47 webhook events (20 main-API + 27 OTT).

## Repository map

| Path | Contents |
|---|---|
| `README.md` | this file |
| `manifest_sources.json` | every source with role + sha256 (archived spec, APIs.guru mirror, apis.io, live reference, 9 doc guides, research, observations) |
| `endpoint_inventory.json` | full registry: method, path, url, surface, auth, domains, params, body params, response schemas per endpoint |
| `shadow_registry.json` | deprecated-from-spec, changelog deprecations/rename/removals (3.0→3.4.10), legacy surfaces, Arquivo.pt findings, unverified leads |
| `architect_notes.md` | the architect's annotations: bespoke behaviors ranked, gaps/honesty ledger, usage policy |
| `bespoke_behaviors.jsonl` | 18 bespoke behaviors with evidence (JWT `jwt` scheme, fields oracle, CSRF, Cloudflare gating, X-ActionLimit, …) |
| `workflows_and_hateoas.jsonl` | 15 workflows (OAuth × 4 grants, tus/pull/form uploads, oEmbed, pagination/HATEOAS, batch, OTT webhooks) + HATEOAS model |
| `auth_security_graph.jsonl` | auth/scope/rate-limit/error extract of the graph |
| `wire_specs/*.jsonl` | per-domain wire records: headers, params, sample curl for every endpoint (34 groups) |
| `graph/wire_index.tsv` | one line per endpoint: method, path, surface, lifecycle, auth, **scopes**, operation id, short curl |
| `graph/core_nodes.jsonl` | all non-bulk nodes (surfaces, domains, auth, scopes, rate limits, errors, workflows, webhooks, SDKs) |
| `graph/node_type_counts.json` | exact node/edge type counts |
| `graph/graphifi.*` | full-fidelity graph: JSONL chunks + Cypher MERGE parts + GraphML (release artifact; regenerate via `tools/rebuild/`) |
| `qa_audit_report.md`, `qa_failures.json` | 32 adversarial checks, all passing |
| `research/` | agent research outputs: Wayback/Arquivo.pt archaeology (13 findings), OTT surface harvest, SDK method census |
| `tools/` | 5 research tools + `tools/rebuild/` pipeline (spec → live reference → graph) |
| `orchestrator_state.json` | 7-phase pipeline state with artifacts and counts |

## Ontology (Graphifi)

**15 node types:** APISurface(5) · Endpoint(597) · HTTPRequestSpec(572) · HTTPParameter(2,644) · PayloadSchema(245) · SchemaField(1,314) · HTTPResponseSpec(1,335) · AuthScheme(5) · OAuthScope(13) · RateLimitRule(13) · WebhookEvent(47) · Workflow(33) · SDKMethod(30) · ErrorCode(36) · ResourceDomain(104)

**20 edge types:** EXPOSES(104) · HAS_ENDPOINT(835) · HAS_REQUEST_SPEC(572) · HAS_PARAMETER(2,644) · HAS_REQUEST_SCHEMA(64) · HAS_SCHEMA_FIELD(1,314) · REFERS_TO_SCHEMA(5) · HAS_RESPONSE(1,335) · RETURNS_SCHEMA(1,125) · RETURNS_ERROR(408) · REQUIRES_AUTH(587) · GRANTS_SCOPE(13) · REQUIRES_SCOPE(886) · RATE_LIMITED_BY(16) · PART_OF_WORKFLOW(13) · MIRRORS(85) · REPLACED_BY(7) · TRIGGERS_EVENT(47) · WRAPS_ENDPOINT(18) · SUNSET_ON(available; date-carrying lifecycle edge)

## Wire conventions (apply to every `api.vimeo.com` curl)

```
-H 'Accept: application/vnd.vimeo.*+json;version=3.4'
-H 'Authorization: bearer $VIMEO_TOKEN'
```

oEmbed needs no auth; the internal web surface uses `Authorization: jwt $VIMEO_JWT` (+ `vimeo-page`, `referer` headers); OTT uses `-u '$VHX_API_KEY:'`. Pagination: `page` / `per_page` (default 25, max 100). `fields` partial responses work on everything except DELETE and **double your rate-limit quota**. Rate limits are two-tier: global 60s window (`X-RateLimit-*`, 429 + error 9000; tiers Free 25 → Enterprise 2500 req/min) plus endpoint-specific units (`X-ActionLimit-*`, 429 + 10045–10053).

## Importing

- **Neo4j**: run the `graph/graphifi_cypher_part*.txt` files in order (constraint + MERGE statements).
- **Generic tools**: `graph/graphifi.graphml` (networkx: `nx.read_graphml`).
- **Programmatic**: concatenate `graph/graphifi_nodes_part*.txt` / `graphifi_edges_part*.txt` and parse as JSONL.
- **Quick start**: `graph/wire_index.tsv` (every endpoint, one line) or `wire_specs/<domain>.jsonl`.

## Rebuilding the full-fidelity graph

`tools/rebuild/` regenerates every artifact deterministically from public sources: `vkg_build_core.py` (archived spec) → `vkg_build_live.py` (live reference group pages) → `vkg_build_extras.py` (OTT/SDK/shadow/bespoke) → `vkg_package.py` (Cypher/GraphML/chunks) → `vkg_qa.py` (audit). Sources and SHA-256 digests: `manifest_sources.json`.

## Provenance policy

- **EXTRACTED (1.0)** — verbatim from a cited source (spec, live reference page, guide page, SDK source, OTT reference, changelog).
- **INFERRED (0.5–0.95)** — derived: heuristic scope-per-endpoint mapping (0.7, superseded where the live reference declares per-operation security), internal-surface mirror candidates (0.55), /me live-event variants (0.6), JWT observation (0.9–0.95).
- SHADOW nodes always name their verification path (`tools/endpoint_prober.py`).

## Known gaps (honesty ledger)

- Live events: the /me/* variants remain INFERRED shadow candidates (live reference documents /users/{user_id}/*; `x-mill-path-aliases` confirm aliasing).
- The classic dotted main-API webhook event names are no longer publicly documented (20 hyphenated names EXTRACTED from the api-apps reference group; the app-webhooks guide is login-gated).
- `GET https://api.vimeo.com/` returns the full OpenAPI spec but requires auth (401 error 8003 anonymously).
- Endpoint-specific action-limit categories are visible on the public rate-limiting guide, but detailed limits live in an internal (non-public) API reference.
- web.archive.org was unreachable during harvest; archaeology used Arquivo.pt.
- Scope-per-endpoint edges: EXTRACTED where the live reference declares security; INFERRED (0.7) for archived-spec-only /me/* operations — verify critical operations against the endpoint's doc page.
- Official Ruby and .NET SDK repos have been deleted from github.com/vimeo (404, verified).
- The Categories API and Albums remain GA as of 2026-12-06 (no sunset entries found in the changelog, checked 3.0 → 3.4.10).

## Legal notice

All data derives from Vimeo's public OpenAPI spec, live developer reference, and documentation. Vimeo, the Vimeo logo, and API are property of Vimeo, Inc. This repository is interoperability research documentation; it contains no credentials or private data.
