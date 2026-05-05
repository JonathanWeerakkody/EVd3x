# Table 02 — `genes.parquet`

Canonical gene dictionary. Every gene referenced anywhere in EVd3x is keyed off this table.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 21,763 |
| Columns | 13 |
| File size | 5.65 MB |
| Primary key | `Gene_ID` (Ensembl) |
| Upstream source | Ensembl BioMart (human, latest annotation) |

## Schema

| Column | Type | Description |
|---|---|---|
| `Gene_ID` | string | Ensembl Gene ID (e.g. `ENSG00000186868`). **Primary key.** |
| `Gene_Symbol` | string | HGNC symbol (e.g. `MAPT`). |
| `Full_Name` | string | Gene description (e.g. `microtubule associated protein tau`). |
| `Description` | string | Curated free-text description (function / disease relevance). |
| `Description_Source` | string | `Ensembl`, `NCBI`, `enriched`, etc. |
| `Description_Updated_At` | string | ISO timestamp. |
| `NCBI_Gene_ID` | string | NCBI Gene (Entrez) ID. |
| `Gene_Synonyms` | string | Comma-joined synonyms. |
| `Chromosomes` | string | Chromosome / locus (e.g. `17q21.31`). |
| `Gene_Biotype` | string | `protein_coding`, `lncRNA`, `miRNA`, `processed_pseudogene`, … |
| `Transcript_Count` | double | Number of annotated transcripts. |
| `Protein_Count` | double | Number of associated UniProt proteins. |
| `Genomic_Range` | string | `chr:start-end` coordinates. |

## Where it is used

- **Identity resolution** — gene symbol → `Gene_ID` mapping, including case-insensitive and synonym fallback.
- **`/api/details`** — gene detail panel (name, biotype, chromosome, description, transcript/protein counts).
- **`/api/pathway`** — gene node labels and metadata.
- **Search autocomplete** — fuzzy-match against `Gene_Symbol`, `Gene_Synonyms`, `NCBI_Gene_ID`.
- **All downstream joins** — every other gene-level table foreign-keys to `Gene_ID`.

## Joins

- `miRNA_targets_scored.Gene_ID` ↔ `genes.Gene_ID`
- `gene_pathways.Gene_ID` ↔ `genes.Gene_ID`
- `gene_expression.Gene_ID` ↔ `genes.Gene_ID`
- `gene_disease_associations.Gene_ID` ↔ `genes.Gene_ID`
- `cell_specificity_unified.Gene_ID` ↔ `genes.Gene_ID`
- `proteins.Corresponding_Gene_ID` ↔ `genes.Gene_ID`
- `ev_evidence.Molecule_Standard_ID` (when `Molecule_Type='gene'`) ↔ `genes.Gene_ID`
- `molecule_summary_data.id` (when `type='gene'`) ↔ `genes.Gene_ID`

## Refresh / build

Pulled from Ensembl BioMart. Descriptions enriched into `gene_description_cache.parquet` and merged. NCBI Gene IDs joined via Ensembl xrefs. See [DATA_PIPELINE.md](../DATA_PIPELINE.md).
