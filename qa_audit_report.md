# QA Audit Report — Vimeo API Knowledge Graph

Generated: 2026-12-06 — Agent 7 (adversarial audit).

## Verdict: ALL CHECKS PASSED

Graph: **6998 nodes, 10080 edges** across 15 node types and 19 edge types.

| # | Check | Status |
|---|-------|--------|
| 1 | node jsonl chunks exist | PASS |
| 2 | edge jsonl chunks exist | PASS |
| 3 | cypher chunks exist | PASS |
| 4 | all node lines valid JSON with id+type | PASS |
| 5 | all edge lines valid JSON with from/to/type | PASS |
| 6 | node ids unique | PASS |
| 7 | no dangling edges (all endpoints exist) | PASS |
| 8 | every node carries provenance+confidence+source_url | PASS |
| 9 | every edge carries provenance fields | PASS |
| 10 | all 15 node types present | PASS |
| 11 | >=16 edge types used | PASS |
| 12 | every spec operation is a graph Endpoint | PASS |
| 13 | inventory endpoints exist in graph | PASS |
| 14 | every LIVE-reference operation is a graph Endpoint | PASS |
| 15 | SHADOW nodes are labeled with confidence < 1 | PASS |
| 16 | wire spec files exist | PASS |
| 17 | wire spec lines valid JSON | PASS |
| 18 | every wire spec has sample_curl | PASS |
| 19 | wire spec endpoint ids exist in graph | PASS |
| 20 | wire specs cover all registry endpoints | PASS |
| 21 | shadow_registry.json parses | PASS |
| 22 | manifest_sources.json parses | PASS |
| 23 | orchestrator_state.json parses | PASS |
| 24 | auth_security_graph.jsonl parses | PASS |
| 25 | workflows_and_hateoas.jsonl parses | PASS |
| 26 | bespoke_behaviors.jsonl parses | PASS |
| 27 | GraphML well-formed and counts match | PASS |
| 28 | cypher statement count == nodes+edges | PASS |
| 29 | no leftover placeholders | PASS |
| 30 | research/wayback_archaeology.json present | PASS |
| 31 | research/ott_surface.json present | PASS |
| 32 | research/sdk_methods.json present | PASS |

Provenance kinds: {'EXTRACTED': 6975, 'INFERRED': 23}
