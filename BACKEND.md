# Backend (`app.py`)

The entire Flask backend is a single 12,728-line module: `app.py`. This document describes its structure so you can navigate it without reading the source.

---

## Module layout

`app.py` is organised in approximately the following bands. Line numbers are approximate and reflect the May 2026 snapshot.

| Band | Lines (approx) | Contents |
|---|---|---|
| Imports & constants | 1 – 200 | Flask, PyArrow, pandas, numpy, scipy, Flask-Caching, regex, logging |
| Config / env-var resolution | 200 – 400 | Reads `EVD_EX_DB_DIR`, `MAX_TABLES_IN_MEM`, `AGENT_ALWAYS_ON`, `OLLAMA_*`, `FLASK_SECRET_KEY` |
| Parquet table cache | 400 – 800 | LRU `_table_cache` dict, lazy `pq.read_table` with column pruning |
| Identifier-resolution helpers | 800 – 1500 | Symbol↔Ensembl↔miRBase↔UniProt mapping; case-insensitive resolution |
| Search / autocomplete | 1500 – 2300 | `performSearch`-equivalents on the backend |
| Static / metadata routes | 2342 – 2421 | `/`, `/llms.txt`, `/robots.txt`, `/sitemap.xml` |
| Network graph (`/api/pathway`) | 2422 – 2911 | Cytoscape graph construction (largest single endpoint) |
| Target / collection endpoints | 2912 – 3230 | `/api/all_targets`, `/api/all_targets_export`, `/api/collection_bridge_candidates` |
| Tissue / localisation | 3231 – 3336 | `/api/collective_tissue` |
| Detail panel | 3337 – 4441 | `/api/details` — node click panel (largest detail handler) |
| Pathway enrichment | 4442 – 4708 | `/api/pathway_enrichment` — hypergeometric + BH-FDR |
| Tissues | 4709 – 4768 | `/api/ranked_tissues`, `/api/available_tissues` |
| Cell communication v1 | 4769 – 4986 | `/api/cell_communication` |
| Ligand-receptor analysis | 4987 – 5096 | `/api/ligand_receptor_analysis` |
| Cell specificity | 5097 – 5442 | `/api/cell_specificity` (POST, z-score-based) |
| Cell communication v2 | 5443 – 6115 | `/api/cell_communication_v2` (POST) |
| Disease analysis | 6116 – 6246 | `/api/collective_disease_analysis` |
| Upstream miRNAs | 6247 – 6329 | `/api/upstream_mirnas` |
| PPI network | 6330 – 6625 | `/api/ppi_network`, `/api/ppi_expand` (STRING graph) |
| Platform & ops | 6626 – 6739 | `/api/platform_stats`, `/api/cache/clear`, `/api/submit_feedback` |
| Disease context | 9610 – ~10000 | `/api/disease_context` (POST) |
| Agent reverse-flow | 12036 – 12146 | `/api/agent/reverse_disease`, `/api/agent/reverse_cell_comm`, `/api/agent/reverse_evidence`, `/api/agent/runtime_status` |
| External API v1 | 12148 – 12361 | `/api/v1/*` (key-secured, OpenAPI-documented) |
| Chat | 12362 – 12609 | `/api/chat`, `/api/chat/stream` |
| Agent-result fetch | 12610 – end | `/api/agent/result/<id>` |

> The agent blueprint (`/api/agent/query`, `/api/agent/preset/...`, `/api/agent/tools`, `/api/agent/export/...`, `/api/agent/demo`, `/demo`, `/api/agent/table_builder`) is registered from `evd3x_agent/agent_routes.py`.

---

## Cross-cutting helpers

These helpers are used by most endpoints:

- **`_get_table(name)`** — returns a cached PyArrow `Table` for the named Parquet, evicting LRU-style if `MAX_TABLES_IN_MEM` is exceeded.
- **`_resolve_query(query)`** — case-insensitive resolution of a free-text identifier to canonical Gene_ID / miRBase_ID / UniProt accession; returns the molecule type and canonical record.
- **`_score_edges(...)`** — weights miRNA→target edges by Confidence_Score and ev_evidence support.
- **`_apply_thresholds(...)`** — universal threshold pass: confidence cutoffs, EV-evidence minimum, STRING combined_score floor, etc.
- **`_format_cytoscape(...)`** — converts internal node/edge tuples into the Cytoscape JSON shape the SPA expects.
- **`_export_csv(rows, filename)`** — exports any tabular result as CSV via `Content-Disposition: attachment`.
- **`_cache_key(*parts)`** — canonicalises Flask-Caching keys for endpoint memoisation.

---

## Caching layers

Three caches are layered:

1. **PyArrow file handle cache** — `pyarrow.parquet.ParquetFile` instances kept open per table, so column reads don't reopen the file.
2. **LRU table cache** — fully-materialised `pa.Table` for the hottest 6 tables; LRU evicted by `MAX_TABLES_IN_MEM`.
3. **Flask-Caching SimpleCache** — endpoint-level memoisation keyed on canonical params, default TTL 10 min, longer for static views like `/api/platform_stats`.

`/api/cache/clear` (POST) resets layers 2 and 3.

---

## Logging and feedback

- Standard Python `logging` to stdout (Fly.io captures it).
- `/api/submit_feedback` writes feedback rows to a logs file (no DB).
- Per-request timings for slow endpoints (>500 ms) emit a structured WARN line.

---

## Security

- `FLASK_SECRET_KEY` mandatory in production (refused to start without it).
- External `/api/v1/*` endpoints gated by API key; the key↔owner mapping is admin-managed via `EVD3X_API_ADMIN_TOKEN`-protected routes (`/api/v1/admin/keys/*`).
- CORS: same-origin by default; v1 endpoints accept `X-API-Key` header.
- No user-supplied SQL or code is executed; all data access is parameterised PyArrow filters.
