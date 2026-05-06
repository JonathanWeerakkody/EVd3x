# Analysis Code

This repository includes lightweight, reusable Python implementations of the EVd3x analysis logic. The goal is transparency and reproducibility, not to redistribute the full hosted Flask application or frontend.

## Install

```bash
pip install -e .
```

## Table validation

```bash
evd3x list-tables
evd3x validate --tables-dir data/tables
evd3x manifest --tables-dir data/tables --out data/local_table_manifest.tsv
```

## Python usage

```python
from evd3x import EVd3xDataStore
from evd3x.analysis import pathway_enrichment, ev_evidence_for_molecules

store = EVd3xDataStore("data/tables")
gene_pathways = store.read("gene_pathways")
results = pathway_enrichment(gene_pathways, ["ENSG00000080815", "ENSG00000142192"])
print(results.head())

ev_rows = store.read("ev_evidence")
print(ev_evidence_for_molecules(ev_rows, ["P49768"]).head())
```

## Included modules

- `evd3x.io`: table loading, schema validation, manifest generation
- `evd3x.table_registry`: schema registry objects from `schemas/canonical_tables.json`
- `evd3x.analysis.pathway`: pathway enrichment and Benjamini Hochberg correction
- `evd3x.analysis.ev_evidence`: EV cargo filters, publication joins, and evidence scores
- `evd3x.analysis.mirna_targets`: miRNA target expansion and experimental versus predicted labels
- `evd3x.analysis.disease`: disease grouping and disease-context seed ranking
- `evd3x.analysis.cell_specificity`: cell context z scoring and ranking
- `evd3x.analysis.ligand_receptor`: LR matching and cell to cell communication scoring
- `evd3x.analysis.ppi`: STRING filtering and one-hop neighbor expansion
- `evd3x.analysis.bridge`: hypothesis bridge scoring
- `evd3x.analysis.network`: compact Cytoscape-style node and edge helpers
- `evd3x.analysis.reverse`: reverse disease, reverse EV evidence, and reverse communication workflows
- `evd3x.analysis`: compatibility exports for the common functions above
- `evd3x.cli`: command line entry point

## Boundary

The functions here preserve the scientific interpretation boundary used throughout EVd3x. A row can support detection, curation, pathway membership, cell context, target prediction, LR curation, or PPI context. These layers should not be read as direct experimental proof of EV transfer or causal signaling unless a separate experiment tests that claim.
