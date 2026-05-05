# Data Sources

EVd3x integrates approximately **28 public source databases** into the **17 canonical curated Parquet tables** documented in [`tables/`](tables/). This file lists those upstream sources.

This repository does **not** redistribute raw upstream downloads. Use of derived outputs remains subject to each upstream source's licence.

---

## Source families and contributing databases

| Layer | Sources |
|---|---|
| Identity / mapping | Ensembl BioMart, miRBase, UniProt, RNAcentral, HGNC, NCBI Gene |
| EV cargo evidence | ExoCarta, Vesiclepedia, SVAtlas, EV-TRACK |
| miRNA-target prediction & curation | miRTarBase, TarBase, TargetScan |
| Pathways | Reactome, KEGG, Gene Ontology (BP), WikiPathways |
| Disease associations | DisGeNET (gene + miRNA tracks) |
| Tissue / RNA / protein expression | Human Protein Atlas, RNALocate, mirMine, miRNA Atlas |
| Cell-type specificity | CellMarker, PanglaoDB, Human Protein Atlas (single-cell) |
| Ligand–receptor / cell communication | CellPhoneDB, OmniPath Intercell, Cellinker, CellTalkDB, Reactome LRdb |
| Protein–protein interactions | STRING |
| Subcellular location | Human Protein Atlas (subcellular), RNALocate |
| Publication metadata | PubMed (NCBI E-utilities), EV-TRACK |

The machine-readable inventory lives in [`data/data_source_inventory.json`](data/data_source_inventory.json).

---

## Source → table provenance

| Canonical table | Primary upstream sources |
|---|---|
| `miRNAs` | miRBase, RNAcentral |
| `genes` | Ensembl BioMart, NCBI Gene, HGNC |
| `proteins` | UniProt |
| `miRNA_targets_scored` | miRTarBase, TarBase, TargetScan |
| `gene_pathways` | Reactome, KEGG, GO BP, WikiPathways |
| `ev_evidence` | ExoCarta, Vesiclepedia, SVAtlas, EV-TRACK |
| `publication_details` | PubMed, EV-TRACK |
| `gene_expression` | Human Protein Atlas, RNALocate |
| `miRNA_expression` | mirMine, miRNA Atlas, RNALocate |
| `cell_specificity_unified` | CellMarker, PanglaoDB, HPA single-cell |
| `ligand_receptor_pairs_full` | CellPhoneDB, OmniPath Intercell, Cellinker, CellTalkDB, Reactome LRdb |
| `gene_annotations` | UniProt subcellular keywords, HPA secretome / membrane proteome |
| `subcellular_location` | Human Protein Atlas (subcellular), RNALocate |
| `gene_disease_associations` | DisGeNET |
| `mirna_disease_associations` | DisGeNET |
| `molecule_summary_data` | Built from `genes`, `proteins`, `miRNAs` |
| `string_interactions` | STRING |

---

## Identifier standards

| ID type | Authority |
|---|---|
| Ensembl Gene ID (`ENSG…`) | Ensembl |
| HGNC symbol | HGNC |
| miRBase mature ID (`MIMAT…`) | miRBase |
| UniProt accession | UniProt |
| Ensembl protein ID (`ENSP…`) | Ensembl (used to bridge to STRING) |
| PubMed ID | PubMed |
| Disease ID (`Cxxxxxxx`) | DisGeNET / UMLS |

---

## Licensing notes

EVd3x produces derived, de-duplicated, identifier-harmonised tables. Some upstream sources have important academic / commercial-use terms:

- **KEGG** — academic redistribution permitted under terms; commercial use requires KEGG Subscription.
- **DisGeNET** — academic free; commercial use requires DisGeNET licence.
- **STRING** — academic redistribution under CC BY 4.0; commercial use requires permission.
- **Human Protein Atlas** — CC BY-SA 4.0 (attribution + share-alike).

See [`docs/license_and_terms.md`](docs/license_and_terms.md) for the full per-source matrix.
