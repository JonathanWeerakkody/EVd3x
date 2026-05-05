# EVd3x — Public Repository

**EVd3x** is an interactive web platform for exploring extracellular-vesicle (EV) cargo — miRNAs, genes, and proteins — across biological contexts (tissues, cells, diseases, pathways, ligand-receptor signalling, and protein-protein interactions).

Live platform: <https://evd3x.com>

This repository is a **transparent reference description** of the entire EVd3x web application: backend, agent layer, data substrate, deployment, and APIs. It is intentionally a documentation/reference repo — **frontend HTML and CSS source files are not included**. Everything else needed to understand how the platform works is described here.

---

## Repository scope

What this repo contains:

- Full architecture description of the running web app
- Detailed backend route/endpoint reference (all Flask routes)
- Agent layer description (router, analyst, tools, orchestration runtime)
- **Per-table documentation for all 17 canonical Parquet tables** (see [`tables/`](tables/))
- Data pipeline description (how the 17 tables are built from public sources)
- Deployment configuration (Docker, Fly.io, environment variables)
- Knowledge-graph SQLite layer description
- Caching strategy and runtime behaviour
- Analysis-module recipes (pathway enrichment, cell specificity, LR scoring, PPI, …)

What this repo intentionally does NOT contain:

- Frontend source: `templates/index.html`, `static/css/*`, the 18,000-line `static/js/app.js` bundle
- Raw upstream database dumps (subject to upstream licences)
- Secrets, deployment credentials, API keys
- Paper / manuscript text and figures

---

## Top-level layout

```
github_repo/
├── README.md                  # This file
├── ARCHITECTURE.md            # End-to-end runtime architecture
├── BACKEND.md                 # Flask app.py — modules, helpers, request flow
├── FRONTEND.md                # JS/UI structure (no source)
├── AGENT_LAYER.md             # Router, analyst, tools, orchestrator
├── API_REFERENCE.md           # All HTTP endpoints (internal + v1 public)
├── DATA_SOURCES.md            # 28 upstream sources → 17 canonical tables
├── DATA_PIPELINE.md           # Build/refresh recipes for each table
├── KNOWLEDGE_GRAPH.md         # SQLite KG construction + schema
├── ANALYSIS_MODULES.md        # Scientific analysis algorithms
├── CACHING.md                 # LRU table cache + Flask-Caching
├── DEPLOYMENT.md              # Docker, Fly.io, gunicorn, env vars
├── CONFIG.md                  # Runtime flags, feature toggles
├── TABLE_MANIFEST.md          # Index of the 17 tables → per-table docs
├── tables/                    # 17 detailed per-table descriptions
│   ├── 01_miRNAs.md
│   ├── 02_genes.md
│   ├── 03_proteins.md
│   ├── 04_miRNA_targets_scored.md
│   ├── 05_gene_pathways.md
│   ├── 06_ev_evidence.md
│   ├── 07_publication_details.md
│   ├── 08_gene_expression.md
│   ├── 09_miRNA_expression.md
│   ├── 10_cell_specificity_unified.md
│   ├── 11_ligand_receptor_pairs_full.md
│   ├── 12_gene_annotations.md
│   ├── 13_subcellular_location.md
│   ├── 14_gene_disease_associations.md
│   ├── 15_mirna_disease_associations.md
│   ├── 16_molecule_summary_data.md
│   └── 17_string_interactions.md
├── docs/
│   ├── analysis_modules.md
│   ├── curated_table_recipes.md
│   ├── license_and_terms.md
│   └── repository_map.md
├── data/
│   └── data_source_inventory.json   # Machine-readable upstream-source inventory
├── scripts/
│   ├── evd3x_table_recipes.py       # How each canonical table is built
│   └── evd3x_analysis_modules.py    # Reference scientific algorithms
├── requirements.txt
└── .gitignore
```

---

## Stack at a glance

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Flask 3.x, Gunicorn (1 worker, 4 threads) |
| Data | Apache Parquet via PyArrow (lazy column scanning, LRU cache, max 6 tables in RAM) |
| Knowledge graph | SQLite (`evd3x_knowledge_graph.db`), built from canonical Parquets |
| Caching | Flask-Caching SimpleCache (in-process) + custom LRU table cache |
| Numerics | NumPy, SciPy (hypergeometric tests, BH-FDR), pandas |
| Visualisation | Cytoscape.js network graphs + D3.js charts (frontend) |
| Agent — router | Gemma3 / Qwen2.5-1.5B via Ollama, deterministic JSON intent router |
| Agent — analyst | Local LLM (Ollama) for grounded plain-English explanations |
| Agent — fine-tuned | QLoRA on Qwen2.5-1.5B-Instruct, GGUF exports (f16, q4_k_m) |
| Deploy | Docker → Fly.io (`evdex-app`, `iad` region) |

---

## The 17 canonical tables (quick index)

| # | Table | Rows | Columns | Size | Purpose |
|---|---|---:|---:|---:|---|
| 1 | [miRNAs](tables/01_miRNAs.md) | 2,656 | 9 | 0.18 MB | Canonical miRNA dictionary (miRBase) |
| 2 | [genes](tables/02_genes.md) | 21,763 | 13 | 5.65 MB | Canonical gene dictionary (Ensembl) |
| 3 | [proteins](tables/03_proteins.md) | 19,343 | 14 | 20.96 MB | Canonical protein dictionary (UniProt) |
| 4 | [miRNA_targets_scored](tables/04_miRNA_targets_scored.md) | 2,639,746 | 4 | 5.56 MB | Scored miRNA→gene target interactions |
| 5 | [gene_pathways](tables/05_gene_pathways.md) | 404,758 | 5 | 11.76 MB | Gene-to-pathway memberships |
| 6 | [ev_evidence](tables/06_ev_evidence.md) | 234,090 | 8 | 1.05 MB | EV cargo provenance (sample, isolation, PMID) |
| 7 | [publication_details](tables/07_publication_details.md) | 3,350 | 9 | 0.31 MB | EV-TRACK-linked publication metadata |
| 8 | [gene_expression](tables/08_gene_expression.md) | 2,479,776 | 11 | 5.98 MB | Gene tissue/localization expression |
| 9 | [miRNA_expression](tables/09_miRNA_expression.md) | 291,427 | 8 | 4.00 MB | miRNA tissue/localization expression |
| 10 | [cell_specificity_unified](tables/10_cell_specificity_unified.md) | 1,587,444 | 8 | 3.60 MB | Cell-type marker + expression evidence |
| 11 | [ligand_receptor_pairs_full](tables/11_ligand_receptor_pairs_full.md) | 25,779 | 7 | 1.34 MB | Curated ligand-receptor interactions |
| 12 | [gene_annotations](tables/12_gene_annotations.md) | 19,424 | 3 | 0.16 MB | Secreted / membrane flags |
| 13 | [subcellular_location](tables/13_subcellular_location.md) | 13,534 | 14 | 0.35 MB | HPA subcellular localisation |
| 14 | [gene_disease_associations](tables/14_gene_disease_associations.md) | 501,157 | 16 | 27.18 MB | Gene-disease evidence (DisGeNET) |
| 15 | [mirna_disease_associations](tables/15_mirna_disease_associations.md) | 145 | 17 | 0.02 MB | miRNA-disease evidence |
| 16 | [molecule_summary_data](tables/16_molecule_summary_data.md) | 43,762 | 26 | 26.30 MB | Unified molecule summary (gene/protein/miRNA) |
| 17 | [string_interactions](tables/17_string_interactions.md) | 13,715,404 | 10 | 91.54 MB | STRING PPI evidence channels |

Auxiliary runtime caches (excluded from the canonical 17 because they are display/runtime helpers): `mirna_annotation_cache.parquet`, `gene_description_cache.parquet`, `protein_description_cache.parquet`.

---

## Public API endpoints

The platform exposes >50 endpoints. They fall into five buckets:

- **Internal UI endpoints** (`/api/*`) — power the SPA frontend
- **External API v1** (`/api/v1/*`) — key-secured, OpenAPI-described
- **Agent endpoints** (`/api/agent/*`) — query, tools, presets, streaming
- **Chat endpoints** (`/api/chat`, `/api/chat/stream`) — deterministic intent router
- **Static / metadata** (`/`, `/llms.txt`, `/robots.txt`, `/sitemap.xml`)

Full reference: [API_REFERENCE.md](API_REFERENCE.md).

---

## Citation

```bibtex
@misc{evd3x,
  title        = {EVd3x: an interactive platform for extracellular-vesicle cargo analysis},
  author       = {Weerakkody, Jonathan S. and Ait Ouares, Karima},
  howpublished = {\url{https://evd3x.com}}
}
```

## Licence

Code: see repository licence (to be added by the user).
Data: derived tables are subject to the licences of the upstream sources listed in [DATA_SOURCES.md](DATA_SOURCES.md) and `docs/license_and_terms.md`.
