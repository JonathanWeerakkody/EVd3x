# Table 01 — `miRNAs.parquet`

Canonical miRNA dictionary. The single source of truth for every miRNA referenced anywhere in the platform.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 2,656 |
| Columns | 9 |
| File size | 0.18 MB |
| Primary key | `miRBase_ID` |
| Upstream source | miRBase (mature miRNAs, human) |

## Schema

| Column | Type | Description |
|---|---|---|
| `miRBase_ID` | string | Canonical miRBase mature accession (e.g. `MIMAT0000062`). **Primary key.** |
| `miRNA_Name` | string | Mature miRNA name (e.g. `hsa-let-7a-5p`). |
| `Description` | string | Curated free-text description (function / role) — populated by `enrich_molecule_descriptions.py`. |
| `Description_Source` | string | Provenance for `Description` (e.g. `miRBase`, `RNAcentral`, `enriched`). |
| `Description_Updated_At` | string | ISO timestamp of last description refresh. |
| `Sequence` | string | Mature miRNA RNA sequence. |
| `Sequence_Length` | int64 | Length in nucleotides (typically 18–24). |
| `Precursor_IDs` | string | Comma-joined list of precursor (pre-miRNA) miRBase IDs. |
| `Precursor_Accessions` | string | Comma-joined miRBase accessions for precursors. |

## Where it is used

- **Identity resolution** — every chat / API query that mentions a miRNA name passes through this table to canonicalise to `miRBase_ID`.
- **`/api/details`** — populates the miRNA detail panel header (name, sequence, description, precursor list).
- **`/api/pathway`** — node labels and tooltips for miRNA nodes in the Cytoscape graph.
- **Search autocomplete** — fuzzy-match against `miRNA_Name` and `Precursor_IDs`.

## Joins

- `miRNA_targets_scored.miRNA_ID` ↔ `miRNAs.miRBase_ID` (1:N — each miRNA has many targets)
- `miRNA_expression.miRBase_ID` ↔ `miRNAs.miRBase_ID` (1:N expression rows per tissue)
- `mirna_disease_associations.miRBase_ID` ↔ `miRNAs.miRBase_ID`
- `ev_evidence.Molecule_Standard_ID` (when `Molecule_Type='miRNA'`) ↔ `miRNAs.miRBase_ID`
- `molecule_summary_data.id` (when `type='miRNA'`) ↔ `miRNAs.miRBase_ID`

## Refresh / build

Built by the upstream pipeline from miRBase + RNAcentral. Descriptions are enriched by `scripts/enrich_molecule_descriptions.py` which writes to `mirna_annotation_cache.parquet` and merges it back here. See [DATA_PIPELINE.md](../DATA_PIPELINE.md).
