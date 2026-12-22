# Reproducing the revised manuscript figures

These scripts rebuild the figures, tables and audits of the revised EVd3x manuscript (VESIC-D-26-00022) from an EVd3x table snapshot (`sample_databases/*.parquet`, release v2.0) and the raw source files under `data_sources/`. Section 5.2 of the manuscript lists the row count of each canonical table in the snapshot. Table S1 gives the upstream resource versions and download dates.

| Item | Script | Inputs | Output |
|---|---|---|---|
| Species screen (11,195 nonhuman-only EV rows) and the 670 curated CellPhoneDB ligand–receptor pairs | `r1_snapshot_and_audits/prepare_review_data.py` | `sample_databases/ev_evidence.parquet`, Vesiclepedia and ExoCarta experiment files, `results/cellphonedb_directional_protein_pairs.csv` | `ev_evidence_review.parquet`, `ev_evidence_nonhuman_review.parquet`, `ligand_receptor_pairs_review.parquet` |
| Derivation of the 670 pairs, bovine PSEN1 trace, localization labels, plasma panels, disease ranking by counting unit | `r1_snapshot_and_audits/audit_evidence.py` | website checkout, submitted tables | `results/*.csv` (Data S1) |
| Figures 1, 3 and 5 values; cell context; cell pairs | `r1_figures/compute_figures_1_3_5.py`, `compute_cell_context.py`, `compute_cell_pairs.py` | review snapshot, Table S2 seed | JSON values used by the plots |
| Figure 4 and Table S5 enrichment (BH across all tested pathways) | `r1_figures/pathway_enrichment_26genes.py`, `plot_figure4.py` | `gene_pathways.parquet` | `pathway_enrichment_26genes.csv` |
| Figure 7 | `r1_figures/plot_comparison.py` | `audit_evidence.py` outputs | Figure 7 |
| Figures S1–S10, S5, S11 | `r1_figures/build_supplementary_figures.py`, `plot_figure_s5.py`, `plot_model_selection.py` | snapshot and benchmark CSVs | supplementary figures |
| Figures 1, 2, 5, 6 (R2 layout) | `r2/figure_captures/plot_figures_1_3_5.py` (Figure 1); `capture_r2.mjs` with `cdp.mjs`, then `assemble_r2.py` (Figures 2, 5, 6) | evd3x.com (live captures, Alzheimer example), computed values | `Figure_{1,2,5,6}_R2.png` |
| Figures 1 and 2 after the TarBase identifier correction | `r2/figure_captures/figure1_casefix.py`, `capture_chat.mjs`, `capture_fig2_casefix.mjs` | corrected computed values, evd3x.com | updated Figure 1 and Figure 2 |
| Counts in Figures S1 and S5 after the correction | `r2/patch_si_counts.py` | submitted Supplementary Information | `Figure_S1_R2.png`, `Figure_S5_R2.png` |
| Tables S1, S2 and S7 after the correction | `r2/tables_casefix.py` | corrected bridge export | Supplementary Tables workbook |
| Figure S12 (default disease-first rule, ten diseases) | `r2/multi_disease.py`, `r2/figure_s12.py` | snapshot | Figure S12 and its Data S1 sheets |
| Density-matched random sets (Results 2.6) | `r2/matched_null.py` (seed 20261221) | snapshot, `analyses/manuscript_case_study/disease_priority.py` | `results/matched_null_summary.json`, per-set table in Data S1 |
| miRNA–target evidence classes (Methods 5.2) | `r2/target_evidence.py` | miRTarBase, DIANA-TarBase and TargetScan files under `data_sources/03_miRNA_targets/` | `miRNA_targets_scored` with Evidence_Class, Evidence_Sources, Assays, PMIDs, TarBase identifiers matched to the dictionaries |
| Table-first workflow on a complete cargo list (Supplementary Note 3) | `r2/large_list.py`, which calls `scripts/batch_ev_review.py` | 1,016 proteins of Gonzales et al. 2009 (PMID 19056867; GO:0070062, direct assay, QuickGO) | `results/large_list_summary.json`, `results/large_list_resolution_and_coverage.csv` |

Scoring and mapping versions are those of release v2.0. Scoring formulas and cutoffs are given in Methods 5.5–5.7 and in `docs` section 13 of the website. Identifier harmonization is described in Methods 5.2 and `DATA_PIPELINE.md`. Paths at the top of each script point to the local snapshot; change them to your checkout.
