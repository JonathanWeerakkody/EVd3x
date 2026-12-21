# Deployment

The live site runs on Hetzner. Nginx serves HTTPS and proxies requests to one Gunicorn worker with four threads. The Docker and Fly.io configuration below is retained as a deployment example.

---

## Production target

| Setting | Value |
|---|---|
| Platform | Fly.io |
| App name | `evdex-app` |
| Primary region | `iad` |
| Container | `python:3.11-slim` |
| Process model | `gunicorn --workers=1 --threads=4 --timeout=120` |
| Internal port | 8080 |
| HTTPS | Forced (Fly edge handles TLS) |
| Auto-stop | Off |
| Min machines | 1 |
| Swap | 512 MB |

---

## `Dockerfile`

```dockerfile
FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8080

CMD ["sh","-c","gunicorn --workers=1 --threads=4 --timeout=120 -b 0.0.0.0:${PORT:-8080} app:app"]
```

Notes:
- `build-essential` is required by `scipy` and `pyarrow` wheels on slim base images.
- `--workers=1` is mandatory on the Fly.io hobby tier — multiple workers would each replicate the in-process Parquet cache and OOM.
- `--threads=4` gives concurrency for I/O-bound Parquet scans.
- `--timeout=120` allows for the largest cold-start scans (`string_interactions`).

---

## `fly.toml`

```toml
app = "evdex-app"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[swap_size_mb]
  size = 512

[env]
  PORT = "8080"
  EVD_EX_DB_DIR = "/app/sample_databases"

[http_service]
  internal_port = 8080
  force_https = true
  auto_stop_machines = "off"
  auto_start_machines = true
  min_machines_running = 1
  processes = ["app"]

[[services.http_checks]]
  interval = "10s"
  timeout = "2s"
  grace_period = "60s"
  restart_limit = 0
  method = "get"
  path = "/"
  protocol = "http"
```

Notes:
- 60 s grace period is required because cold-start loads the Parquet LRU cache before the first health-check request.
- `auto_stop_machines = "off"` so the app does not unload between requests (stable warm cache).

---

## Required runtime files inside the container

The Dockerfile `COPY . .` step ships the whole project; in production these are the directories actually loaded:

- `app.py` — Flask app
- `evd3x_agent/` — agent package
- `templates/`, `static/` — UI (not in this repo, but present in production)
- `sample_databases/*.parquet` — the 17 canonical tables + 3 caches
- `evd3x_knowledge_graph.db` — pre-built SQLite KG
- `config/exomotif_rules.json` — EV motif rules
- `requirements.txt` — Python deps

---

## Required environment variables

See [CONFIG.md](CONFIG.md) for the full list. The minimum to run in production:

| Variable | Required? | Example |
|---|---|---|
| `FLASK_SECRET_KEY` | **Yes** | random 64-char hex string |
| `EVD_EX_DB_DIR` | Yes | `/app/sample_databases` (set in `fly.toml`) |
| `PORT` | Yes | `8080` |
| `OLLAMA_BASE_URL` | optional | `http://localhost:11434` |
| `OLLAMA_MODEL` | optional | `qwen2.5:1.5b` |
| `OLLAMA_ANALYST_MODEL` | optional | `qwen2.5:1.5b` |
| `MOLECULE_ANSWER_MODEL` | optional | `gemma4:e2b` |
| `EVD3X_KG_PATH` | optional | `/app/evd3x_knowledge_graph.db` |
| `EVD3X_API_ADMIN_TOKEN` | optional | random hex (required to manage v1 keys) |
| `MAX_TABLES_IN_MEM` | optional | `6` (default) |
| `AGENT_ALWAYS_ON` | optional | `0` or `1` |

---

## Local development

```bash
# Clone the production app (this repo describes it; the actual code lives elsewhere)
cd /home/evd3x/app

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export FLASK_SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
export EVD_EX_DB_DIR=$PWD/sample_databases
export PORT=8080

python app.py            # development server
# or
gunicorn --workers=1 --threads=4 -b 0.0.0.0:8080 app:app
```

---

## Deploying

```bash
fly deploy
fly status
fly logs
```

For a fresh app:

```bash
fly launch          # interactive
fly secrets set FLASK_SECRET_KEY=...
fly secrets set EVD3X_API_ADMIN_TOKEN=...
fly deploy
```

---

## Memory budget

The app is tuned to live within ~1 GB of RAM:

| Component | Approx RAM |
|---|---|
| Python interpreter + Flask + deps | ~120 MB |
| LRU Parquet cache (6 hot tables) | ~150–250 MB |
| Flask-Caching SimpleCache | ≤50 MB |
| Per-request scan working set | 50–200 MB peak |
| Headroom + swap | balance |

If `string_interactions` and `gene_disease_associations` are both being scanned at the same time, the app momentarily exceeds 1 GB and uses swap; the 60-s health-check grace period and 120-s gunicorn timeout absorb that without the worker being killed.
