# Table 06 — `ev_evidence.parquet`

EV cargo evidence: every row asserts that a given molecule (miRNA, gene/mRNA, or protein) was detected in EVs in a specific publication, with isolation and detection method recorded.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 234,090 |
| Columns | 8 |
| File size | 1.05 MB |
| Composite key | (`Molecule_Standard_ID`, `PubMed_ID`, `Source_Database`, `Original_Evidence_ID`) |
| Upstream sources | ExoCarta, Vesiclepedia, SVAtlas, EV-TRACK |

The archived table records reported detection. The current evidence view retains source species and particle labels when they can be linked by study and sample context. Species-ambiguous rows are marked and remain distinct from rows with human metadata.

## Schema

| Column | Type | Description |
|---|---|---|
| `Molecule_Standard_ID` | string | Canonical ID of the molecule (miRBase ID, Ensembl Gene ID, or UniProt accession). |
| `Molecule_Type` | string | One of `miRNA`, `gene`, `protein`. Disambiguates how to interpret `Molecule_Standard_ID`. |
| `PubMed_ID` | string | PubMed reference for the evidence (joins to `publication_details.PubMed_ID`). |
| `Source_Database` | string | `ExoCarta`, `Vesiclepedia`, `SVAtlas`, `EV-TRACK`. |
| `Sample_Type` | string | Biological source (e.g. `serum`, `urine`, `cerebrospinal fluid`, `cell culture supernatant`). |
| `Isolation_Method` | string | EV isolation protocol (e.g. `differential centrifugation`, `size-exclusion chromatography`, `density-gradient`). |
| `Detection_Method` | string | Cargo detection assay (e.g. `RNA-seq`, `qPCR`, `mass spectrometry`, `Western blot`). |
| `Original_Evidence_ID` | string | Source-database internal ID for traceback. |

## Where it is used

- **`/api/details`** — EV evidence section: list of publications + sample/isolation/detection methods.
- **`/api/pathway`** — EV evidence is the *primary scoring signal* for whether a node is genuine EV cargo. Edges and nodes are weighted/coloured by EV-evidence support.
- **Agent tool `ev_evidence`** — returns evidence rows for a queried molecule.
- **Reverse-evidence workflow** (`/api/agent/reverse_evidence`) — given a sample type / isolation method, find molecules with evidence in that context.

## Joins

- `Molecule_Standard_ID` is polymorphic — the join target depends on `Molecule_Type`:
  - `Molecule_Type='miRNA'` → `miRNAs.miRBase_ID`
  - `Molecule_Type='gene'` → `genes.Gene_ID`
  - `Molecule_Type='protein'` → `proteins.Protein_ID`
- `PubMed_ID` ↔ `publication_details.PubMed_ID`

## Provenance and EV-TRACK compatibility

The schema is intentionally **EV-TRACK compatible** — `Sample_Type`, `Isolation_Method`, and `Detection_Method` use EV-TRACK's controlled vocabulary where possible, so users can cross-reference EV-TRACK quality scores via `publication_details.EV_Track_Score_Percent`.

## Notes

- Despite 234 k rows, this table is small (1 MB) because the columns are short labels with high compression.
- Always one of the LRU-resident tables.
