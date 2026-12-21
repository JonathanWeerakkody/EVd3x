# API Reference

Every HTTP endpoint exposed by the EVd3x backend. Routes are grouped by purpose. Line numbers reference `app.py` (May 2026 snapshot) or `evd3x_agent/agent_routes.py`.

---

## 1. Static / metadata

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | SPA shell (`templates/index.html`) |
| GET | `/llms.txt` | LLM-friendly site description |
| GET | `/robots.txt` | Crawler directives |
| GET | `/sitemap.xml` | Sitemap |

---

## 2. Internal UI endpoints (`/api/*`)

These power the SPA. They are unauthenticated but same-origin only.

| Method | Path | Purpose |
|---|---|---|
| GET / POST | `/api/pathway` | Cytoscape network graph for a query |
| GET | `/api/all_targets` | All miRNA→target rows for a miRNA |
| GET | `/api/all_targets_export` | Same as above as CSV download |
| GET | `/api/collection_bridge_candidates` | Candidate bridges between two molecule sets |
| GET | `/api/collective_tissue` | Tissue localisation summary for a collection |
| GET | `/api/details` | Node detail panel (large, multi-section) |
| GET | `/api/pathway_enrichment` | Hypergeometric enrichment; BH-FDR across all tested pathways; `layer` = `query`, `targets` or `all` |
| GET | `/api/ranked_tissues` | Tissues ranked by combined evidence |
| GET | `/api/available_tissues` | List of supported tissues |
| GET | `/api/cell_communication` | Cell-cell signalling (v1) |
| POST | `/api/cell_communication_v2` | Cell-cell signalling (v2 — preferred) |
| GET | `/api/ligand_receptor_analysis` | Ligand-receptor evidence rows |
| POST | `/api/cell_specificity` | Z-score + marker cell ranking |
| GET | `/api/collective_disease_analysis` | Disease association treemap |
| GET | `/api/upstream_mirnas` | miRNAs targeting a gene |
| GET | `/api/ppi_network` | STRING PPI graph for a seed set |
| GET | `/api/ppi_expand` | Expand a PPI subgraph |
| GET | `/api/platform_stats` | Aggregate row counts and dataset stats |
| POST | `/api/cache/clear` | Clear in-process caches |
| POST | `/api/submit_feedback` | User feedback (free text + page context) |
| POST | `/api/disease_context` | Per-disease context bundle |

---

## 3. Public API v1 (`/api/v1/*`)

Key-secured (header: `X-API-Key`). OpenAPI-described.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/openapi.json` | OpenAPI 3.x spec |
| GET | `/api/v1/docs` | Human-readable docs page |
| POST | `/api/v1/admin/keys/generate` | Admin: issue new key (admin token required) |
| GET | `/api/v1/admin/keys` | Admin: list keys |
| POST | `/api/v1/admin/keys/<key_id>/revoke` | Admin: revoke a key |
| GET / POST | `/api/v1/network/search` | Network graph (v1 wrapper around `/api/pathway`) |
| GET | `/api/v1/details` | Detail panel |
| GET | `/api/v1/pathways/enrichment` | Enrichment |
| GET | `/api/v1/disease/analysis` | Disease analysis |
| GET | `/api/v1/ev/evidence` | EV evidence rows |
| POST | `/api/v1/cell-specificity` | Cell-specificity |
| POST | `/api/v1/cell-communication` | Cell-communication |
| GET | `/api/v1/lr/analysis` | Ligand-receptor |
| GET | `/api/v1/ppi/network` | PPI network |
| GET | `/api/v1/platform/stats` | Platform stats |
| GET | `/api/v1/reverse/disease` | Reverse: disease → seed candidates |
| GET | `/api/v1/reverse/cell-communication` | Reverse: signalling target → seeds |

---

## 4. Agent endpoints (`/api/agent/*` and `/api/chat`)

Defined partly in `app.py` and partly in `evd3x_agent/agent_routes.py`.

| Method | Path | Source | Purpose |
|---|---|---|---|
| POST | `/api/agent/query` | agent_routes | Free-text agent query |
| POST | `/api/agent/preset/<analysis_type>` | agent_routes | Run a named preset |
| GET | `/api/agent/tools` | agent_routes | List tool schemas |
| GET | `/api/agent/export/<filename>` | agent_routes | Download generated CSV |
| POST | `/api/agent/demo` | agent_routes | Canned demo flow |
| GET | `/demo` | agent_routes | Demo HTML page |
| POST | `/api/agent/table_builder` | agent_routes | Build a custom table |
| GET | `/api/agent/reverse_disease` | app.py | Reverse-disease workflow |
| GET | `/api/agent/reverse_cell_comm` | app.py | Reverse-cell-communication workflow |
| GET | `/api/agent/reverse_evidence` | app.py | Reverse-evidence workflow |
| GET | `/api/agent/runtime_status` | app.py | Probe Ollama, return liveness |
| GET | `/api/agent/result/<result_id>` | app.py | Fetch a saved session snapshot |
| POST | `/api/chat` | app.py | Deterministic intent-routed chat |
| POST | `/api/chat/stream` | app.py | Streaming analyst chat (SSE) |

---

## Common request / response patterns

### Query parameters

Most read endpoints accept:

- `query` (string) — free-text identifier (gene symbol, miRBase ID, UniProt accession)
- `limit` (int, default 50) — max rows / nodes
- `min_score` (float) — confidence floor
- `tissue` (string, optional) — filter to one tissue
- `cell_type` (string, optional) — filter to one cell type
- `source` (string, optional) — restrict to one upstream source

### Response envelope

```json
{
  "ok": true,
  "query": "BACE1",
  "data": { ... endpoint-specific payload ... },
  "metadata": {
    "rows_total": 123,
    "rows_returned": 50,
    "thresholds": { ... },
    "elapsed_ms": 187
  }
}
```

### Cytoscape graph shape (used by `/api/pathway`, `/api/ppi_network`, etc.)

```json
{
  "nodes": [{"data": {"id": "...", "label": "...", "type": "miRNA|gene|protein", ...}}],
  "edges": [{"data": {"id": "...", "source": "...", "target": "...", "weight": 0.87, ...}}]
}
```

### Errors

```json
{"ok": false, "error": "Query not found", "code": "QUERY_NOT_FOUND"}
```

HTTP status codes follow REST conventions: 400 bad input, 401 missing/invalid key, 403 insufficient scope, 404 not found, 429 rate-limited, 500 server error.
