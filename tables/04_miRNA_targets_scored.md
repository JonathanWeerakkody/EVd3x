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
| `Confidence_Score` | double | Per-source normalised confidence in [0, 1]. |
| `Source_Database` | string | One of `miRTarBase`, `TarBase`, `TargetScan`. |

## Scoring conventions

- **miRTarBase** — score derived from "strong" vs "weak" experimental evidence flags; strong = 1.0, weak ≈ 0.5, predicted ≈ 0.2.
- **TarBase** — uses the curated direct-evidence flag; CLIP / luciferase reporter → 1.0, indirect → ≈0.3.
- **TargetScan** — uses `context++ score` rescaled into [0, 1]; high context++ → high confidence.

When the same (miRNA, gene) pair appears in multiple sources, the platform takes the **maximum** Confidence_Score for display and the **union** of `Source_Database` values for evidence panels.

## Where it is used

- **`/api/pathway`** — primary driver of miRNA→gene edges in network graphs.
- **`/api/all_targets`** / `/api/all_targets_export` — full target list for a miRNA, with optional `min_score` filter.
- **`/api/upstream_mirnas`** — reverse lookup: miRNAs targeting a given gene (`WHERE Gene_ID = ? ORDER BY Confidence_Score DESC`).
- **Pathway enrichment, disease analysis, cell communication** — all expand a miRNA seed into its target set before scoring.

## Filters used at runtime

- `Confidence_Score >= 0.7` is the default UI threshold (configurable).
- `Source_Database IN (...)` lets the user restrict to a single source.
- `LIMIT` is applied after sorting by `Confidence_Score DESC`.

## Joins

- `miRNA_ID` ↔ `miRNAs.miRBase_ID`
- `Gene_ID` ↔ `genes.Gene_ID`

## Notes

- Despite 2.6 M rows, the file is only 5.56 MB because the values are highly compressible (string IDs, three source labels). Column pruning + predicate pushdown make queries fast even without an explicit index.
- This is one of the LRU-cache hot tables (almost always resident in RAM at runtime).
