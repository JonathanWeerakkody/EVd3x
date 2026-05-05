# Curated Table Recipes

This document summarises how each of the 17 canonical EVd3x tables is constructed. Full per-table detail (schema, row count, joins, where the table is used in the runtime, and provenance) lives in [`tables/`](../tables/). The pipeline-level description is in [`DATA_PIPELINE.md`](../DATA_PIPELINE.md).

| Table | Construction recipe |
|---|---|
| `genes.parquet` | Canonicalize Ensembl/UniProt gene metadata into a gene dictionary keyed by `Gene_ID`. |
| `miRNAs.parquet` | Normalize mature miRNA names and miRBase accessions into `miRBase_ID` records. |
| `proteins.parquet` | Map UniProt proteins to corresponding gene IDs and symbols. |
| `molecule_summary_data.parquet` | Merge gene, protein, and miRNA summary fields for search and node summaries. |
| `ev_evidence.parquet` | Unify ExoCarta, Vesiclepedia, SVAtlas, and EV-TRACK-linked evidence rows. |
| `publication_details.parquet` | Extract EV-TRACK publication metadata keyed by PubMed ID. |
| `miRNA_targets_scored.parquet` | Merge miRTarBase, TarBase, and TargetScan target evidence with confidence scores. |
| `gene_pathways.parquet` | Combine pathway memberships from Reactome, KEGG, Gene Ontology, and WikiPathways. |
| `gene_disease_associations.parquet` | Process DisGeNET gene-disease rows with scores, evidence type, and publication metadata. |
| `mirna_disease_associations.parquet` | Process miRNA disease rows and retain miRBase/gene mediation fields. |
| `gene_expression.parquet` | Standardize HPA/RNALocate expression and localization evidence for genes. |
| `miRNA_expression.parquet` | Standardize miRNA expression/localization evidence from miRNA-atlas, mirMine, and RNALocate. |
| `subcellular_location.parquet` | Store subcellular location and reliability evidence. |
| `cell_specificity_unified.parquet` | Aggregate CellMarker, PanglaoDB, and HPA single-cell marker/expression fields. |
| `ligand_receptor_pairs_full.parquet` | Merge ligand-receptor pairs from CellPhoneDB, OmniPath, Cellinker, CellTalkDB, and Reactome LRdb. |
| `string_interactions.parquet` | Store STRING protein-protein interactions and evidence-channel scores. |
| `gene_annotations.parquet` | Store secreted/membrane annotation flags for protein-centric interpretation. |

Run `scripts/evd3x_table_recipes.py` to validate the inventory and optionally compare schemas to local Parquet files. See the per-table docs in [`../tables/`](../tables/) for full schemas.
