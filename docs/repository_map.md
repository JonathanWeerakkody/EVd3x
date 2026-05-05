# Repository Map

This repository is a transparent reference description of the EVd3x web application. It is **not** a deployable bundle; the live frontend HTML/CSS source and the production Flask `app.py` are not redistributed here.

## Top-level files

- [README.md](../README.md) — entry point and high-level overview
- [ARCHITECTURE.md](../ARCHITECTURE.md) — end-to-end runtime architecture
- [BACKEND.md](../BACKEND.md) — Flask `app.py` structure
- [FRONTEND.md](../FRONTEND.md) — frontend description (source excluded by design)
- [AGENT_LAYER.md](../AGENT_LAYER.md) — agent system: router, analyst, tools
- [API_REFERENCE.md](../API_REFERENCE.md) — every HTTP endpoint
- [DATA_SOURCES.md](../DATA_SOURCES.md) — upstream public databases
- [DATA_PIPELINE.md](../DATA_PIPELINE.md) — how the 17 tables are built
- [KNOWLEDGE_GRAPH.md](../KNOWLEDGE_GRAPH.md) — SQLite KG used by the agent
- [ANALYSIS_MODULES.md](../ANALYSIS_MODULES.md) — scientific algorithms
- [CACHING.md](../CACHING.md) — runtime caching strategy
- [DEPLOYMENT.md](../DEPLOYMENT.md) — Docker, Fly.io, gunicorn
- [CONFIG.md](../CONFIG.md) — env vars and runtime flags
- [TABLE_MANIFEST.md](../TABLE_MANIFEST.md) — index of the 17 canonical tables

## `tables/`

One detailed Markdown file per canonical Parquet table — schema, row count, joins, where it is used, and notes. Numbered 01–17.

## `docs/`

- [analysis_modules.md](analysis_modules.md) — extra notes on analysis modules
- [curated_table_recipes.md](curated_table_recipes.md) — extra notes on table-building recipes
- [license_and_terms.md](license_and_terms.md) — per-source licensing summary
- `repository_map.md` — this file

## `data/`

- `data_source_inventory.json` — machine-readable inventory of upstream sources

## `scripts/`

- `evd3x_table_recipes.py` — reference recipes for each canonical table (illustrative)
- `evd3x_analysis_modules.py` — reference Python implementations of the analysis modules
