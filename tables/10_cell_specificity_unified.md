# Table 10 — `cell_specificity_unified.parquet`

Cell-type-resolved expression and marker evidence. Drives the **cell specificity** tab.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 1,587,444 |
| Columns | 8 |
| File size | 3.60 MB |
| Composite key | (`Gene_ID`, `Cell_Type`, `Source`) |
| Upstream sources | CellMarker, PanglaoDB, Human Protein Atlas (single-cell) |

## Schema

| Column | Type | Description |
|---|---|---|
| `Gene_ID` | string | Ensembl gene ID. Joins to `genes.Gene_ID`. |
| `Gene_Symbol` | string | HGNC symbol (denormalised for display speed). |
| `Cell_Type` | string | Cell type label (e.g. `Microglial cell`, `Astrocyte`, `CD8+ T cell`). |
| `System` | string | Higher-level system grouping (e.g. `Nervous system`, `Immune system`). |
| `Expression_Value` | double | Per-source expression magnitude (e.g. nTPM, mean expression). |
| `Expression_Level` | string | `Not detected` / `Low` / `Medium` / `High`. |
| `Source` | string | `CellMarker`, `PanglaoDB`, `HPA_single_cell`. |
| `Is_Marker` | bool | True if the source flags this gene as a canonical marker for the cell type. |

## Where it is used

- **`/api/cell_specificity` (POST)** — the central endpoint. Computes a per-cell-type **z-score** of the gene's expression versus the per-gene mean across cell types, then ranks cell types. Optionally upweights rows where `Is_Marker = TRUE`.
- **Agent tool `cell_specificity`** — same algorithm, callable from chat.
- **`/api/details`** — cell-specificity section in the gene detail panel (top-N cell types).
- **Reverse cell-communication** (`/api/agent/reverse_cell_comm`) — given a cell type, find genes specific to it.

## Z-score scoring

For each query gene g and each cell type c:

```
mean_g  = mean(Expression_Value where Gene_ID = g)
std_g   = std(Expression_Value where Gene_ID = g)
z(g, c) = (Expression_Value(g, c) - mean_g) / std_g
```

Cells are ranked by z-score; marker rows (`Is_Marker = TRUE`) get an additive bonus (configurable, default +0.5).

## Joins

- `Gene_ID` ↔ `genes.Gene_ID`
- `Cell_Type` ↔ `ligand_receptor_pairs_full` (indirectly, via cell-type vocabulary used in the LR tables and CellPhoneDB-derived assignments)

## Notes

- HPA single-cell data is the densest contributor; PanglaoDB and CellMarker provide marker-status flags.
- `System` is helpful for hierarchical filtering in the UI (collapse to system-level groupings).
