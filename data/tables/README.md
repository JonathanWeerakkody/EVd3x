# Canonical EVd3x Parquet Tables

Place a local snapshot of the 17 canonical EVd3x Parquet tables here to run the analysis code. The tables are documented in `tables/` and are not distributed with this repository.

Expected files:

1. `miRNAs.parquet`
2. `genes.parquet`
3. `proteins.parquet`
4. `miRNA_targets_scored.parquet`
5. `gene_pathways.parquet`
6. `ev_evidence.parquet`
7. `publication_details.parquet`
8. `gene_expression.parquet`
9. `miRNA_expression.parquet`
10. `cell_specificity_unified.parquet`
11. `ligand_receptor_pairs_full.parquet`
12. `gene_annotations.parquet`
13. `subcellular_location.parquet`
14. `gene_disease_associations.parquet`
15. `mirna_disease_associations.parquet`
16. `molecule_summary_data.parquet`
17. `string_interactions.parquet`

Validation command:

```bash
pip install -e .
evd3x validate --tables-dir data/tables
```

The expected columns and row counts are defined in `schemas/canonical_tables.json` and summarized in `data/local_table_manifest.tsv`.
