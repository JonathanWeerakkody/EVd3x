# Analysis Modules

Reference description of each scientific analysis algorithm in EVd3x. Each module is implemented in `app.py` (and exposed as an HTTP endpoint) and mirrored in `evd3x_agent/tools.py` (callable from the agent).

---

## 1. Network construction (`/api/pathway`)

**Inputs**: query (gene/miRNA/protein), `limit`, `min_score`.

**Algorithm**:
1. Resolve query to canonical ID + molecule type.
2. If miRNA: pull top-N targets from `miRNA_targets_scored` (sorted by `Confidence_Score DESC`).
3. If gene: pull upstream miRNAs (`miRNA_targets_scored.Gene_ID = ?`) and downstream PPI partners (`string_interactions`).
4. If protein: pull PPI partners + cross-link to gene → upstream miRNAs.
5. Annotate each node with EV evidence (`ev_evidence`), gene annotations (`gene_annotations`), tissue (`gene_expression`), and cell-type chip (`cell_specificity_unified` top hit).
6. Score and prune: drop nodes/edges below thresholds; rank by combined score (confidence × EV-evidence weight × source-multiplicity).
7. Format as Cytoscape JSON `{nodes, edges}`.

---

## 2. EV evidence filter

**Endpoint**: helper used by `/api/details` and `/api/pathway`.

**Inputs**: molecule canonical ID + type.

**Algorithm**:
1. Filter `ev_evidence` by `Molecule_Standard_ID` and `Molecule_Type`.
2. Join to `publication_details` for title/year/EV-TRACK score.
3. Apply rules from `config/exomotif_rules.json`:
   - Per-`Sample_Type` weight
   - Per-`Isolation_Method` weight
   - Per-`Detection_Method` weight
   - EV-TRACK score multiplier (if `use=true`)
4. Aggregate to a single EV-evidence support score per molecule.

---

## 3. Pathway enrichment (`/api/pathway_enrichment`)

**Inputs**: query gene set; `layer` = `query` (genes entered by the user), `targets` (genes added as miRNA targets) or `all`. When omitted, `query` is used if the collection has at least three query genes and some miRNA-target genes, and `all` otherwise. The manuscript case-study preset always uses `all`.

**Algorithm**:
1. Population set = all unique `Gene_ID` in `gene_pathways.parquet`.
2. For each candidate pathway:
   - `k` = overlap (query ∩ pathway members)
   - `K` = query size
   - `M` = pathway size
   - `N` = population size
   - `p_value = scipy.stats.hypergeom.sf(k - 1, N, M, K)`
3. Apply Benjamini-Hochberg FDR correction across all tested pathways.
4. Return rows where `adj_p < 0.05`, sorted by `adj_p` ASC.
5. Decorate with `Pathway_Source`, `Pathway_Category`, `Pathway_Description`.

---

## 4. Cell specificity z-scoring (`/api/cell_specificity`)

**Inputs**: query gene set, optional cell-type filter.

**Algorithm**:
1. For each query gene g, fetch all `cell_specificity_unified` rows.
2. Per gene, compute `mean_g`, `std_g` over `Expression_Value`.
3. For each (gene, cell type): `z = (Expression_Value - mean_g) / std_g`.
4. Optional marker bonus: if `Is_Marker = TRUE`, add +0.5 to `z`.
5. Rank cell types by mean z across the query set.
6. Return top-N cell types with per-gene contribution.

---

## 5. Cell-cell communication (`/api/cell_communication_v2`)

**Inputs**: source cell type, target cell type, optional gene filter.

**Algorithm**:
1. From `ligand_receptor_pairs_full`, enumerate (ligand, receptor) candidate pairs.
2. For each pair, look up:
   - Ligand z-score in source cell (`cell_specificity_unified`)
   - Receptor z-score in target cell
3. Score:
   `score = z_L_in_A × z_R_in_B × source_count_weight × direction_factor`
4. Pre-filter: ligand must be `is_secreted` (from `gene_annotations`), receptor must be `is_membrane`.
5. Rank pairs by `score` descending.

---

## 6. Ligand-receptor analysis (`/api/ligand_receptor_analysis`)

**Inputs**: query gene collection.

**Algorithm**:
1. Filter `ligand_receptor_pairs_full` where `ligand_gene_symbol IN query` OR `receptor_gene_symbol IN query`.
2. Group by source-multiplicity (number of supporting databases).
3. Decorate with direction flags and reference PMIDs.
4. Return as a sortable table.

---

## 7. PPI graph and bridging (`/api/ppi_network`, `/api/ppi_expand`)

**Inputs**: seed gene set, `min_combined_score` (default 700), expansion depth.

**Algorithm**:
1. Map seed genes → ENSP via `molecule_summary_data.ensp_id`.
2. Scan `string_interactions` with `protein1 IN seeds OR protein2 IN seeds`.
3. Filter by `combined_score >= min_combined_score`.
4. Format as Cytoscape graph; colour edges by dominant evidence channel.
5. **Expand**: re-scan with the new neighbour set as seeds; cap by `max_neighbours`.

---

## 8. Disease analysis (`/api/collective_disease_analysis`)

**Inputs**: query gene/miRNA collection.

**Algorithm**:
1. Filter `gene_disease_associations` (and `mirna_disease_associations`) where `Gene_ID`/`miRBase_ID IN query`.
2. Aggregate by `MeSH_Disease_Classes`.
3. Return as a treemap structure with per-class counts and top diseases.
4. Drill-down: per disease, return supporting publication rows.

---

## 9. Disease context (`/api/disease_context`)

**Inputs**: a disease ID or name.

**Algorithm**:
1. Resolve to canonical `Disease_ID`.
2. Pull associated genes (`gene_disease_associations`) and miRNAs (`mirna_disease_associations`).
3. Apply `Score >= 0.3` floor.
4. Return ranked candidate seed sets (genes and miRNAs) with publication support.

---

## 10. Reverse workflows (`/api/agent/reverse_*`)

| Endpoint | Reverse direction |
|---|---|
| `/api/agent/reverse_disease` | Given a disease, produce candidate seeds + recommended next analyses |
| `/api/agent/reverse_cell_comm` | Given a desired signalling outcome, produce candidate (ligand, receptor) leads |
| `/api/agent/reverse_evidence` | Given an EV sample type / isolation method, list molecules with strong evidence in that context |

These are inversions of the forward workflows above and are designed for hypothesis-generation rather than evidence-finding.

---

## 11. Hypothesis bridge

**Tool**: `evd3x_agent/tools.py::hypothesis_bridge`.

**Inputs**: a candidate miRNA, a candidate target outcome (e.g. a disease).

**Algorithm**:
1. miRNA → target genes (`miRNA_targets_scored`).
2. Target genes → PPI neighbours (`string_interactions`).
3. PPI neighbours → disease (`gene_disease_associations`).
4. Score paths by product of edge weights, surface top-K candidate "bridge" genes that connect the miRNA to the disease.

This is the most LLM-augmented module — the agent narrates the bridges in plain English using the analyst LLM.
