# Configuration & Environment Variables

Complete reference of every environment variable, runtime flag, and config file the EVd3x web app reads.

---

## Environment variables

### Core (required in production)

| Variable | Default | Description |
|---|---|---|
| `FLASK_SECRET_KEY` | — | Required. App refuses to start without it. Used for session signing. |
| `EVD_EX_DB_DIR` | `<repo>/sample_databases` | Directory containing the 17 canonical Parquet tables. |
| `PORT` | `8080` | Port gunicorn binds to. |

### Caching / memory

| Variable | Default | Description |
|---|---|---|
| `MAX_TABLES_IN_MEM` | `6` | LRU cap for fully-materialised Parquet tables in RAM. |
| `FLASK_CACHE_TIMEOUT` | `600` (10 min) | Default TTL for Flask-Caching memoisation. |

### Knowledge graph

| Variable | Default | Description |
|---|---|---|
| `EVD3X_KG_PATH` | `<repo>/evd3x_knowledge_graph.db` | Path to the SQLite KG. |

### Agent / LLM

| Variable | Default | Description |
|---|---|---|
| `AGENT_ALWAYS_ON` | `0` | If `1`, all chat traffic is routed via `/api/chat` to the agent layer. |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama daemon endpoint. |
| `OLLAMA_MODEL` | `qwen2.5:1.5b` | Router LLM model name. |
| `OLLAMA_ANALYST_MODEL` | `qwen2.5:1.5b` | Analyst LLM model name (can differ from router). |
| `MOLECULE_ANSWER_MODEL` | `gemma4:e2b` | Model for streamed answers to open questions; routing stays on `OLLAMA_MODEL`. |
| `EVD3X_VERSION` | `dev` | Release label written to the startup log (the hosted site runs `2.0.0`). |
| `OLLAMA_TIMEOUT_SECONDS` | `60` | Per-call timeout. |
| `EVD3X_AGENT_RUNTIME` | `auto` | `auto` / `simple` / `ollama` / `smolagent` — forces a specific agent runtime. |

### External API v1

| Variable | Default | Description |
|---|---|---|
| `EVD3X_API_ADMIN_TOKEN` | — | Required to create/list/revoke API keys via `/api/v1/admin/keys/*`. |
| `EVD3X_API_RATE_LIMIT_PER_MIN` | `60` | Per-key rate limit (requests/minute). |

### Logging

| Variable | Default | Description |
|---|---|---|
| `LOG_LEVEL` | `INFO` | Standard Python logging level. |
| `LOG_SLOW_REQUESTS_MS` | `500` | Threshold above which a request is logged at WARN. |

---

## Config files

### `config/exomotif_rules.json`

JSON file declaring the EV motif rules used in EV-evidence scoring (sample-type weights, isolation-method weights, detection-method weights, EV-TRACK-score weighting policy). The runtime loads this once at start-up.

Schema (top-level):

```json
{
  "sample_type_weights": { "serum": 1.0, "urine": 0.9, ... },
  "isolation_method_weights": { "differential_centrifugation": 0.8, ... },
  "detection_method_weights": { "RNA-seq": 1.0, "qPCR": 0.9, ... },
  "ev_track_score_weighting": {
    "use": true,
    "min_score_floor": 30
  },
  "min_combined_evidence": 2
}
```

### `requirements.txt`

```
Flask>=3.0,<4
Flask-Caching>=2.1,<3
pandas>=2.0,<3
numpy>=1.26,<3
scipy>=1.12,<2
requests>=2.31,<3
gunicorn>=21.0,<22
pyarrow
```

---

## Runtime feature toggles (read at request time)

Some toggles are read from the request itself rather than the environment, so the same deployment can serve different behaviours:

- `?source=...` — restrict to one upstream database
- `?min_score=...` — override default confidence floor
- `?disable_cache=1` — bypass Flask-Caching for one request (debugging)
- `?evidence_type=...` — restrict EV-evidence rows by detection method
