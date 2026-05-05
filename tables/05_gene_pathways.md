# Table 05 — `gene_pathways.parquet`

Gene-to-pathway membership across multiple pathway resources. Drives pathway-enrichment analysis and pathway tooltips.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 404,758 |
| Columns | 5 |
| File size | 11.76 MB |
| Composite key | (`Gene_ID`, `Pathway_Name`, `Pathway_Source`) |
| Upstream sources | Reactome, KEGG, Gene Ontology (BP), WikiPathways |

## Schema

| Column | Type | Description |
|---|---|---|
| `Gene_ID` | string | Ensembl gene ID. Links to `genes.Gene_ID`. |
| `Pathway_Name` | string | Pathway display name (e.g. `Amyloid fiber formation`). |
| `Pathway_Category` | string | Top-level category from the source (e.g. `Disease`, `Metabolism`, `Signal Transduction`). |
| `Pathway_Source` | string | One of `Reactome`, `KEGG`, `GO_BP`, `WikiPathways`. |
| `Pathway_Description` | string | Free-text description of the pathway. |

## Where it is used

- **`/api/pathway_enrichment`** — hypergeometric enrichment over a query set vs the full population of `Gene_ID`s in this table, with **Benjamini-Hochberg FDR** correction. Returns top pathways by adjusted p-value with overlap counts.
- **`/api/details`** — pathway list section in the gene detail panel.
- **`/api/pathway`** (graph) — pathway nodes can be added as a separate ring around the seed gene.
- **Agent tool `pathway_enrichment`** — same algorithm, callable from the chat agent.

## Enrichment algorithm

```
For each candidate pathway P with N_P member genes (in this table):
    k = |query_set ∩ pathway_members|
    K = |query_set|
    M = |pathway_members in P|
    N = total genes in this table
    p_value = hypergeom.sf(k - 1, N, M, K)
Apply Benjamini-Hochberg correction across all pathways tested
Return rows where adj_p < 0.05, sorted by adj_p ASC
```

The implementation lives in `app.py` (`/api/pathway_enrichment` handler) and `evd3x_agent/tools.py::pathway_enrichment`.

## Joins

- `Gene_ID` ↔ `genes.Gene_ID`

## Notes

- KEGG pathway names are subject to KEGG's academic-use licence; redistribution of pathway *content* (not just names) requires KEGG permission. EVd3x stores names + categories only, derived from KGML downloads.
- GO biological process (BP) is included; cellular component (CC) and molecular function (MF) terms are kept separately in `subcellular_location.go_id` rather than here.
