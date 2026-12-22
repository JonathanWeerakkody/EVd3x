"""Cell-context ranking with absent-gene values counted as zero (as Methods defines them)."""
import sys, json, logging, types
logging.disable(logging.CRITICAL)
SRC = "/home/evd3x/app/app.py"
sys.path.insert(0, "/home/evd3x/app")
s = open(SRC, encoding="utf-8").read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (old, s.count(old)); s = s.replace(old, new)
rep('float(direct_group["specificity_signal"].mean()) if direct_total else 0.0',
    'float(direct_group["specificity_signal"].mean()) if direct_total and len(direct_group) else 0.0')
rep('            if direct_total\n            else 0.0\n        )\n\n        expanded_specificity = (',
    '            if direct_total and len(direct_group)\n            else 0.0\n        )\n\n        expanded_specificity = (')
rep('            float(expanded_group["specificity_signal"].mean())\n            if expanded_total\n',
    '            float(expanded_group["specificity_signal"].mean())\n            if expanded_total and len(expanded_group)\n')
m = types.ModuleType("app"); m.__file__ = SRC; sys.modules["app"] = m
exec(compile(s, SRC, "exec"), m.__dict__)
a = m
a._PAPER_ALZHEIMER_CELL_CONTEXT_ORDER = []
cell = a.app.test_client().post("/api/cell_specificity", json={"query": a._PAPER_ALZHEIMER_GENE_QUERY, "paper_preset": True, "export_full": True}).get_json()
cell.pop("paper_support", None)
lr = a.get_df("lr_pairs"); genes = {g.upper() for g in a._PAPER_ALZHEIMER_EXPANDED_GENES}
cell["lr_rows"] = int(len(lr))
cell["query_ligands"] = sorted(set(lr["ligand_gene_symbol"].astype(str).str.upper()) & genes)
json.dump(cell, open("/root/recalc/cell.json", "w"), default=str)
print("rows", len(cell["cell_ranking"]), "ligands", cell["query_ligands"], "lr", cell["lr_rows"])
