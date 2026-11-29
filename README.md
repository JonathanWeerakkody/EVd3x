# EVd3x — Public Repository

**EVd3x** is an interactive web platform for exploring extracellular vesicle (EV) cargo — miRNAs, genes, and proteins — across biological contexts (tissues, cells, diseases, pathways, ligand-receptor signalling, and protein-protein interactions).

The manuscript snapshot harmonizes **28 upstream public resources** into **17 analysis tables**. Current site counters reflect the active evidence views. See [the resource registry](docs/upstream_resources.json) for the 28 upstream entries.

Live platform: <https://evd3x.com>

Public repository: <https://github.com/JonathanWeerakkody/EVd3x>

This repository is a **transparent reference description and analysis-code release** for EVd3x: backend design, agent layer, data substrate, APIs, table schemas, local analysis code, and the 17 canonical Parquet tables. It intentionally excludes manuscript files and frontend HTML/CSS source files.

---

## Repository scope

What this repo contains:

- Full architecture description of the running web app
- Detailed backend route/endpoint reference (all Flask routes)
- Agent layer description (router, analyst, tools, orchestration runtime)
- **Per-table documentation for all 17 canonical Parquet tables** (see [`tables/`](tables/))
- **The 17 canonical Parquet tables** in [`data/tables/`](data/tables/)
- Machine-readable schema contract in [`schemas/canonical_tables.json`](schemas/canonical_tables.json)
- Reusable local analysis and validation package in [`evd3x/`](evd3x/), with individual modules in [`evd3x/analysis/`](evd3x/analysis/)
- Command-line tools for validation and manifest generation
- Separate runnable analysis workflows in [`analyses/`](analyses/)
- Data pipeline description (how the 17 tables are built from public sources)
- Deployment configuration (Docker, Fly.io, environment variables)
- Knowledge-graph SQLite layer description
- Caching strategy and runtime behaviour
- Analysis-module recipes (pathway enrichment, cell specificity, LR scoring, PPI, …)

What this repo intentionally does NOT contain:

- Frontend source: `templates/index.html`, `static/css/*`, the 18,000-line `static/js/app.js` bundle
- Raw upstream database dumps beyond the 17 curated canonical Parquet tables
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
├── ANALYSIS_CODE.md           # Installable local package and CLI usage
├── UPLOAD_GUIDE.md            # Table upload / release guidance
├── CACHING.md                 # LRU table cache + Flask-Caching
├── DEPLOYMENT.md              # Docker, Fly.io, gunicorn, env vars
├── CONFIG.md                  # Runtime flags, feature toggles
├── TABLE_MANIFEST.md          # Index of the 17 tables → per-table docs
├── pyproject.toml             # Installable Python package metadata
├── evd3x/                     # Table IO, validation, CLI, and split analysis modules
├── schemas/                   # Machine-readable table schema contract
├── examples/                  # Minimal local analysis example
├── analyses/                  # One runnable script per analysis workflow
├── tests/                     # Package smoke tests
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
│   ├── README.md
│   ├── data_source_inventory.json   # Machine-readable upstream-source inventory
│   ├── local_table_manifest.tsv     # Validation manifest for included Parquets
│   └── tables/                      # The 17 canonical Parquet files
├── scripts/
│   ├── evd3x_table_recipes.py       # How each canonical table is built
│   └── evd3x_analysis_modules.py    # Reference scientific algorithms
├── requirements.txt
└── .gitignore
```

---

## Quick start

Install the lightweight reference package:

```bash
pip install -e .
```

List and validate the included canonical tables:

```bash
evd3x list-tables
evd3x validate --tables-dir data/tables
evd3x manifest --tables-dir data/tables --out data/local_table_manifest.tsv
```

Run a small local analysis example:

```bash
python examples/analysis_quickstart.py
```

The 17 Parquet files are included under `data/tables/` with validated column names and row counts. The schema contract lives in `schemas/canonical_tables.json`.

## Analysis module code

The reference analysis implementation is split into individual modules under `evd3x/analysis/`:

| Module | Main use |
|---|---|
| `pathway.py` | pathway enrichment and FDR correction |
| `ev_evidence.py` | EV cargo filters, joins, summaries, and scores |
| `mirna_targets.py` | target expansion and experimental versus predicted labels |
| `disease.py` | disease grouping and disease context |
| `cell_specificity.py` | cell context z scoring and ranking |
| `ligand_receptor.py` | LR matching and cell to cell communication |
| `ppi.py` | STRING filtering and neighbor expansion |
| `bridge.py` | hypothesis bridge scoring |
| `network.py` | simple node and edge helpers |
| `reverse.py` | reverse disease, EV evidence, and communication workflows |

The package root keeps compatibility exports, so `from evd3x.analysis import pathway_enrichment` still works.

## Runnable analyses

The `analyses/` folder contains one script per available analysis:

| Script | Analysis |
|---|---|
| `01_ev_evidence.py` | EV cargo evidence lookup and scoring |
| `02_pathway_enrichment.py` | pathway enrichment |
| `03_mirna_targets.py` | miRNA targets and upstream miRNA lookup |
| `04_disease_context.py` | disease query and collective disease support |
| `05_cell_specificity.py` | cell specificity ranking |
| `06_ligand_receptor.py` | ligand receptor matching and communication |
| `07_ppi_network.py` | STRING PPI edge filtering and neighbor expansion |
| `08_bridge_candidates.py` | miRNA target bridge candidates |
| `09_reverse_workflows.py` | reverse disease, evidence, and communication workflows |
| `10_network_records.py` | simple Cytoscape style node and edge records |

See [analyses/README.md](analyses/README.md) for commands and required tables.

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
| Hosted app | Hetzner, with Nginx proxying a Gunicorn service |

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
| 11 | [ligand_receptor_pairs_full](tables/11_ligand_receptor_pairs_full.md) | 25,779 | 7 | 1.34 MB | Archived interaction candidates with imported roles |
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
@article {Ouares2026.05.06.723262,
	author = {Ouares, Karima Ait and Weerakkody, Jonathan S.},
	title = {EVd3x: a source-attributed multi-omic platform for mapping extracellular vesicle cargo evidence},
	elocation-id = {2026.05.06.723262},
	year = {2026},
	doi = {10.64898/2026.05.06.723262},
	publisher = {Cold Spring Harbor Laboratory},
	abstract = {Extracellular vesicle (EV) studies increasingly generate mixed cargo lists that include genes, proteins, miRNAs, biofluids, cell contexts, disease labels, pathways, and interaction networks. The central interpretive challenge is determining which source supports each record and what level of biological claim that source can justify. We developed EVd3x, a source-attributed multi-omic platform that integrates 28 public resources into 17 canonical Apache Parquet analysis tables and converts molecule, disease, or natural-language queries into a reusable analysis state. The same state can be inspected across linked evidence layers for EV cargo, disease aggregation, pathway enrichment, cell context, ligand{\textendash}receptor evidence, miRNA{\textendash}target support, STRING protein{\textendash}protein interactions, and exportable source rows. We evaluated EVd3x using the disease-first query {\textquotedblleft}early onset Alzheimer{\textquoteright}s disease with behavioral disturbance.{\textquotedblright} The query resolved a PSEN1-centered state with 5 seeds, 109 nodes, and 197 edges, and exported 647 EV evidence rows, 4,053 disease rows, 2,204 pathway rows, 3,555 cell-context/communication/ligand{\textendash}receptor rows, and 4,032 bridge rows. EVd3x recovered familial Alzheimer disease type 3, γ-secretase and Notch context, nervous-system pathway terms, oligodendrocyte-to-astrocyte communication hypotheses, and PSEN1 bridges in which six queried miRNAs, including hsa-miR-107, target PSEN1 directly. These outputs are reported as separable evidence layers rather than as a composite proof score. A table-backed research assistant fine-tuned from Qwen2.5-1.5B-Instruct with QLoRA routes natural-language requests through deterministic retrieval before optional synthesis. EVd3x supports transparent EV hypothesis generation by preserving source attribution from query to export.Competing Interest StatementThe authors have declared no competing interest.Robert E. Leet and Clara Guthrie Patterson Trust Mentored Research Award, Bank of America, Private Bank, Trustee},
	URL = {https://www.biorxiv.org/content/early/2026/05/11/2026.05.06.723262},
	eprint = {https://www.biorxiv.org/content/early/2026/05/11/2026.05.06.723262.full.pdf},
	journal = {bioRxiv}
}
```

## Licence

Code: see repository licence (to be added by the user).
Data: derived tables are subject to the licences of the upstream sources listed in [DATA_SOURCES.md](DATA_SOURCES.md) and `docs/license_and_terms.md`.
