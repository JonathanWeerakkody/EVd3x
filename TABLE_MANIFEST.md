# Table Manifest

The 17 canonical Parquet tables that constitute the EVd3x analysis substrate.

## Quick index

| # | Table | Rows | Cols | Size | Per-table doc |
|---|---|---:|---:|---:|---|
| 1 | `miRNAs.parquet` | 2,656 | 9 | 0.18 MB | [tables/01_miRNAs.md](tables/01_miRNAs.md) |
| 2 | `genes.parquet` | 21,763 | 13 | 5.65 MB | [tables/02_genes.md](tables/02_genes.md) |
| 3 | `proteins.parquet` | 19,343 | 14 | 20.96 MB | [tables/03_proteins.md](tables/03_proteins.md) |
| 4 | `miRNA_targets_scored.parquet` | 2,541,210 | 8 | 13.99 MB | [tables/04_miRNA_targets_scored.md](tables/04_miRNA_targets_scored.md) |
| 5 | `gene_pathways.parquet` | 404,758 | 5 | 11.76 MB | [tables/05_gene_pathways.md](tables/05_gene_pathways.md) |
| 6 | `ev_evidence.parquet` | 234,090 | 8 | 1.05 MB | [tables/06_ev_evidence.md](tables/06_ev_evidence.md) |
| 7 | `publication_details.parquet` | 3,350 | 9 | 0.31 MB | [tables/07_publication_details.md](tables/07_publication_details.md) |
| 8 | `gene_expression.parquet` | 2,479,776 | 11 | 5.98 MB | [tables/08_gene_expression.md](tables/08_gene_expression.md) |
| 9 | `miRNA_expression.parquet` | 291,427 | 8 | 4.00 MB | [tables/09_miRNA_expression.md](tables/09_miRNA_expression.md) |
| 10 | `cell_specificity_unified.parquet` | 1,587,444 | 8 | 3.60 MB | [tables/10_cell_specificity_unified.md](tables/10_cell_specificity_unified.md) |
| 11 | `ligand_receptor_pairs_full.parquet` | 25,779 | 7 | 1.34 MB | [tables/11_ligand_receptor_pairs_full.md](tables/11_ligand_receptor_pairs_full.md) |
| 12 | `gene_annotations.parquet` | 19,424 | 3 | 0.16 MB | [tables/12_gene_annotations.md](tables/12_gene_annotations.md) |
| 13 | `subcellular_location.parquet` | 13,534 | 14 | 0.35 MB | [tables/13_subcellular_location.md](tables/13_subcellular_location.md) |
| 14 | `gene_disease_associations.parquet` | 501,157 | 16 | 27.18 MB | [tables/14_gene_disease_associations.md](tables/14_gene_disease_associations.md) |
| 15 | `mirna_disease_associations.parquet` | 145 | 17 | 0.02 MB | [tables/15_mirna_disease_associations.md](tables/15_mirna_disease_associations.md) |
| 16 | `molecule_summary_data.parquet` | 43,762 | 26 | 26.30 MB | [tables/16_molecule_summary_data.md](tables/16_molecule_summary_data.md) |
| 17 | `string_interactions.parquet` | 13,715,404 | 10 | 91.54 MB | [tables/17_string_interactions.md](tables/17_string_interactions.md) |

Totals: ~21.9 M rows, ~206 MB on disk.

## Auxiliary runtime caches (excluded from the canonical 17)

| File | Purpose |
|---|---|
| `mirna_annotation_cache.parquet` | miRNA description enrichment cache |
| `gene_description_cache.parquet` | Gene description enrichment cache |
| `protein_description_cache.parquet` | Protein description enrichment cache |

These are display/runtime caches and not part of the canonical scientific substrate.
