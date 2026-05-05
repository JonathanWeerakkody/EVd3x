# Architecture — End-to-End Runtime

This document describes how a request flows through EVd3x from browser to backend to data substrate to agent layer.

---

## High-level diagram

```
                       ┌────────────────────────────────────────────────┐
                       │                  Browser (SPA)                  │
                       │   Cytoscape.js graph · D3 charts · chat UI      │
                       └───────────────┬────────────────────────────────┘
                                       │  HTTPS (Caddy / Fly.io edge)
                                       ▼
              ┌────────────────────────────────────────────────────────────┐
              │                Flask app (gunicorn 1×4)                    │
              │ ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │
              │ │  /api/* UI    │  │ /api/v1/*    │  │ /api/agent/*     │ │
              │ │  endpoints    │  │ public API   │  │ + /api/chat      │ │
              │ └──────┬───────┘  └──────┬───────┘  └────────┬─────────┘ │
              │        │                 │                    │            │
              │        ▼                 ▼                    ▼            │
              │ ┌────────────────────────────────────────────────────────┐ │
              │ │        Analysis core (app.py — 12,728 lines)           │ │
              │ │  pathway · cell_specificity · cell_communication       │ │
              │ │  ppi · enrichment · disease · LR · ev_evidence         │ │
              │ └─────────┬────────────────────────────────────┬─────────┘ │
              │           │                                    │           │
              │           ▼                                    ▼           │
              │ ┌──────────────────────┐   ┌──────────────────────────┐  │
              │ │  Parquet table cache │   │  SQLite KG               │  │
              │ │  (LRU, 6 tables max) │   │  evd3x_knowledge_graph.db│  │
              │ │  PyArrow lazy scan   │   │  (built from parquets)   │  │
              │ └──────────────────────┘   └──────────────────────────┘  │
              │           │                                                │
              │           ▼                                                │
              │ ┌────────────────────────────────────────────────────────┐ │
              │ │   sample_databases/*.parquet  (17 canonical tables)    │ │
              │ └────────────────────────────────────────────────────────┘ │
              │                                                            │
              │ ┌────────────────────────────────────────────────────────┐ │
              │ │             Agent layer (evd3x_agent/)                 │ │
              │ │  Gemma4RouterAgent · SessionAnalystAgent · tools.py    │ │
              │ │  SimpleAgent · SmolAgentWrapper · OllamaAgentWrapper   │ │
              │ │  orchestration_runtime.py · streaming_executor.py      │ │
              │ └────────────────────┬───────────────────────────────────┘ │
              └──────────────────────┼─────────────────────────────────────┘
                                     │  HTTP (localhost)
                                     ▼
                       ┌─────────────────────────────────┐
                       │  Ollama daemon                  │
                       │  qwen2.5:1.5b · gemma4:e2b      │
                       │  evd3x-qwen-1.5b-q4_k_m.gguf   │
                       └─────────────────────────────────┘
```

---

## Process model

- **One gunicorn worker × four threads** (Fly.io memory ceiling forces a single worker; threads are sufficient because the workload is I/O-bound on Parquet scans).
- **In-process state**: the Parquet LRU cache and Flask-Caching SimpleCache live inside the worker. Restarting the worker drops both. There is no Redis or external cache.
- **Swap**: 512 MB swap is configured in `fly.toml` to absorb load spikes when scanning the largest tables (`string_interactions`, `gene_disease_associations`, `molecule_summary_data`).

## Request lifecycle (typical `/api/pathway` call)

1. Browser POSTs `{query: "BACE1", limit: 50}` to `/api/pathway`.
2. Flask route handler in `app.py` parses parameters and resolves the query against `genes.parquet` / `miRNAs.parquet` / `proteins.parquet`.
3. The handler issues lazy PyArrow scans against the relevant tables (e.g. `miRNA_targets_scored.parquet`, `gene_pathways.parquet`, `ev_evidence.parquet`).
4. Results are scored, deduplicated, and assembled into a Cytoscape-compatible `{nodes, edges}` graph.
5. The response is cached in Flask-Caching keyed by canonical query parameters (TTL 10–30 min depending on endpoint).
6. The browser hands the graph to Cytoscape.js for rendering.

## Chat / agent lifecycle

1. Browser POSTs `{message: "...", context: {...}}` to `/api/chat`.
2. **Phase 12 deterministic router** parses the message into one of 15 intents (`network_lookup`, `pathway`, `disease`, `cell_specificity`, `cell_communication`, `lr_analysis`, `ev_evidence`, `ppi`, `localization`, `collective_expression`, `reverse_disease`, `reverse_cell_comm`, `figure_export`, `docs_methods`, `collection_lookup`).
3. If `AGENT_ALWAYS_ON=1` or the intent requires synthesis, the request is forwarded to `Gemma4RouterAgent` which produces a structured JSON action plan.
4. Tool execution (in `evd3x_agent/tools.py`) hits the same Parquet substrate to produce evidence rows.
5. Optional: `SessionAnalystAgent` writes a grounded plain-English narration over the loaded session, using a separate Ollama model.
6. Streaming responses use `streaming_executor.py`; non-streaming uses `agent_routes.py`.

---

## Why this architecture

- **Parquet over a database**: scientific tables are read-mostly, columnar, and benefit hugely from PyArrow column pruning + predicate pushdown. No DB server to operate.
- **Single worker**: Fly.io hobby tier RAM cap (~256 MB free, ~1 GB paid). Multiple workers would each replicate the table cache and OOM.
- **LRU table cache**: holds at most 6 Parquet tables hot in RAM; cold tables are reopened lazily. See [CACHING.md](CACHING.md).
- **SQLite KG sidecar**: pre-built read-only graph for fast network walks (`evd3x_knowledge_graph.db`); rebuilt offline by `scripts/build_knowledge_graph.py`.
- **Deterministic-first chat**: regex/intent routing answers most queries without invoking an LLM, keeping median latency low and behaviour reproducible. The LLM is only called when synthesis is genuinely required.

## Failure modes and guardrails

- **Memory pressure**: cache eviction (`MAX_TABLES_IN_MEM=6`) and swap absorb spikes. Grace period of 60 s in `fly.toml` lets startup cold-load the smallest tables.
- **LLM unavailable**: if Ollama is offline or returns malformed JSON, the agent falls back to `SimpleAgent` (deterministic-only).
- **Frontend payload limits**: chat payload capped at 12 KB; max 4 chat turns, top-5 entities, top-3 tab summaries are forwarded to the analyst.
- **Per-key rate limits**: external `/api/v1/*` keys are checked against `EVD3X_API_ADMIN_TOKEN`-managed records.
