# Table 09 — `miRNA_expression.parquet`

miRNA expression / localization evidence. The miRNA counterpart to `gene_expression.parquet`.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 291,427 |
| Columns | 8 |
| File size | 4.00 MB |
| Composite key | (`miRBase_ID`, `Localization_Specific`, `Source_Database`, `Evidence_Type`) |
| Upstream sources | mirMine, miRNA Atlas, RNALocate |

## Schema

| Column | Type | Description |
|---|---|---|
| `miRBase_ID` | string | miRBase mature accession. Joins to `miRNAs.miRBase_ID`. |
| `Localization_System` | string | High-level system / tissue group. |
| `Localization_Specific` | string | Specific tissue or cell line. |
| `Expression_Value` | double | Source-specific expression value (e.g. RPM, normalised counts). |
| `Expression_Level` | string | Categorical: `Not detected`, `Low`, `Medium`, `High`. |
| `Normalized_Score_0_1` | double | Per-source value rescaled to [0, 1] for cross-source comparison. |
| `Source_Database` | string | `mirMine`, `miRNA_Atlas`, `RNALocate`, … |
| `Evidence_Type` | string | `RNA-seq`, `microarray`, `qPCR`, `localization`. |

## Where it is used

- **`/api/collective_tissue`** — tissue rollup includes miRNA evidence as well as gene evidence.
- **`/api/ranked_tissues`** — miRNA tissue ranks side-by-side with gene tissue ranks.
- **`/api/details`** — miRNA detail panel expression section.
- **`/api/cell_specificity`** — when the seed is a miRNA, the upstream→downstream expansion uses this table for the miRNA arm.

## Joins

- `miRBase_ID` ↔ `miRNAs.miRBase_ID`

## Notes

- `Normalized_Score_0_1` is the recommended column for cross-source comparison; raw `Expression_Value` units differ by source.
- Coverage is denser for canonical, well-studied miRNAs (`hsa-miR-21`, `hsa-let-7a`, …) and sparser for low-abundance miRNAs.
