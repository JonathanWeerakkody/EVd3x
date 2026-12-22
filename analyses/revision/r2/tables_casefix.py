"""Tables S1 and S7 after the TarBase identifier correction. S7 miRNA-mRNA rows are rebuilt the same way
as before (direct overlap plus the 119 top shared targets of the six packet miRNAs); the old-table
bridge export must reproduce the existing rows exactly before anything is written."""
import json
from pathlib import Path
import openpyxl

R = Path(__file__).resolve().parents[1]
src = R / "source_data" / "tarbase_fix"
f = R / "submission_package" / "07_Supplementary_Tables_S1-S10.xlsx"
wb = openpyxl.load_workbook(f)
ws = wb["Table_S7"]
head = [c.value for c in ws[1]]
rows = [i for i in range(2, ws.max_row + 1) if ws.cell(i, 1).value == "miRNA_mRNA_bridge"]


def build(tag):
    b = json.loads((src / f"s7_{tag}.json").read_text())
    out = []
    for r in (b["direct_query_overlaps"] + b["shared_targets"])[:len(rows)]:
        out.append({"evidence_layer": "miRNA_mRNA_bridge", "bridge_type": r["bridge_kind"], "target_gene_id": r["gene_id"],
                    "target_gene_symbol": r["gene_label"], "support_count": r["support_count"],
                    "mean_confidence": r["mean_score"], "max_confidence": r["max_score"],
                    "query_mirna_support": "; ".join(r["connected_seed_ids"]),
                    "query_mirna_names": "; ".join(r["connected_seed_labels"]),
                    "query_mrna_support": "direct_query_mRNA" if r["queried_gene"] else "target_derived_mRNA",
                    "ranking_score": r["score"], "source_databases": "Scored"})
    return out


old = build("old")
for i, rec in zip(rows, old):
    for key in ("target_gene_symbol", "support_count", "ranking_score", "query_mirna_names"):
        have, want = ws.cell(i, head.index(key) + 1).value, rec[key]
        same = abs(float(have) - float(want)) < 1e-3 if key == "ranking_score" else str(have) == str(want)
        assert same, (i, key, have, want)
new = build("new")
for i, rec in zip(rows, new):
    for key, value in rec.items():
        ws.cell(i, head.index(key) + 1).value = value

ws = wb["Table_S1"]
for row in ws.iter_rows(min_row=2):
    if row[1].value == "miRNA_targets_scored":
        if row[2].value in ("row_count_inventory", "row_count_current_file"):
            row[3].value = 2541210
        if row[2].value == "columns":
            row[3].value = "miRNA_ID; Gene_ID; Confidence_Score; Source_Database; Evidence_Class; Evidence_Sources; Assays; PMIDs"
        if row[2].value == "update_notes":
            row[3].value = ("Confidence_Score combines evidence tiers from experimental and predicted sources. TarBase identifiers "
                            "are matched to the dictionary spelling and TarBase assay names to the rubric.")
ws = wb["Table_S2"]
swap = {"recommended first-pass miRNA candidate from the Alzheimer natural language search": "curated visible starting miRNA of the case-study packet",
        "recommended_first_pass_miRNAs": "visible_starting_miRNAs",
        "visible recommended miRNA candidates in Figure 1 and Figure 2": "curated visible starting miRNAs in Figure 1 and Figure 2",
        "visible Figure 1 candidate state: PSEN1 mRNA, PSEN1 protein, and three recommended miRNAs": "visible Figure 1 starting state: PSEN1 mRNA, PSEN1 protein, and three curated miRNAs"}
for row in ws.iter_rows(min_row=2):
    for c in row:
        if c.value in swap:
            c.value = swap[c.value]
wb.save(f)
kept = len({r["target_gene_symbol"] for r in old} & {r["target_gene_symbol"] for r in new})
print("S7 rows", len(rows), "targets kept", kept)
