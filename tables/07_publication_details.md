# Table 07 — `publication_details.parquet`

Publication-level metadata for every PubMed reference that contributes EV evidence. Joins to `ev_evidence.PubMed_ID`.

## Quick stats

| Metric | Value |
|---|---|
| Rows | 3,350 |
| Columns | 9 |
| File size | 0.31 MB |
| Primary key | `PubMed_ID` |
| Upstream sources | PubMed, EV-TRACK |

## Schema

| Column | Type | Description |
|---|---|---|
| `PubMed_ID` | int64 | PubMed identifier. **Primary key.** |
| `EV_Track_ID` | string | EV-TRACK study ID (where the publication is registered with EV-TRACK). |
| `EV_Track_Score_Percent` | int64 | EV-TRACK methodological-rigor score (0–100). Used for quality weighting. |
| `Isolation_Protocols` | string | EV-TRACK-coded isolation protocols (semicolon-joined when multiple). |
| `Sample_Type` | string | EV-TRACK sample type. |
| `EV_Cell_Name` | string | Source cell type or fluid (where applicable). |
| `First_Author` | string | First author surname. |
| `Year` | double | Publication year. |
| `Title` | string | Article title. |

## Where it is used

- **`/api/details`** — EV evidence section enriches `ev_evidence` rows with the title, year, first author, and EV-TRACK score for each PubMed ID.
- **Agent tool `ev_evidence`** — same enrichment in agent tool output.
- **Quality weighting** — endpoints that score EV evidence multiply the per-row weight by `EV_Track_Score_Percent / 100` (when available) so that more rigorous studies dominate.

## Joins

- `PubMed_ID` ↔ `ev_evidence.PubMed_ID` (1:N — one publication, many cargo rows)

## Notes

- About one third of rows have no `EV_Track_ID` (publications not registered with EV-TRACK); those rows have `EV_Track_Score_Percent = 0` and are weighted accordingly.
- The full PubMed abstract is **not** stored — only title plus author/year. Abstracts are fetched on-demand from NCBI E-utilities when the user expands a citation.
