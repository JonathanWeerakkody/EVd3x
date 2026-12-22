# Knowledge Graph (`evd3x_knowledge_graph.db`)

A read-only SQLite database built from the 17 canonical Parquet tables. Used by the agent layer for fast multi-hop graph walks that would be expensive over Parquet alone.

---

## Why a separate KG?

- Multi-hop traversals (e.g. miRNA → target gene → pathway → disease → other genes in the same disease class) are awkward to express as Parquet scans. SQLite indexes give millisecond joins.
- The KG is **derived**: it can be regenerated from the Parquets at any time. It is not a source of truth.
- Distilled schema makes the agent's `query_kg` tool simple to write and debug.

---

## Source

Built by `scripts/build_knowledge_graph.py` (in the production app) from the Parquet tables. Output: `evd3x_knowledge_graph.db` and a manifest JSON sibling.

---

## Schema

| Table | Source | Content |
|---|---|---|
| `molecules` | `genes`, `proteins`, `miRNAs` | one row per mRNA, protein or miRNA |
| `interactions` | `miRNA_targets_scored`, `string_interactions`, protein coding links | `source_id`, `target_id`, `interaction_type`, `confidence_score`, `evidence_source`, `evidence_type` |
| `pathways`, `pathway_memberships` | `gene_pathways` | pathway records and members |
| `diseases`, `disease_associations` | `gene_disease_associations`, `mirna_disease_associations` | disease records with PubMed IDs |
| `cell_types`, `cell_specificity` | `cell_specificity_unified` | cell-type expression |
| `ev_evidence`, `publications` | `ev_evidence`, `publication_details` | EV-cargo records and publications |
| `lr_pairs` | `ligand_receptor_pairs_full` | ligand-receptor pairs |
| `tissue_localization` | `subcellular_location` | localization |

For miRNA-target rows, `evidence_type` holds the evidence class (`experimental` or `predicted only`) and `evidence_source` the supporting databases.

---

## Row limits

All miRNA-target pairs with a score of at least 0.7 are loaded. STRING interactions (combined score at least 700) are limited to 500,000 rows, cell-specificity rows to 1,000,000 and disease rows to 300,000 per source table. Full tables remain queryable from the Parquet files. Limits are set with the `KG_MAX_*` environment variables and recorded in the manifest.

---

## How the agent uses it

`evd3x_agent/tools.py` opens the database read-only for molecule, disease, EV-evidence and interaction lookups.

---

## Refresh

After refreshing the Parquet tables:

```bash
python scripts/build_knowledge_graph.py --data-dir sample_databases --db evd3x_knowledge_graph.db
```

The script replaces the file at `--db`, so build to a new path first if the app is running.

---

## Constraints

- **Read-only at runtime**: the Flask app opens the DB with `mode=ro` URI flags. Writes are only performed by the build script.
- **Schema can drift**: `tools.py` references concrete table/column names. When the schema changes, both the build script and the tools need to be updated together.
- **Size**: about the size of the loaded rows plus indexes; not stored in this repository.
