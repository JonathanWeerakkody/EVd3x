# Table 17 — `string_interactions.parquet`

STRING protein-protein interaction (PPI) network. The largest table in the platform, both in row count and file size. Powers the **PPI** tab and the bridge-scoring tool.

## Quick stats

| Metric | Value |
|---|---|
| Rows | **13,715,404** |
| Columns | 10 |
| File size | **91.54 MB** |
| Composite key | (`protein1`, `protein2`) |
| Upstream source | STRING-DB (human, full network) |

## Schema

| Column | Type | Description |
|---|---|---|
| `protein1` | string | Ensembl protein ID (ENSP) of the first interactor. Joins to `molecule_summary_data.ensp_id`. |
| `protein2` | string | ENSP of the second interactor. |
| `neighborhood` | int64 | STRING evidence channel: genomic neighborhood (0–1000). |
| `fusion` | int64 | Channel: gene fusion. |
| `cooccurence` | int64 | Channel: phylogenetic co-occurrence. |
| `coexpression` | int64 | Channel: co-expression. |
| `experimental` | int64 | Channel: experimental evidence (Y2H, AP-MS, …). |
| `database` | int64 | Channel: curated database evidence. |
| `textmining` | int64 | Channel: literature text-mining. |
| `combined_score` | int64 | STRING combined score (0–1000). |

## Where it is used

- **`/api/ppi_network`** — STRING graph for a seed set, with edges filtered by `combined_score`.
- **`/api/ppi_expand`** — extend an existing PPI subgraph by one hop.
- **Agent tool `hypothesis_bridge`** — bridge-scoring across miRNA → mRNA → PPI for hypothesis generation.
- **Disease-context analyses** — PPI bridges connect disease-associated genes that are not direct targets.

## Filters used at runtime

- `combined_score >= 700` (high confidence) is the default UI threshold; the user can lower to 400 (medium) or raise to 900 (highest).
- Channel-specific filters (e.g. `experimental >= 700`) are exposed for evidence-type-restricted views.
- The query gene set is mapped to ENSP via `molecule_summary_data.ensp_id` before scanning this table.

## Joins

- `protein1` / `protein2` ↔ `molecule_summary_data.ensp_id`
- Indirectly to genes via `molecule_summary_data.related_gene_id` ↔ `genes.Gene_ID`

## Performance notes

- This is the **single largest table** and the dominant memory consumer when resident. Strategy:
  - PyArrow predicate pushdown filters on `protein1` / `protein2` before materialising rows.
  - Two scans run in sequence: `WHERE protein1 IN (seeds)` and `WHERE protein2 IN (seeds)`, then results are unioned.
  - The full table is **not** held in the LRU cache — it's scanned on demand to keep RAM usage stable on Fly.io's 1 GB tier.
- Expansion (`/api/ppi_expand`) caps the new neighbour count to keep response payloads manageable (default 50, max 200).

## Notes

- All ten channels are preserved (not just `combined_score`) so the UI can colour edges by evidence type and the user can filter by specific channels.
- STRING's licence permits academic redistribution of derived networks; commercial use requires their permission. See `docs/license_and_terms.md`.
