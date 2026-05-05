# Caching Strategy

EVd3x runs in a single gunicorn worker with a tight RAM budget. Caching is layered:

---

## Layer 1 — PyArrow file handle cache

`pyarrow.parquet.ParquetFile` instances are kept open per table. Reopening a Parquet file is cheap but parsing the footer is not — so the file handle is opened once and reused.

- Held in a module-level dict in `app.py`.
- Never evicted (file handles are tiny).
- Resets only on worker restart.

---

## Layer 2 — LRU table cache

Fully-materialised `pyarrow.Table` objects for the hottest tables.

- Capacity: `MAX_TABLES_IN_MEM` (default **6**).
- Eviction: simple LRU via OrderedDict.
- Always-resident in practice: `miRNA_targets_scored`, `ev_evidence`, `gene_pathways`, `cell_specificity_unified`, `genes`, `miRNAs`. The 7th access evicts the oldest.
- **Excluded by policy**: `string_interactions` (too large — 92 MB on disk, much bigger in arrow memory). It is always lazily scanned via predicate pushdown.

`/api/cache/clear` resets layer 2.

---

## Layer 3 — Flask-Caching SimpleCache

In-process endpoint memoisation.

- Backend: `SimpleCache` (no Redis).
- Keys: canonical query parameters (sorted, normalised).
- Default TTL: 600 s (10 min).
- Long-TTL endpoints: `/api/platform_stats` (1 h), `/api/v1/openapi.json` (1 h).
- Short-TTL endpoints: `/api/agent/runtime_status` (60 s — Ollama liveness probe).

`/api/cache/clear` resets layer 3.

---

## Layer 4 — SQLite KG (effectively a precomputed cache)

The SQLite knowledge graph is itself a precomputed cache: it stores high-frequency multi-hop joins as direct lookups. Refreshed offline, never written at runtime.

---

## Why no Redis / no external cache?

- One worker × one machine in production: in-process caches are sufficient and have zero network overhead.
- A reboot drops layers 2 and 3, but cold-start is fast (the slowest cold load is `string_interactions` and that table is not LRU-resident anyway).
- Adding Redis would double the operational surface and add memory pressure on the same VM (or require a paid Fly Redis add-on).

---

## Cache-invalidation hooks

- Manual: `POST /api/cache/clear` (resets layers 2 and 3).
- Automatic: when an admin writes to API-key state via `/api/v1/admin/keys/*`, the per-key authorisation cache is invalidated.
- On worker restart: all in-process caches drop.

---

## What is **not** cached

- `/api/agent/query` and `/api/chat` outputs — non-deterministic with respect to LLM stochasticity (even with greedy decoding the chosen tool plan can vary).
- Streaming endpoints (`/api/chat/stream`, agent SSE).
- Admin endpoints.
- CSV exports (one-shot downloads).
