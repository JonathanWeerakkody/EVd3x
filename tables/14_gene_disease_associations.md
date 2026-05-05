# Table 14 — `gene_disease_associations.parquet`

Gene-disease association evidence. Drives the **Disease** tab and the disease-context analyses.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 501,157 |
| Columns | 16 |
| File size | 27.18 MB |
| Composite key | (`Gene_ID`, `Disease_ID`, `Source`, `Publication_ID`) |
| Upstream source | DisGeNET (curated + literature-derived) |

## Schema

| Column | Type | Description |
|---|---|---|
| `Gene_ID` | string | Ensembl gene ID. Joins to `genes.Gene_ID`. |
| `Gene_Symbol` | string | HGNC symbol (denormalised). |
| `Disease_ID` | string | DisGeNET / UMLS disease identifier (e.g. `C0002395`). |
| `Disease_Name` | string | Human-readable disease name (e.g. `Alzheimer's disease`). |
| `Score` | double | DisGeNET gene-disease association score in [0, 1]. |
| `Association_Type` | string | E.g. `GeneticVariation`, `AlteredExpression`, `Biomarker`. |
| `Evidence_Level` | double | Numerical evidence level. |
| `Source` | string | Source layer within DisGeNET (`CURATED`, `LITERATURE`, `INFERRED`). |
| `Publication_Year` | double | Year of the supporting publication. |
| `Publication_ID` | double | PubMed ID of the supporting publication. |
| `Publication_URL` | string | Resolved URL. |
| `MeSH_Disease_Classes` | string | Pipe-joined MeSH disease class(es). |
| `Disease_Type` | string | DisGeNET disease type label. |
| `Gene_DSI` | double | Gene Disease-Specificity Index. |
| `Gene_DPI` | double | Gene Disease-Pleiotropy Index. |
| `Supporting_Sentence` | string | Excerpted supporting sentence (where curated). |

## Where it is used

- **`/api/collective_disease_analysis`** — treemap of MeSH disease classes for a gene collection.
- **`/api/disease_context` (POST)** — for a chosen disease, return the gene/miRNA collection plus support rows.
- **`/api/details`** — disease section of the gene detail panel.
- **Agent tool `disease_lookup`** — disease rollup for chat queries.
- **Reverse-disease workflow** (`/api/agent/reverse_disease`, `/api/v1/reverse/disease`) — given a disease, return ranked candidate seed genes.

## Filters used at runtime

- `Score >= 0.3` is a typical floor for displaying a gene-disease pair.
- `Source = 'CURATED'` for the high-confidence subset.
- `MeSH_Disease_Classes` is used to roll associations up to broader categories (e.g. `Nervous System Diseases`).

## Joins

- `Gene_ID` ↔ `genes.Gene_ID`
- `Publication_ID` (PubMed) — looked up against external PubMed when the user expands a row.

## Notes

- This is the largest disease table; it dominates the disease-tab response time. Always LRU-resident.
- DisGeNET licence terms apply to redistribution of the underlying scores; verify before re-publishing derived data outside the platform. See `docs/license_and_terms.md`.
