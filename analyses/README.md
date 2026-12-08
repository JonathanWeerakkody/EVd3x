# Available Analyses

This folder breaks the EVd3x analysis layer into separate runnable workflows. Each script is a thin command line wrapper around one module in `evd3x/analysis/` and reads a local table snapshot from `data/tables/`. These are simplified reference workflows; the manuscript figures are reproduced by `manuscript_case_study/`.

Run from the repository root.

## 1. EV Evidence

Script: `analyses/01_ev_evidence.py`

Module: `evd3x.analysis.ev_evidence`

Tables: `ev_evidence.parquet`, optional `publication_details.parquet`

```bash
python analyses/01_ev_evidence.py P49768 ENSG00000080815
python analyses/01_ev_evidence.py P49768 --details
```

Use this when you want to know whether a molecule has reported EV cargo evidence, which sources support it, and what sample, isolation, detection, and PubMed fields are available.

## 2. Pathway Enrichment

Script: `analyses/02_pathway_enrichment.py`

Module: `evd3x.analysis.pathway`

Table: `gene_pathways.parquet`

```bash
python analyses/02_pathway_enrichment.py ENSG00000080815 ENSG00000142192 ENSG00000130203 --min-overlap 1
```

Use this for hypergeometric pathway over representation analysis with Benjamini Hochberg FDR correction.

## 3. miRNA Targets

Script: `analyses/03_mirna_targets.py`

Module: `evd3x.analysis.mirna_targets`

Table: `miRNA_targets_scored.parquet`

```bash
python analyses/03_mirna_targets.py MIMAT0000104 --mode targets --min-confidence 0.7
python analyses/03_mirna_targets.py ENSG00000080815 --mode upstream --min-confidence 0.7
```

Use this for miRNA to target expansion, upstream miRNA lookup, target support summaries, and experimental versus predicted source labels.

## 4. Disease Context

Script: `analyses/04_disease_context.py`

Module: `evd3x.analysis.disease`

Table: `gene_disease_associations.parquet`

```bash
python analyses/04_disease_context.py "Alzheimer" --mode disease
python analyses/04_disease_context.py ENSG00000080815 ENSG00000142192 --mode genes
```

Use this for disease evidence grouping, disease query context, and collective disease support for a gene set.

## 5. Cell Specificity

Script: `analyses/05_cell_specificity.py`

Module: `evd3x.analysis.cell_specificity`

Table: `cell_specificity_unified.parquet`

```bash
python analyses/05_cell_specificity.py ENSG00000080815 ENSG00000142192
```

Use this for cell context ranking from expression and marker evidence. This is prioritization evidence, not proof of EV source cell.

## 6. Ligand Receptor

Script: `analyses/06_ligand_receptor.py`

Module: `evd3x.analysis.ligand_receptor`

Tables: `ligand_receptor_pairs_full.parquet`, optional `cell_specificity_unified.parquet`

```bash
python analyses/06_ligand_receptor.py PSEN1 CTNNB1 NOTCH1
python analyses/06_ligand_receptor.py --source-cell Astrocyte --target-cell Neuron
```

Use this for LR matching around query symbols or cell to cell communication scoring.

## 7. PPI Network

Script: `analyses/07_ppi_network.py`

Module: `evd3x.analysis.ppi`

Table: `string_interactions.parquet`

```bash
python analyses/07_ppi_network.py ENSP00000354687 --combined-score-min 700
python analyses/07_ppi_network.py ENSP00000354687 --neighbors
```

Use this for STRING high confidence edges and one hop neighbor expansion.

## 8. Bridge Candidates

Script: `analyses/08_bridge_candidates.py`

Module: `evd3x.analysis.bridge`

Table: `miRNA_targets_scored.parquet`

```bash
python analyses/08_bridge_candidates.py MIMAT0000104 --min-confidence 0.7
```

Use this for transparent hypothesis bridge ranking from miRNA target support. It ranks candidates for follow up; it does not prove target repression or EV transfer.

## 9. Reverse Workflows

Script: `analyses/09_reverse_workflows.py`

Module: `evd3x.analysis.reverse`

Tables depend on mode.

```bash
python analyses/09_reverse_workflows.py Alzheimer --mode disease
python analyses/09_reverse_workflows.py plasma --mode evidence
python analyses/09_reverse_workflows.py Astrocyte Neuron --mode communication
```

Use this when starting from a disease, EV context term, or cell pair rather than a molecule list.

## 10. Network Records

Script: `analyses/10_network_records.py`

Module: `evd3x.analysis.network`

Tables: `miRNA_targets_scored.parquet`, `molecule_summary_data.parquet`

```bash
python analyses/10_network_records.py MIMAT0000104 --min-confidence 0.7 --top-edges 10
```

Use this for simple Cytoscape style node and edge records that can be inspected or reused outside the EVd3x frontend.

## Interpretation Boundary

These analyses preserve EVd3x evidence layers. EV cargo detection, disease curation, pathway membership, cell specificity, miRNA target support, LR curation, and STRING PPI context are different evidence types. Treat the outputs as reviewable hypotheses unless a separate experiment establishes mechanism.
