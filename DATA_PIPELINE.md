# Data Pipeline

How the 17 canonical Parquet tables are built from upstream public databases. None of the raw upstream payloads are redistributed in this repository.

---

## Pipeline shape

```
upstream public DBs ──► download / stage ──► normalize identifiers ──► merge & dedupe ──► score ──► write Parquet
                                                                                          │
                                                                                          ▼
                                                                       17 canonical tables in sample_databases/
                                                                                          │
                                                                                          ▼
                                                                    scripts/build_knowledge_graph.py
                                                                                          │
                                                                                          ▼
                                                                       evd3x_knowledge_graph.db (SQLite)
```

---

## Identifier normalisation

Every table uses one or more of these canonical IDs:

| ID type | Source of truth | Example |
|---|---|---|
| Ensembl Gene ID | Ensembl BioMart | `ENSG00000186868` |
| HGNC symbol | HGNC | `MAPT` |
| miRBase mature ID | miRBase | `MIMAT0000062` |
| UniProt accession | UniProt | `P10636` |
| Ensembl protein ID (ENSP) | Ensembl | `ENSP00000343518` |
| PubMed ID | PubMed | `27345632` |
| DisGeNET / UMLS disease ID | DisGeNET | `C0002395` |
| STRING protein ID | STRING (= ENSP for human) | `9606.ENSP00000343518` |

Every upstream record is mapped to these canonical IDs before being written to a canonical table. Records that fail to map are dropped and counted in build logs.

---

## Per-table build recipes

### 1. `miRNAs.parquet`
- Download miRBase human mature miRNAs (`mature.fa` + miRBase MySQL/JSON dump).
- Extract `mature_id`, `mature_name`, `sequence`, plus precursor cross-refs.
- Enrich descriptions via `scripts/enrich_molecule_descriptions.py` (writes to `mirna_annotation_cache.parquet`, then merges back).

### 2. `genes.parquet`
- Pull Ensembl BioMart human export with gene-level fields (Ensembl ID, symbol, full name, biotype, chromosome, NCBI cross-ref, transcript/protein counts, genomic range).
- Enrich descriptions via Ensembl REST + curated overrides → `gene_description_cache.parquet`.

### 3. `proteins.parquet`
- UniProt human proteome (FASTA + flat-file).
- Extract accession, entry name, name, function summary, sequence, mass, review status.
- Cross-link to Ensembl Gene ID via UniProt's `xref_ensembl`.
- Description enrichment → `protein_description_cache.parquet`.

### 4. `miRNA_targets_scored.parquet`
- Merge miRTarBase (curated experimental), TarBase (curated), TargetScan (predicted).
- Map miRNA names to miRBase mature IDs and target gene symbols to Ensembl Gene IDs.
- Score per-source (see [04_miRNA_targets_scored.md](tables/04_miRNA_targets_scored.md)).
- Deduplicate (miRNA, gene, source) and emit one row per unique combination.

### 5. `gene_pathways.parquet`
- Reactome (`Ensembl2Reactome.txt`), KEGG (KGML pathway membership), GO BP (gene2go.gz, BP only), WikiPathways (GMT).
- Map gene IDs to Ensembl Gene IDs.
- Concatenate with `Pathway_Source` provenance.
- KEGG content is stored as names/categories only; no KGML diagrams are redistributed.

### 6. `ev_evidence.parquet`
- ExoCarta (curated cargo lists), Vesiclepedia (cargo + vesicle-type metadata), SVAtlas (single-vesicle), EV-TRACK (study registry + experimental rigor).
- Normalise sample type, isolation method, detection method to EV-TRACK controlled vocabulary where possible.
- Map molecule IDs to canonical (miRBase / Ensembl Gene / UniProt) by `Molecule_Type`.

### 7. `publication_details.parquet`
- PubMed E-utilities for title/author/year given the unique PMIDs in `ev_evidence.parquet`.
- Join EV-TRACK study metadata (EV-TRACK ID, score, isolation protocols, sample type, cell name).

### 8. `gene_expression.parquet`
- Human Protein Atlas (HPA) tissue & subcellular tables; RNALocate.
- Combine protein-level (HPA antibody categorical) and RNA-level (HPA TPM, RNALocate) signals.
- Compute `Normalized_Score` as a weighted blend of `Protein_Score_Normalized` and TPM-rank.

### 9. `miRNA_expression.parquet`
- mirMine (small-RNA-seq across tissues), miRNA Atlas (expression atlas), RNALocate (subcellular).
- Per-source rescale into [0, 1] → `Normalized_Score_0_1`.

### 10. `cell_specificity_unified.parquet`
- CellMarker (canonical markers), PanglaoDB (single-cell markers + expression), HPA single-cell.
- Unified schema with `Is_Marker` flag preserved from source.
- Cell-type vocabulary is the union of source labels (no ontology mapping yet).

### 11. `ligand_receptor_pairs_full.parquet`
- CellPhoneDB, OmniPath Intercell, Cellinker, CellTalkDB, Reactome LRdb.
- Map all to gene symbols.
- Track multi-source support in `sources` (semicolon-joined).
- `is_directed`, `is_stimulation`, `is_inhibition` resolved from source flags.

### 12. `gene_annotations.parquet`
- UniProt subcellular keywords (`Secreted`, `Membrane`, `Cell membrane`, etc.) + HPA secretome / membrane proteome lists.
- Reduced to two booleans for fast filtering.

### 13. `subcellular_location.parquet`
- HPA subcellular section (`subcellular_location.tsv`).
- Imported nearly as-is, with hyphenated column names preserved.

### 14. `gene_disease_associations.parquet`
- DisGeNET (curated + literature + inferred layers).
- Map gene IDs to Ensembl Gene IDs.
- Preserve all DisGeNET fields including DSI/DPI, MeSH classes, supporting sentences.

### 15. `mirna_disease_associations.parquet`
- DisGeNET miRNA section + curated literature mining.
- Same schema as `gene_disease_associations` plus miRNA name / miRBase ID columns.
- Currently sparse (145 rows) — HMDD integration on roadmap.

### 16. `molecule_summary_data.parquet`
- Built **last** by `scripts/enrich_molecule_descriptions.py`-driven aggregation.
- Denormalised view: union of `genes`, `proteins`, `miRNAs` rows with the polymorphic `id` and `type` columns.

### 17. `string_interactions.parquet`
- STRING-DB human full network (`9606.protein.links.full.v12.0.txt.gz`).
- Strip the `9606.` species prefix from ENSP IDs to match `molecule_summary_data.ensp_id`.
- All ten evidence channels preserved.

---

## Refresh schedule

EVd3x is currently refreshed manually on a per-source cadence (Ensembl quarterly, miRBase / UniProt / DisGeNET / STRING semi-annually, EV-related sources annually or on-demand). Each refresh re-runs the corresponding recipes and overwrites the Parquet files atomically.

---

## Reference scripts

- `scripts/evd3x_table_recipes.py` — reference Python recipes for each canonical table (illustrative, not the production pipeline).
- `scripts/enrich_molecule_descriptions.py` (in production) — description enrichment.
- `scripts/refresh_mirna_annotation_cache.py` (in production) — miRNA annotation cache refresh.
- `scripts/build_knowledge_graph.py` (in production) — builds the SQLite KG from the 17 Parquets.
