# Agent Layer (`evd3x_agent/`)

The agent layer wraps the analysis core in a deterministic-first, LLM-optional reasoning loop. It is split across six Python files inside `evd3x_agent/`:

| File | Lines | Role |
|---|---:|---|
| `agent.py` | 1,336 | `SimpleAgent`, `SmolAgentWrapper`, `OllamaAgentWrapper`, `create_agent` |
| `tools.py` | 1,038 | 8 callable tool functions exposing the analysis substrate |
| `gemma4_router.py` | 1,436 | `Gemma4RouterAgent` (router) + `SessionAnalystAgent` (analyst) |
| `agent_routes.py` | 330 | Flask blueprint exposing `/api/agent/*` |
| `orchestration_runtime.py` | 208 | Cross-agent runtime state, KG snapshots, deep-link helpers |
| `streaming_executor.py` | 461 | SSE / chunked streaming for analyst responses |

---

## Two-LLM split: Router and Analyst

EVd3x runs **two distinct LLM roles**, both via Ollama's `/api/generate` endpoint:

### Router — `Gemma4RouterAgent`

- **Job**: classify intent + emit a JSON action plan.
- **Default model**: `qwen2.5:1.5b` (also supports `gemma4:e2b`).
- **Output schema** (strict):
  ```json
  {"intent": "...", "reply": "...", "modules": [...], "actions": [...]}
  ```
- **Fallback**: any malformed JSON, timeout, or Ollama unavailability triggers a fall-back to `SimpleAgent` (deterministic-only).
- **Context budget**: max 12 KB payload, 4 chat turns, 5 top entities, 3 tab summaries, KG context capped per role.

### Analyst — `SessionAnalystAgent`

- **Job**: explain the loaded session in grounded plain English (no fabrication).
- **Model**: separate, configured by `OLLAMA_ANALYST_MODEL`.
- **Output schema**:
  ```json
  {"reply": "...", "narration": "..."}
  ```
- **Streaming variant**: `streaming_executor.py` emits the response token-by-token over an SSE channel.
- **Deep-link injection**: appends tab links to the analyst's reply so the user can jump into the referenced analysis tabs.

### Runtime status

`get_gemma_runtime_status()` probes Ollama with a live test query, caches the result for 60 s, and exposes it via `/api/agent/runtime_status`.

---

## Tools — `tools.py`

Eight pure-Python tools, each callable both deterministically and from an agent action plan:

| Function | Role |
|---|---|
| `query_kg` | Multi-hop graph walk over the SQLite KG |
| `pathway_enrichment` | Hypergeometric test with BH-FDR over `gene_pathways` |
| `cell_specificity` | Z-score ranking over `cell_specificity_unified` |
| `communication` | Ligand-receptor signalling between cell types |
| `disease_lookup` | Disease association rollup over `gene_disease_associations` |
| `ev_evidence` | EV cargo evidence rows for a molecule |
| `curate_csv` | Export a session's results as a curated CSV bundle |
| `hypothesis_bridge` | Bridge-scoring across miRNA→mRNA→PPI for hypothesis generation |

Helpers `_conn()` (SQLite connection factory) and `_timed(fn)` (per-tool latency logging) are shared across all tools.

---

## Agent classes — `agent.py`

| Class / Function | Role |
|---|---|
| `ToolCall` | Dataclass capturing one tool invocation (name, args, result, latency) |
| `AgentTrace` | Structured record of an agent run (intents, tool calls, tokens) |
| `SimpleAgent` | Deterministic agent: regex/intent-routing only, no LLM |
| `SmolAgentWrapper` | Optional smolagents-compatible wrapper for fine-tuned model |
| `OllamaAgentWrapper` | Generic wrapper over an Ollama model |
| `create_agent(...)` | Factory: returns the right agent given env / config |
| `_create_smolagent(model_id)` | Builds a smolagents instance (lazy) |

---

## Routes — `agent_routes.py`

Registered as a Flask blueprint:

| Route | Method | Purpose |
|---|---|---|
| `/api/agent/query` | POST | Free-text agent query |
| `/api/agent/preset/<analysis_type>` | POST | Run a named preset (e.g. `cell_specificity`, `disease`) |
| `/api/agent/tools` | GET | List the 8 tools and their schemas |
| `/api/agent/export/<filename>` | GET | Download a tool-generated CSV |
| `/api/agent/demo` | POST | Demo flow (canned inputs) |
| `/demo` | GET | Render `templates/demo.html` |
| `/api/agent/table_builder` | POST | Build a custom table from session entities |

`app.py` adds further agent routes: `/api/agent/reverse_disease`, `/api/agent/reverse_cell_comm`, `/api/agent/reverse_evidence`, `/api/agent/runtime_status`, `/api/agent/result/<result_id>`.

---

## Orchestration — `orchestration_runtime.py`

- Captures **session snapshots** (loaded entities, tab states, KG context) keyed by a result ID.
- Provides deep-link generators (`{tab}?focus={node_id}`) so the analyst can return clickable references.
- Centralises KG context loading (avoids each tool reopening the SQLite connection).

---

## Streaming — `streaming_executor.py`

- Wraps the analyst with a generator that yields chunks compatible with the SPA's SSE consumer.
- Handles back-pressure, partial-JSON repair (LLMs occasionally emit malformed tokens), and graceful early termination on client disconnect.
- Exposed via `/api/chat/stream` in `app.py`.

---

## Models in the current release (v2.0)

The hosted site uses two untuned models served by Ollama 0.40.19: `qwen2.5:1.5b` (Qwen2.5-1.5B-Instruct) for routing, together with deterministic rules, and `gemma4:e2b` (Gemma 4 E2B) for streamed answers to open questions (`MOLECULE_ANSWER_MODEL`). Every answer that contains a number is checked against the retrieved records; if a number does not match, the record-based answer is shown instead.

## First-release fine-tuned adapter (v1.0)

The first public release used a fine-tuned variant of Qwen2.5-1.5B-Instruct, released at https://huggingface.co/jonbrees/evd3x-agent-lora-qwen15b:

- **Training**: QLoRA on Colab T4, 3 epochs, best `eval_loss=0.0588` (epoch 2).
- **Adapter**: `agent_training/phase2_runs/full_run/evd3x-agent-lora-qwen15b/` (r=16, α=32).
- **Merged model**: `agent_training/merged_model/` (Qwen2ForCausalLM, 28 layers, hidden=1536).
- **GGUF exports** (for Ollama / llama.cpp): `evd3x-qwen-1.5b-f16.gguf`, `evd3x-qwen-1.5b-q4km.gguf`.
- **Training corpus**: 153,644 embeddings, 3,790 single-turn pairs, 450 dialogues, 438 eval rows across 15 intent categories.

The manuscript's held-out (424 examples) and stress (621 prompts) evaluations were run on this adapter; the current untuned models were evaluated separately (Supplementary Figure S11).
