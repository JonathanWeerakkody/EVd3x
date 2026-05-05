# Table 03 — `proteins.parquet`

Canonical protein dictionary, keyed on UniProt accession.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 19,343 |
| Columns | 14 |
| File size | 20.96 MB |
| Primary key | `Protein_ID` (UniProt) |
| Upstream source | UniProt SwissProt + TrEMBL (human, reviewed where possible) |

## Schema

| Column | Type | Description |
|---|---|---|
| `Protein_ID` | string | UniProt accession (e.g. `P10636`). **Primary key.** |
| `Protein_Name` | string | Recommended protein name. |
| `Corresponding_Gene_ID` | string | Ensembl Gene ID linking back to `genes.parquet`. |
| `Description` | string | Curated description (function summary). |
| `Description_Source` | string | `UniProt`, `enriched`, etc. |
| `Description_Updated_At` | string | ISO timestamp. |
| `UniProt_Entry_Name` | string | UniProt entry name (e.g. `MAPT_HUMAN`). |
| `Function_Summary` | string | Free-text functional annotation. |
| `Sequence` | string | Amino-acid sequence. Largest contributor to file size. |
| `Sequence_Length` | int64 | Length in residues. |
| `Protein_Mass` | double | Molecular mass (Da). |
| `Review_Status` | string | `reviewed` (SwissProt) or `unreviewed` (TrEMBL). |
| `Gene_Names` | string | Comma-joined alternative gene names (UniProt-derived). |
| `Corresponding_Gene_Symbol` | string | HGNC symbol corresponding to the gene link. |

## Where it is used

- **Identity resolution** for queries by UniProt accession or `<symbol>_HUMAN` entry name.
- **`/api/details`** — protein detail panel (sequence length, mass, function summary, review status).
- **PPI integration** — `string_interactions` uses STRING IDs; the platform maps those to UniProt accessions via this table.
- **Sequence display** in the molecule summary panel.

## Joins

- `proteins.Corresponding_Gene_ID` ↔ `genes.Gene_ID`
- `ev_evidence.Molecule_Standard_ID` (when `Molecule_Type='protein'`) ↔ `proteins.Protein_ID`
- `molecule_summary_data.id` (when `type='protein'`) ↔ `proteins.Protein_ID`
- `molecule_summary_data.ensp_id` (Ensembl protein ID) ↔ STRING `protein1`/`protein2`
- `subcellular_location.gene_name` ↔ `proteins.Corresponding_Gene_Symbol`

## Notes

- File size is dominated by the `Sequence` column (≈90% of the bytes). The runtime almost never reads `Sequence` outside the detail panel; PyArrow column pruning skips it for all other endpoints.
- Description enrichment writes to `protein_description_cache.parquet` and is merged back during refresh.

## Refresh / build

Built from UniProt human proteome download (FASTA + flat-file annotation). Gene cross-references resolved via UniProt's `xref_ensembl` field. See [DATA_PIPELINE.md](../DATA_PIPELINE.md).
