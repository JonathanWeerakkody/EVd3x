# Table 16 — `molecule_summary_data.parquet`

Unified molecule summary. One row per molecule (gene, protein, or miRNA) with the union of fields needed to power the **Molecule Summary** panel — the platform's "single pane of glass" detail view.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 43,762 |
| Columns | 26 |
| File size | 26.30 MB |
| Primary key | `id` (polymorphic) |
| Built from | `genes.parquet`, `proteins.parquet`, `miRNAs.parquet` |

## Schema

| Column | Type | Description |
|---|---|---|
| `id` | string | Canonical ID — `Gene_ID`, `Protein_ID`, or `miRBase_ID`, depending on `type`. |
| `name` | string | Display name (gene symbol, protein name, or miRNA name). |
| `description` | string | Curated description. |
| `type` | string | One of `gene`, `protein`, `miRNA`. |
| `ensp_id` | string | Ensembl protein ID (used to bridge to STRING). |
| `description_source` | string | Provenance for `description`. |
| `description_updated_at` | string | ISO timestamp. |
| `ncbi_gene_id` | string | NCBI Gene ID (gene rows only). |
| `gene_synonyms` | string | Comma-joined synonyms. |
| `chromosomes` | string | Locus (gene rows). |
| `gene_biotype` | string | Biotype (gene rows). |
| `transcript_count` | double | Transcript count. |
| `protein_count` | double | Linked protein count. |
| `genomic_range` | string | `chr:start-end`. |
| `function_summary` | string | Function summary (protein rows). |
| `sequence` | string | AA or RNA sequence. |
| `sequence_length` | int64 | Sequence length. |
| `protein_mass` | double | Mass in Da (protein rows). |
| `uniprot_entry_name` | string | UniProt entry name (protein rows). |
| `reviewed_status` | string | `reviewed` / `unreviewed`. |
| `related_gene_id` | string | Cross-link to `genes.Gene_ID` (protein and miRNA rows). |
| `related_gene_symbol` | string | Cross-link to `genes.Gene_Symbol`. |
| `precursor_ids` | string | Precursor miRBase IDs (miRNA rows). |
| `precursor_accessions` | string | Precursor accessions. |
| `mature_arm` | string | `5p` / `3p` (miRNA rows). |
| `seed_sequence` | string | Mature miRNA seed sequence (miRNA rows). |

## Where it is used

- **`/api/details`** — primary read path. Loads one row by `id` to populate the entire detail header.
- **Agent tool output** — agent answers attach a compact molecule-summary card per referenced molecule.
- **STRING bridging** — `ensp_id` is the bridge to `string_interactions.protein1` / `protein2`.

## Joins

- `id` is polymorphic by `type`:
  - `type='gene'` → `genes.Gene_ID`
  - `type='protein'` → `proteins.Protein_ID`
  - `type='miRNA'` → `miRNAs.miRBase_ID`
- `ensp_id` ↔ `string_interactions.protein1` / `protein2`
- `related_gene_id` ↔ `genes.Gene_ID`

## Notes

- This table denormalises fields from `genes` / `proteins` / `miRNAs` for read-path speed: a single Parquet read serves the detail panel without a multi-table join.
- The `sequence` column dominates file size (especially for proteins). Column pruning means downstream endpoints that don't need the sequence skip those bytes entirely.
