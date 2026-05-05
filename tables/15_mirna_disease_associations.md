# Table 15 — `mirna_disease_associations.parquet`

miRNA-disease association evidence. The miRNA counterpart to `gene_disease_associations`. Currently a small table — coverage is being expanded.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 145 |
| Columns | 17 |
| File size | 0.02 MB |
| Composite key | (`miRBase_ID`, `Disease_ID`, `Source`, `Publication_ID`) |
| Upstream source | DisGeNET (miRNA section) + curated literature mining |

## Schema

| Column | Type | Description |
|---|---|---|
| `miRNA_Name` | string | Mature miRNA name (e.g. `hsa-miR-29b-3p`). |
| `miRBase_ID` | string | miRBase mature accession. Joins to `miRNAs.miRBase_ID`. |
| `Gene_Symbol` | string | Optional gene-symbol mediator (when the association is described via a target gene). |
| `Disease_ID` | string | DisGeNET / UMLS disease ID. |
| `Disease_Name` | string | Disease name. |
| `Score` | double | Association score in [0, 1]. |
| `Association_Type` | string | E.g. `Biomarker`, `AlteredExpression`. |
| `Evidence_Level` | double | Numerical evidence level. |
| `Source` | string | Source layer (`CURATED`, `LITERATURE`). |
| `Publication_Year` | double | Year of supporting publication. |
| `Publication_ID` | double | PubMed ID. |
| `Publication_URL` | string | Resolved URL. |
| `MeSH_Disease_Classes` | string | MeSH classes. |
| `Disease_Type` | string | Disease-type label. |
| `Gene_DSI` | double | Gene Disease-Specificity Index (when mediated by a gene). |
| `Gene_DPI` | double | Gene Disease-Pleiotropy Index. |
| `Supporting_Sentence` | string | Excerpted supporting sentence. |

## Where it is used

- **`/api/details`** (miRNA panel) — disease section.
- **`/api/collective_disease_analysis`** — when the seed collection includes miRNAs.
- **Agent tool `disease_lookup`** — used when query type is miRNA.

## Joins

- `miRBase_ID` ↔ `miRNAs.miRBase_ID`
- `Gene_Symbol` ↔ `genes.Gene_Symbol`

## Notes

- The 145-row count is small because direct miRNA-disease curation is sparse. The platform supplements this by **inferring** miRNA-disease links transitively: miRNA → target gene (`miRNA_targets_scored`) → disease (`gene_disease_associations`), with a confidence penalty for the indirect path.
- Expanding direct curation (HMDD integration) is on the roadmap.
