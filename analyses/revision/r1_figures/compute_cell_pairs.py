"""Cell-pair candidates from oligodendrocytes with the curated pairs, and the role record for each PSEN1 pair."""
import sys, json, logging, datetime
logging.disable(logging.CRITICAL)
sys.path.insert(0, "/home/evd3x/app")
import app as a, pandas as pd
c = a.app.test_client()
out = {"computed_on": datetime.date.today().isoformat(), "source_cells": ["Oligodendrocytes"]}
r = c.post("/api/cell_communication_v2", json={"query": a._PAPER_ALZHEIMER_GENE_QUERY, "paper_preset": True,
    "selected_cells": out["source_cells"], "detail_limit": 5000, "focus_mode": "broad", "heatmap_top_targets": 200}).get_json()
r.pop("paper_support", None)
out["response"] = r
cur = a.get_df("lr_pairs")
full = pd.read_parquet("/home/evd3x/app/sample_databases/ligand_receptor_pairs_full.parquet")
ann = a.get_df("gene_annotations")
def info(g):
    x = ann[ann["gene_symbol"].astype(str).str.upper() == g]
    return {"secreted": bool(x["is_secreted"].fillna(False).any()), "membrane": bool(x["is_membrane"].fillna(False).any())}
out["pairs"] = {}
for lig, rec in [("PSEN1", "NOTCH2"), ("PSEN1", "NOTCH1"), ("PSEN1", "CTNNB1")]:
    f = full[(full["ligand_gene_symbol"] == lig) & (full["receptor_gene_symbol"] == rec)]
    out["pairs"][f"{lig}-{rec}"] = {"imported_rows": len(f), "imported_sources": sorted(set(";".join(f["sources"].astype(str)).split(";")))[:40],
        "curated_rows": int(((cur["ligand_gene_symbol"] == lig) & (cur["receptor_gene_symbol"] == rec)).sum()),
        "ligand": info(lig), "partner": info(rec),
        "partner_is_curated_receptor": bool((cur["receptor_gene_symbol"] == rec).any()),
        "ligand_is_curated_ligand": bool((cur["ligand_gene_symbol"] == lig).any())}
n = {r: len(set(";".join(full[(full["ligand_gene_symbol"] == "APP") & (full["receptor_gene_symbol"] == r)]["sources"].astype(str)).split(";")))
     for r in sorted(cur[cur["ligand_gene_symbol"] == "APP"]["receptor_gene_symbol"])}
out["app_labels"] = {"min": min(n.values()), "max": max(n.values()), "by_receptor": n}
json.dump(out, open("/root/recalc/comm.json", "w"), default=str)
print({k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
print(json.dumps(out["pairs"])[:1500])
