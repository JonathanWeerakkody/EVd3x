# Knowledge Graph (`evd3x_knowledge_graph.db`)

A read-only SQLite database built from the 17 canonical Parquet tables. Used by the agent layer for fast multi-hop graph walks that would be expensive over Parquet alone.

---

## Why a separate KG?

- Multi-hop traversals (e.g. miRNA → target gene → pathway → disease → other genes in the same disease class) are awkward to express as Parquet scans. SQLite indexes give millisecond joins.
- The KG is **derived**: it can be regenerated from the Parquets at any time. It is not a source of truth.
- Distilled schema makes the agent's `query_kg` tool simple to write and debug.

---

## Source

Built by `scripts/build_knowledge_graph.py` (in the production app). Reads the 17 Parquet tables and writes a SQLite file. Output: `evd3x_knowledge_graph.db` (and a manifest JSON sibling).

---

## Schema (high level)

The KG is a star schema centred on three node tables and many edge tables:

### Node tables
| Table | Source | Key |
|---|---|---|
| `nodes_mirna` | `miRNAs.parquet` | `miRBase_ID` |
| `nodes_gene` | `genes.parquet` | `Gene_ID` |
| `nodes_protein` | `proteins.parquet` | `Protein_ID` |

Each carries display-friendly columns (name, symbol, description) for the agent to render without secondary lookups.

### Edge tables
| Table | Source | Edge |
|---|---|---|
| `edges_mirna_target` | `miRNA_targets_scored` | miRNA → gene (with score, sources) |
| `edges_gene_pathway` | `gene_pathways` | gene → pathway |
| `edges_gene_disease` | `gene_disease_associations` | gene → disease |
| `edges_mirna_disease` | `mirna_disease_associations` | miRNA → disease |
| `edges_ev_evidence` | `ev_evidence` | molecule → publication |
| `edges_lr_pair` | `ligand_receptor_pairs_full` | gene → gene (LR) |
| `edges_ppi` | `string_interactions` (filtered to combined_score ≥ 700) | protein → protein |
| `edges_cell_specificity` | `cell_specificity_unified` (top-K per gene) | gene → cell type |

### Indexes
- B-tree indexes on every node primary key
- Composite indexes on each edge endpoint pair (e.g. `(Gene_ID, Disease_ID)`)
- Partial indexes for high-confidence subsets (e.g. `combined_score ≥ 900`)

---

## How the agent uses it

The agent's `query_kg` tool (`evd3x_agent/tools.py`) accepts a structured query specification (start nodes, edge types to traverse, depth, filters) and emits a flat result table. The deterministic intent router converts most chat inputs into one of a handful of canned KG-query templates.

`_conn()` in `tools.py` returns a cached read-only SQLite connection. Multiple tools share this connection.

---

## Manifest

A sibling JSON file (`evd3x_knowledge_graph.manifest.json`) records:

- Build timestamp
- Input Parquet file hashes (for reproducibility)
- Per-table row count in the KG
- Filter thresholds used (e.g. STRING `combined_score >= 700`)

The build script refuses to overwrite an existing KG without writing a fresh manifest.

---

## Refresh

Whenever the underlying Parquet tables are refreshed:

```bash
python scripts/build_knowledge_graph.py \
    --parquet-dir sample_databases \
    --out evd3x_knowledge_graph.db
```

The build is incremental-friendly (writes to a `.new` file then swaps).

---

## Constraints

- **Read-only at runtime**: the Flask app opens the DB with `mode=ro` URI flags. Writes are only performed by the build script.
- **Schema can drift**: `tools.py` references concrete table/column names. When the schema changes, both the build script and the tools need to be updated together.
- **STRING filter**: only PPI edges with `combined_score >= 700` are imported, to keep the KG small (~150 MB). Lower-confidence edges are still queryable directly against `string_interactions.parquet`.
