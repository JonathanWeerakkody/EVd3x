# Table 08 — `gene_expression.parquet`

Gene expression and tissue/localization context. One of the largest tables — drives the tissue panel and the cell-specificity z-scoring.

## Quick stats

| Metric | Value |
|---|---|
| Rows | **2,479,776** |
| Columns | 11 |
| File size | 5.98 MB |
| Composite key | (`Gene_ID`, `Localization_Specific`, `Source_Database`, `Evidence_Type`) |
| Upstream sources | Human Protein Atlas (HPA), RNALocate |

## Schema

| Column | Type | Description |
|---|---|---|
| `Gene_ID` | string | Ensembl gene ID. Joins to `genes.Gene_ID`. |
| `Localization_System` | string | High-level system or tissue group (e.g. `nervous system`, `immune system`). |
| `Localization_Specific` | string | Specific tissue / sub-region (e.g. `cerebral cortex`, `hippocampus`). |
| `Source_Database` | string | `HPA`, `RNALocate`, etc. |
| `Evidence_Type` | string | `protein`, `RNA`, `combined`. |
| `Normalized_Score` | double | Combined evidence score in [0, 1]. |
| `Protein_Score_Normalized` | double | Protein-level evidence score (HPA antibody-based). |
| `Protein_Level` | string | HPA categorical level: `Not detected`, `Low`, `Medium`, `High`. |
| `RNA_TPM` | double | Bulk RNA expression in TPM (where available). |
| `RNALocate_Score` | double | RNALocate-derived subcellular score. |
| `Tissue_Raw` | string | Untransformed tissue label from the source (kept for traceability). |

## Where it is used

- **`/api/collective_tissue`** — tissue rollup for a collection of genes.
- **`/api/ranked_tissues`** / `/api/available_tissues` — tissue rankings and supported-tissue list.
- **`/api/cell_specificity`** — combined with `cell_specificity_unified` for cell-vs-tissue z-scoring.
- **`/api/details`** — expression section in the gene detail panel (TPM ladder, protein-level chip).

## Filters used at runtime

- `Normalized_Score >= 0.5` is the default tissue-relevance threshold.
- `Localization_Specific = ?` for filtering to one tissue.
- `Evidence_Type = 'combined'` is the preferred default; the UI exposes a toggle for protein-only or RNA-only.

## Joins

- `Gene_ID` ↔ `genes.Gene_ID`

## Notes

- This is the largest gene-keyed table after `miRNA_targets_scored` and `string_interactions`. Always LRU-resident.
- Tissue terms are not yet mapped to a single ontology (UBERON migration is on the roadmap). For now, `Tissue_Raw` is preserved alongside the cleaned label.
