# Table 12 — `gene_annotations.parquet`

Compact secreted / membrane flags for every gene. Used as a fast first-pass filter for "could this gene plausibly be EV cargo / signalling?"

## Quick stats

| Metric | Value |
|---|---|
| Rows | 19,424 |
| Columns | 3 |
| File size | 0.16 MB |
| Primary key | `gene_symbol` |
| Upstream sources | UniProt subcellular keywords, HPA secretome / membrane proteome |

## Schema

| Column | Type | Description |
|---|---|---|
| `gene_symbol` | string | HGNC symbol. |
| `is_secreted` | bool | True if the protein is annotated as secreted (signal peptide, predicted secretome). |
| `is_membrane` | bool | True if the protein is annotated as membrane-associated (transmembrane domain, lipid anchor). |

## Where it is used

- **`/api/details`** — chip badges on the gene/protein header (`secreted`, `membrane`).
- **Cell-communication scoring** — ligand candidates are pre-filtered by `is_secreted`; receptor candidates by `is_membrane`. This dramatically reduces the candidate space.
- **Agent tool `communication`** — same prefilter.

## Joins

- `gene_symbol` ↔ `genes.Gene_Symbol`

## Notes

- Some genes are flagged for both (e.g. shed membrane proteins). Both flags can be true.
- ~19 k rows × 3 small columns → 0.16 MB total. This table is always cheap to read fully.
