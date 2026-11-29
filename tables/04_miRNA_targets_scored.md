# Table 04 — `miRNA_targets_scored.parquet`

Scored miRNA→gene target interactions. The largest "edge" table in the network model — every miRNA→target edge in the Cytoscape graph comes from here.

## Quick stats

| Metric | Value |
|---|---|
| Rows | **2,639,746** |
| Columns | 4 |
| File size | 5.56 MB |
| Composite key | (`miRNA_ID`, `Gene_ID`, `Source_Database`) |
| Upstream sources | miRTarBase, TarBase, TargetScan |

## Schema

| Column | Type | Description |
|---|---|---|
| `miRNA_ID` | string | miRBase mature accession (links to `miRNAs.miRBase_ID`). |
| `Gene_ID` | string | Ensembl gene ID (links to `genes.Gene_ID`). |
| `Confidence_Score` | double | Consolidated review score on the 0–10 scale. |
| `Source_Database` | string | `Scored` in this consolidated snapshot. |

## Scoring conventions

The processor combines assay annotations from miRTarBase and DIANA-TarBase with eligible TargetScan seed-match and conservation information. Example terms include 4 points for a luciferase reporter assay, 3 for CLIP, and 2.5 for Western blot or pSILAC. The result is capped at 10. The canonical table stores one consolidated score per pair. Its `Scored` tag refers to the combined processing, and assay-level evidence comes from the upstream inputs. The 0–1 expression normalization is a separate quantity.

## Where it is used

- **`/api/pathway`** — primary driver of miRNA→gene edges in network graphs.
- **`/api/all_targets`** / `/api/all_targets_export` — full target list for a miRNA, with optional `min_score` filter.
- **`/api/upstream_mirnas`** — reverse lookup: miRNAs targeting a given gene (`WHERE Gene_ID = ? ORDER BY Confidence_Score DESC`).
- **Pathway enrichment, disease analysis, cell communication** — all expand a miRNA seed into its target set before scoring.

## Filters used at runtime

- Any target confidence threshold uses the 0–10 scale.
- Per-source evidence review requires the upstream records and their annotations.

## Joins

- `miRNA_ID` ↔ `miRNAs.miRBase_ID`
- `Gene_ID` ↔ `genes.Gene_ID`

## Notes

- Despite 2.6 M rows, the file is only 5.56 MB because the values are highly compressible (string IDs and a consolidated source label). Column pruning + predicate pushdown make queries fast even without an explicit index.
- The web app uses filtered scans for this table.
