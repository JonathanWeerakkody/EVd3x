# Analysis Modules — Quick Reference

This is a compact reference. The full description, with formulas and endpoint mappings, is in [`ANALYSIS_MODULES.md`](../ANALYSIS_MODULES.md). The installable code is split by module under `evd3x/analysis/`. The older script `scripts/evd3x_analysis_modules.py` remains as a compact standalone reference.

## EV evidence

Filters `ev_evidence` by canonical molecule IDs and preserves provenance columns.

## Pathway enrichment

Runs hypergeometric over-representation testing with Benjamini-Hochberg correction across all tested pathways. Query genes and miRNA-target genes can be tested separately (`layer` parameter).

## Disease grouping

Groups disease rows by `Disease_ID` where available and summarizes molecule support, source support, score, and evidence type.

## Cell specificity

Ranks cell types using expression and marker support. Scores are prioritization metrics and do not prove EV source cell.

## Ligand-receptor

Filters ligand-receptor pairs where query genes appear as ligand or receptor and summarizes partner counts.

## PPI

Filters STRING interactions by `combined_score`, using 700 as the high-confidence default threshold.

## Bridge evidence

Combines evidence count, source breadth, direct overlap, and PPI support into a hypothesis-generation score.


## Code layout

| Module | Purpose |
|---|---|
| `evd3x.analysis.pathway` | Hypergeometric enrichment and FDR correction |
| `evd3x.analysis.ev_evidence` | EV evidence filters, publication joins, summaries, and scores |
| `evd3x.analysis.mirna_targets` | miRNA target expansion, target support summaries, source labels |
| `evd3x.analysis.disease` | Disease grouping, disease context, collective disease summaries |
| `evd3x.analysis.cell_specificity` | Cell rows, z scores, marker bonus, ranked cell contexts |
| `evd3x.analysis.ligand_receptor` | LR matching and cell to cell communication scoring |
| `evd3x.analysis.ppi` | STRING filtering, seed edge retrieval, PPI neighbor expansion |
| `evd3x.analysis.bridge` | Transparent bridge scoring for hypothesis generation |
| `evd3x.analysis.network` | Simple node, edge, and Cytoscape record helpers |
| `evd3x.analysis.reverse` | Reverse disease, EV evidence context, and communication workflows |
