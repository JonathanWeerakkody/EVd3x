import pandas as pd

from evd3x.analysis.bridge import bridge_score
from evd3x.analysis.cell_specificity import rank_cell_specificity
from evd3x.analysis.disease import summarize_disease_evidence
from evd3x.analysis.ev_evidence import ev_evidence_for_molecules, summarize_ev_evidence
from evd3x.analysis.ligand_receptor import ligand_receptor_matches
from evd3x.analysis.mirna_targets import label_target_evidence, summarize_target_support
from evd3x.analysis.pathway import pathway_enrichment
from evd3x.analysis.ppi import high_confidence_string_edges
from evd3x.analysis.reverse import reverse_evidence_by_context


def test_ev_evidence_module():
    ev = pd.DataFrame(
        {
            "Molecule_Standard_ID": ["P1", "P2"],
            "Molecule_Type": ["protein", "gene"],
            "PubMed_ID": ["1", "2"],
            "Source_Database": ["ExoCarta", "Vesiclepedia"],
            "Sample_Type": ["plasma", "urine"],
            "Isolation_Method": ["SEC", "UC"],
            "Detection_Method": ["MS", "RNA-seq"],
        }
    )
    rows = ev_evidence_for_molecules(ev, ["P1"])
    assert len(rows) == 1
    assert summarize_ev_evidence(rows).iloc[0]["evidence_rows"] == 1
    assert len(reverse_evidence_by_context(ev, "plasma")) == 1


def test_pathway_and_bh_module():
    pathways = pd.DataFrame(
        {
            "Gene_ID": ["G1", "G2", "G3"],
            "Pathway_Source": ["GO", "GO", "GO"],
            "Pathway_Name": ["A", "A", "B"],
            "Pathway_Category": ["cat", "cat", "cat"],
            "Pathway_Description": ["", "", ""],
        }
    )
    out = pathway_enrichment(pathways, ["G1", "G2"], min_overlap=1)
    assert set(out["Pathway_Name"]) == {"A"}


def test_disease_cell_lr_ppi_target_bridge_modules():
    disease = pd.DataFrame(
        {
            "Gene_ID": ["G1"],
            "Gene_Symbol": ["A"],
            "Disease_ID": ["D1"],
            "Disease_Name": ["Disease one"],
            "Score": [0.9],
            "Source": ["CURATED"],
            "Association_Type": ["Biomarker"],
        }
    )
    assert summarize_disease_evidence(disease).iloc[0]["display_name"] == "Disease one"

    cells = pd.DataFrame(
        {
            "Gene_ID": ["G1", "G1"],
            "Gene_Symbol": ["A", "A"],
            "Cell_Type": ["Neuron", "Astrocyte"],
            "System": ["Nervous", "Nervous"],
            "Expression_Value": [10, 1],
            "Source": ["HPA", "HPA"],
            "Is_Marker": [True, False],
        }
    )
    assert rank_cell_specificity(cells).iloc[0]["Cell_Type"] == "Neuron"

    lr = pd.DataFrame(
        {
            "ligand_gene_symbol": ["A"],
            "receptor_gene_symbol": ["B"],
            "sources": ["CellPhoneDB;OmniPath"],
        }
    )
    assert ligand_receptor_matches(lr, ["A"]).iloc[0]["source_count"] == 2

    ppi = pd.DataFrame({"protein1": ["E1"], "protein2": ["E2"], "combined_score": [800]})
    assert len(high_confidence_string_edges(ppi, 700)) == 1

    targets = pd.DataFrame(
        {
            "miRNA_ID": ["M1"],
            "Gene_ID": ["G1"],
            "Confidence_Score": [0.8],
            "Source_Database": ["miRTarBase"],
        }
    )
    assert summarize_target_support(targets).iloc[0]["support_count"] == 1
    assert label_target_evidence("miRTarBase;TargetScan") == "experimental_and_predicted"
    assert bridge_score(1, 2, 10, True) == 660
