# Alzheimer case study: manuscript calculations

Scripts that follow the Methods of the EVd3x manuscript, with their results. They read the case-study gene set
recorded in Supplementary Table S2.

| Script | Manuscript | Input | Results |
|---|---|---|---|
| `pathway_enrichment.py` | Figures 4 and S9, Table S5 | `genes`, `gene_pathways` tables | `results/pathway_enrichment_26genes.csv`, `results/pathway_enrichment_summary.json` |
| `disease_priority.py` | Figure 3, Table S4 ranking | Supplementary Table S4 | `results/disease_priority_ranking.csv` |
| `cell_context.py` | Figure 5, Table S6 rankings and pairs | `genes`, `gene_annotations`, `cell_specificity_unified`, `ligand_receptor_pairs_review` | `results/cell_context_ranking.csv`, `results/cell_pair_candidates.csv` |
| `random_sets.py` | Figure S10B-D | `gene_pathways`, `gene_disease_associations` | `results/random_sets.csv`, `results/random_sets_summary.json` |

```bash
python pathway_enrichment.py DATA_DIR results
python disease_priority.py EVd3x_Supplementary_Tables_S1-S10.xlsx results
python cell_context.py DATA_DIR results
python random_sets.py DATA_DIR results
```

`DATA_DIR` is a local EVd3x table snapshot. The merged tables are not distributed with this repository because
upstream terms apply (see `docs/license_and_terms.md`). Requirements: pandas, numpy, scipy, pyarrow (and openpyxl to
read the supplementary workbook).

These scripts differ from the lightweight modules in `evd3x/analysis/`, which are simplified references and do not
reproduce the manuscript figures. The website applies the same Benjamini-Hochberg
correction across all tested pathways for every query. For collections that mix genes and miRNAs, the website tests
the query genes and the miRNA-target genes separately by default (the "Genes analysed" selector); the case study keeps
the pooled 26-gene set used in the manuscript.
