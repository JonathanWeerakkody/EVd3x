# Table 13 — `subcellular_location.parquet`

HPA-derived subcellular localisation, with reliability and variation flags. Powers the subcellular-location section of the gene detail panel.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 13,534 |
| Columns | 14 |
| File size | 0.35 MB |
| Primary key | `gene` |
| Upstream sources | Human Protein Atlas (subcellular section), RNALocate |

## Schema

| Column | Type | Description |
|---|---|---|
| `gene` | string | Ensembl gene ID. Joins to `genes.Gene_ID`. |
| `gene_name` | string | HGNC symbol. |
| `reliability` | string | HPA reliability call (`Enhanced`, `Supported`, `Approved`, `Uncertain`). |
| `main_location` | string | Primary subcellular compartment(s), comma-joined. |
| `additional_location` | string | Secondary compartments. |
| `extracellular_location` | string | Extracellular / vesicular sub-compartment if applicable. |
| `enhanced` | string | HPA "enhanced" annotation evidence. |
| `supported` | string | HPA "supported" evidence. |
| `approved` | string | HPA "approved" evidence. |
| `uncertain` | string | HPA "uncertain" evidence. |
| `single-cell_variation_intensity` | string | Single-cell variation in expression intensity. |
| `single-cell_variation_spatial` | string | Single-cell variation in spatial pattern. |
| `cell_cycle_dependency` | string | Whether localisation depends on cell-cycle phase. |
| `go_id` | string | GO cellular-component ID(s). |

## Where it is used

- **`/api/details`** — subcellular-location pill row in the gene detail panel.
- **Filters in cell-communication scoring** — extracellular-localised genes are prioritised as ligand candidates.
- **`/api/pathway`** node tooltips show main subcellular location.

## Joins

- `gene` ↔ `genes.Gene_ID`
- `gene_name` ↔ `genes.Gene_Symbol`

## Notes

- Hyphens in column names (`single-cell_variation_intensity`, `single-cell_variation_spatial`) are preserved from the upstream HPA TSV. Code that reads these columns must quote/escape them appropriately.
- Coverage is restricted to genes for which HPA has antibody-validation data (~13.5 k of ~21.7 k genes).
