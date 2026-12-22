"""Recompute Figure 1, 3 and 5 values with every written-in display override switched off."""
import sys, json, logging, collections, datetime
logging.disable(logging.CRITICAL)
sys.path.insert(0, "/home/evd3x/app")
import app as a

# switch off the overrides; documented inputs (Table S2 gene universe, Table S4 rows) stay
a._shape_paper_alzheimer_network_elements = lambda elements, stats: elements
a._apply_paper_alzheimer_disease_order = lambda groups: groups
a._PAPER_ALZHEIMER_CELL_CONTEXT_ORDER = []
a._is_paper_alzheimer_phrase = lambda text: False

c = a.app.test_client()
Q = a._PAPER_ALZHEIMER_GENE_QUERY
out = {"computed_on": datetime.date.today().isoformat(), "query": Q}

net = c.get("/api/pathway", query_string={"query": Q, "mode": "multi", "top_n": 30, "legacy_layout": "true",
            "expand_strategy": "shared_with_fill", "paper_preset": 1}).get_json()
out["network"] = {"elements": net["elements"], "stats": net["stats"], "meta": net.get("meta")}

dis = c.get("/api/collective_disease_analysis", query_string={"query": Q, "top_n": 30, "paper_preset": 1}).get_json()
groups = []
for g in dis.get("grouped_associations") or []:
    rows = g.pop("associations", [])
    g["mesh"] = sorted({str(r.get("MeSH_Disease_Classes") or "") for r in rows})
    g["pub_ids"] = sorted({str(r.get("Publication_ID") or "") for r in rows})
    groups.append(g)
out["disease"] = {"groups": groups, "n_associations": len(dis.get("associations") or []),
                  "processing": dis.get("processing"), "warnings": dis.get("warnings")}

cell = c.post("/api/cell_specificity", json={"query": Q, "paper_preset": True}).get_json()
cell.pop("paper_support", None)
out["cell"] = cell

out["reverse"] = a._build_reverse_disease_payload("Early onset Alzheimer's disease with behavioral disturbance", top_k=14)
out["collective"] = c.get("/api/collective_tissue", query_string={"query": Q.lower(), "top_n": 30}).get_json()
json.dump(out, open("/root/recalc/out135.json", "w"), default=str)
print("done", {k: (len(v) if hasattr(v, "__len__") else v) for k, v in out.items()})
print("cell keys", list(cell)[:12])
