# Repository Map

This repository is a transparent reference release for EVd3x. It includes documentation, schema validation, reusable analysis code and the manuscript case-study scripts and results; the 17 canonical Parquet tables are not distributed. It does not include manuscript files, secrets, or frontend HTML/CSS source.

## Top-level files

- [README.md](../README.md) — entry point and high-level overview
- [ARCHITECTURE.md](../ARCHITECTURE.md) — end-to-end runtime architecture
- [BACKEND.md](../BACKEND.md) — Flask `app.py` structure
- [FRONTEND.md](../FRONTEND.md) — frontend behaviour description; source excluded by design
- [AGENT_LAYER.md](../AGENT_LAYER.md) — agent system: router, analyst, tools
- [API_REFERENCE.md](../API_REFERENCE.md) — HTTP endpoint reference
- [DATA_SOURCES.md](../DATA_SOURCES.md) — upstream public databases
- [DATA_PIPELINE.md](../DATA_PIPELINE.md) — how the 17 tables are built
- [KNOWLEDGE_GRAPH.md](../KNOWLEDGE_GRAPH.md) — SQLite KG used by the agent
- [ANALYSIS_MODULES.md](../ANALYSIS_MODULES.md) — scientific algorithms
- [ANALYSIS_CODE.md](../ANALYSIS_CODE.md) — local Python package and CLI usage
- [UPLOAD_GUIDE.md](../UPLOAD_GUIDE.md) — table refresh and GitHub release guidance
- [CACHING.md](../CACHING.md) — runtime caching strategy
- [DEPLOYMENT.md](../DEPLOYMENT.md) — Docker, Fly.io, gunicorn
- [CONFIG.md](../CONFIG.md) — environment variables and runtime flags
- [TABLE_MANIFEST.md](../TABLE_MANIFEST.md) — index of the 17 canonical tables

## `evd3x/`

Installable local package for the public release:

- `table_registry.py` — reads `schemas/canonical_tables.json`
- `io.py` — table loading, validation, manifest generation
- `analysis.py` — transparent pathway, EV evidence, disease, cell, LR, and STRING helper functions
- `cli.py` — `evd3x list-tables`, `evd3x validate`, and `evd3x manifest`

## `schemas/`

- `canonical_tables.json` — machine-readable schema and row-count contract for all 17 Parquet tables

## `data/`

- `data_source_inventory.json` — machine-readable inventory of upstream sources
- `local_table_manifest.tsv` — row counts and schema check of the release tables
- `tables/` — the 17 canonical Parquet files

## `tables/`

One detailed Markdown file per canonical Parquet table: schema, row count, joins, where it is used, and interpretation notes.

## `examples/`

- `analysis_quickstart.py` — minimal script showing local table loading plus EV evidence and pathway analysis

## `scripts/`

- `evd3x_table_recipes.py` — reference recipes for each canonical table
- `evd3x_analysis_modules.py` — standalone compact implementations of analysis modules

## `tests/`

- `test_table_registry.py` — smoke tests for the schema registry
