# Licence and Upstream Terms

This repository contains documentation describing the EVd3x web application. It does not redistribute raw upstream database files.

EVd3x derives its 17 canonical Parquet tables from public sources. Users must consult upstream terms before reusing or redistributing derived data outside the EVd3x platform.

## Per-source summary

| Source | Typical academic terms | Notes for redistribution |
|---|---|---|
| Ensembl | Open / no licence required | Cite Ensembl release version |
| miRBase | Free for academic use | Cite Griffiths-Jones et al. |
| UniProt | CC BY 4.0 | Attribution required |
| RNAcentral | CC0 | Public domain |
| HGNC | CC0 | Public domain |
| NCBI Gene / PubMed | Public domain (US Gov) | Cite NCBI |
| ExoCarta | Free for academic use | Cite Mathivanan et al. |
| Vesiclepedia | Free for academic use | Cite Kalra et al. |
| EV-TRACK | Open | Cite Van Deun et al. |
| SVAtlas | Free for academic use | Cite source publication |
| miRTarBase | Academic licence | Commercial requires permission |
| TarBase | Academic licence | Cite Karagkouni et al. |
| TargetScan | Free | Cite Agarwal / Bartel et al. |
| Reactome | CC BY 4.0 | Attribution required |
| KEGG | **Academic only**; commercial use requires KEGG Subscription | Names + categories are stored, not raw KGML |
| Gene Ontology (GO) | CC BY 4.0 | Attribution required |
| WikiPathways | CC0 (most pathways) | Per-pathway licence varies |
| DisGeNET | **Academic free**; commercial requires DisGeNET licence | Verify before commercial use |
| Human Protein Atlas | CC BY-SA 4.0 | Attribution + share-alike |
| RNALocate | Free for academic use | Cite source |
| mirMine | Free for academic use | Cite source |
| miRNA Atlas | Free for academic use | Cite source |
| CellMarker | Free for academic use | Cite source |
| PanglaoDB | CC BY 4.0 | Attribution required |
| CellPhoneDB | MIT | Permissive |
| OmniPath Intercell | Academic free | Verify per-resource licences |
| Cellinker | Academic free | Cite source |
| CellTalkDB | Academic free | Cite source |
| STRING | CC BY 4.0 (academic redistribution); **commercial requires STRING permission** | Verify before commercial use |

## Project-derived data

The 17 canonical Parquet tables are derived works. Where the upstream licence is share-alike or attribution-required (HPA, STRING, UniProt, Reactome, GO, PanglaoDB, CellPhoneDB), those terms propagate to derived data.

## Code

Application code (`app.py`, `evd3x_agent/`, frontend assets) is licensed separately under the project's chosen open-source licence — see the production app repository.
