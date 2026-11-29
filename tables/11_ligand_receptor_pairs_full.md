# Table 11 — `ligand_receptor_pairs_full.parquet`

The 25,779-pair manuscript snapshot contains imported candidate interactions. Its role columns reflect the original source/target mapping. The current communication view uses a conservative subset of CellPhoneDB single-protein ligand-to-receptor entries with compatible partner roles. In the audit, 593 archived pairs overlapped the 670-entry current view. Protein associations and substrate-processing records remain available in the archived evidence for review.

Curated ligand-receptor (LR) interaction pairs. Drives the **Ligand-Receptor** and **Cell Communication** tabs.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 25,779 |
| Columns | 7 |
| File size | 1.34 MB |
| Composite key | (`ligand_gene_symbol`, `receptor_gene_symbol`) |
| Upstream sources | CellPhoneDB, OmniPath Intercell, Cellinker, CellTalkDB, Reactome LRdb |

## Schema

| Column | Type | Description |
|---|---|---|
| `ligand_gene_symbol` | string | HGNC symbol of the ligand. |
| `receptor_gene_symbol` | string | HGNC symbol of the receptor. |
| `is_directed` | bool | True for directed signalling (most pairs); false for symmetric / heterodimer pairs. |
| `is_stimulation` | bool | True if the interaction is reported as activating. |
| `is_inhibition` | bool | True if the interaction is reported as inhibitory. |
| `sources` | string | Semicolon-joined list of source databases supporting the pair. |
| `references` | string | Semicolon-joined PubMed IDs (when supplied by the source). |

## Where it is used

- **`/api/ligand_receptor_analysis`** — for a queried collection, list LR pairs where ligand or receptor is in the collection, with multi-source support count.
- **`/api/cell_communication`** and **`/api/cell_communication_v2`** — score cell-cell signalling by combining LR pairs with `cell_specificity_unified` (a ligand expressed in cell A signalling to a receptor expressed in cell B).
- **Agent tool `communication`** — same scoring, exposed to the chat agent.
- **Reverse cell-communication** (`/api/agent/reverse_cell_comm`) — given a target signalling outcome, find LR pairs that could drive it.

## Cell-communication scoring (v2)

For each candidate (ligand L, receptor R, source cell A, target cell B):

```
score = z_L_in_A * z_R_in_B  *  source_count_weight(L,R)  *  direction_factor
```

where `z_*` are z-scores from `cell_specificity_unified`, `source_count_weight` rewards LR pairs supported by multiple databases (1–5+ sources), and `direction_factor` is 1.0 for activating, -0.5 for inhibitory, 0.0 for unknown.

## Joins

- `ligand_gene_symbol` / `receptor_gene_symbol` ↔ `genes.Gene_Symbol`

## Notes

- The five upstream LR resources have substantial overlap; source multiplicity describes catalogue coverage and may include the same publication in several sources.
- The direction flags can be ambiguous when sources disagree; `is_stimulation` and `is_inhibition` can both be false (unknown direction) but never both true.
