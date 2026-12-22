"""Rule-built disease examples versus the curated Alzheimer case study (Reviewer 4, major 2-3).

1. Disease-first starter from the live site (/api/agent/reverse_disease, top_k 20): ranked genes and miRNA bridges.
2. Gene set = starter genes + up to 30 targets of the starter miRNAs, built with the website's default rule
   (_build_relevant_gene_set, shared_first_fill: targets shared by >= 2 query miRNAs first, ranked by
   mean confidence x number of supporting miRNAs, then filled by the same score).
3. Downstream analyses on each set with the manuscript methods: reported human EV records, pathway
   over-representation (BH across all tested pathways), disease-area profile, cell-context ranking.

    .venv/bin/python multi_disease.py            # uses cached starters if present
    REFRESH=1 .venv/bin/python multi_disease.py  # re-query the live site
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE.parent / "source_data" / "multi_disease"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE / "case_study_scripts"))
from pathway_enrichment import enrich  # noqa: E402  (manuscript method, copied from the public repository)
import cell_context as cc  # noqa: E402

CURATED = ("PSEN1 APP BACE1 MAPT APOE PSEN2 NOTCH1 NOTCH2 NOTCH3 NOTCH4 CTNNB1 LRRK2 IRS1 HIPK2 KDM5B DCP1A "
           "CBX5 CDK6 CDK8 CRKL CSNK1G1 MAP3K2 AAK1 NFAT5 ORAI2 CMTM4").split()
QUERIES = [  # (label, area, query text exactly as typed)
    ("Alzheimer (rule)", "Neurological", "early-onset Alzheimer's disease with behavioral disturbance"),
    ("Alzheimer (broad term)", "Neurological", "Alzheimer disease"),
    ("Parkinson", "Neurological", "Parkinson disease"),
    ("ALS", "Neurological", "amyotrophic lateral sclerosis"),
    ("Colorectal cancer", "Cancer", "Colorectal Carcinoma"),
    ("Breast cancer", "Cancer", "Malignant neoplasm of breast"),
    ("Lung cancer (NSCLC)", "Cancer", "Non-Small Cell Lung Carcinoma"),
    ("Type 2 diabetes", "Metabolic", "Diabetes Mellitus, Non-Insulin-Dependent"),
    ("Rheumatoid arthritis", "Immune", "Rheumatoid Arthritis"),
    ("Atherosclerosis", "Cardiovascular", "Atherosclerosis"),
]
TOP_N = 30


def starter(query):
    cache = OUT / "starters.json"
    store = json.loads(cache.read_text()) if cache.exists() else {}
    if query in store and os.environ.get("REFRESH") != "1":
        return store[query]
    url = "https://evd3x.com/api/agent/reverse_disease?" + urllib.parse.urlencode({"disease": query, "top_k": 20})
    req = urllib.request.Request(url, headers={"User-Agent": "EVd3x verification"})
    store[query] = json.load(urllib.request.urlopen(req, timeout=120))
    cache.write_text(json.dumps(store, indent=1))
    return store[query]


genes = pd.read_parquet(DATA / "genes.parquet", columns=["Gene_ID", "Gene_Symbol"]).dropna()
gda = pd.read_parquet(DATA / "gene_disease_associations.parquet",
                      columns=["Gene_ID", "Gene_Symbol", "Disease_ID", "Disease_Name", "Publication_ID",
                               "MeSH_Disease_Classes"])
# symbol -> primary Ensembl ID (prefer the ID used in the disease table, then the lowest ID)
in_gda = set(gda.Gene_ID)
genes["pref"] = ~genes.Gene_ID.isin(in_gda)
genes = genes.sort_values(["pref", "Gene_ID"])
sym2id = {s.lower(): i for s, i in zip(genes.Gene_Symbol[::-1], genes.Gene_ID[::-1])}
id2sym = dict(zip(genes.Gene_ID, genes.Gene_Symbol))
mirnas = pd.read_parquet(DATA / "miRNAs.parquet", columns=["miRBase_ID", "miRNA_Name"])
mir2id = {str(n).lower(): i for n, i in zip(mirnas.miRNA_Name, mirnas.miRBase_ID)}
targets = pd.read_parquet(DATA / "miRNA_targets_scored.parquet", columns=["miRNA_ID", "Gene_ID", "Confidence_Score"])


def build_set(gene_symbols, mirna_names, top_n=TOP_N):
    """Mirror of app._build_relevant_gene_set with expand_strategy=shared_first_fill."""
    seeds = {sym2id[g.lower()] for g in gene_symbols if g.lower() in sym2id}
    mids = {mir2id[m.lower()] for m in mirna_names if m.lower() in mir2id}
    t = targets[targets.miRNA_ID.isin(mids)].dropna()
    agg = t.groupby("Gene_ID").agg(n=("miRNA_ID", "nunique"), mean=("Confidence_Score", "mean"),
                                   mx=("Confidence_Score", "max")).reset_index()
    agg["score"] = agg["mean"] * agg.n
    agg = agg.sort_values(["score", "n", "mean", "mx", "Gene_ID"], ascending=False)
    shared, fill = agg[agg.n >= 2], agg[agg.n < 2]
    top = pd.concat([shared.head(top_n), fill.head(max(0, top_n - min(len(shared), top_n)))])
    expanded = [g for g in top.Gene_ID if g not in seeds]
    return seeds, mids, expanded


# ---- assemble sets ----
sets, core, meta = {}, {}, []
cur_ids = {sym2id[g.lower()] for g in CURATED}
sets["Alzheimer (curated)"] = cur_ids
# disease layer of the curated packet: PSEN1 and the eight hand-picked Alzheimer anchors (Table S2)
core["Alzheimer (curated)"] = {sym2id[g.lower()] for g in
                               "PSEN1 APP BACE1 MAPT APOE PSEN2 NOTCH1 NOTCH2 CTNNB1".split()}
meta.append(dict(label="Alzheimer (curated)", area="Neurological", query="curated case-study packet (Table S2)",
                 matched_disease="Early onset Alzheimer's disease with behavioral disturbance", matched_ids="C3697680",
                 starter_genes=";".join(CURATED[:1]), starter_mirnas=6, seed_genes=1, expanded_genes=25,
                 total_genes=len(cur_ids), rule="curated"))
starters = {}
for label, area, q in QUERIES:
    s = starter(q)
    starters[label] = s
    ents = s["ranked_entities"]
    g = [e["entity_name"] for e in ents if "mrna" in str(e.get("entity_type", "")).lower()]
    m = [e["entity_name"] for e in ents if "mirna" in str(e.get("entity_type", "")).lower()]
    seeds, mids, expanded = build_set(g, m)
    sets[label] = seeds | set(expanded)
    core[label] = set(seeds)
    md = s["matched_diseases"][0]
    meta.append(dict(label=label, area=area, query=q, matched_disease=md.get("disease_display"),
                     matched_ids=str(md.get("Disease_ID", "")), starter_genes=";".join(g), starter_mirnas=len(mids), seed_genes=len(seeds),
                     expanded_genes=len(expanded), total_genes=len(sets[label]), rule="default"))
meta = pd.DataFrame(meta)
labels = list(sets)

# ---- 1. gene-set overlap ----
jac = pd.DataFrame([[len(sets[a] & sets[b]) / len(sets[a] | sets[b]) for b in labels] for a in labels],
                   index=labels, columns=labels)
membership = pd.DataFrame([(lab, g, id2sym.get(g, g)) for lab in labels for g in sorted(sets[lab])],
                          columns=["set", "Gene_ID", "Gene_Symbol"])

# ---- 2. reported human EV records ----
ev = pd.read_parquet(DATA / "ev_evidence_review.parquet",
                     columns=["Molecule_Standard_ID", "Molecule_Type", "PubMed_ID", "Sample_Type", "Reported_Species"])
ev = ev[ev.Reported_Species == "Homo sapiens"]
prot = pd.read_parquet(DATA / "proteins.parquet", columns=["Protein_ID", "Corresponding_Gene_ID"]).dropna()
p2g = dict(zip(prot.Protein_ID, prot.Corresponding_Gene_ID))
ev["Gene_ID"] = np.where(ev.Molecule_Type == "Protein", ev.Molecule_Standard_ID.map(p2g), ev.Molecule_Standard_ID)
ev = ev.dropna(subset=["Gene_ID"])


def category(s):
    s = str(s).lower()
    if s in {"plasma", "serum", "blood", "platelets", "whole blood"} or "plasma" in s or "serum" in s:
        return "Blood"
    if "urine" in s:
        return "Urine"
    if "cerebrospinal" in s:
        return "CSF"
    if any(k in s for k in ["saliva", "milk", "seminal", "ascites", "effusion", "amniotic", "bile", "lavage", "tear",
                            "synovial", "fluid", "sputum", "nasal"]):
        return "Other biofluids"
    if any(k in s for k in ["cancer", "carcinoma", "melanoma", "glioblastoma", "glioma", "leukemia", "lymphoma",
                            "astrocytoma", "neuroblastoma", "tumor", "myeloma", "sarcoma", "blastoma"]):
        return "Cancer cells"
    if "cell" in s or "fibroblast" in s or "lympho" in s or "cyte" in s or "blast" in s:
        return "Non-cancer cells"
    return "Tissue / other"


ev["category"] = ev.Sample_Type.map(category)
CATS = ["Blood", "Urine", "CSF", "Other biofluids", "Non-cancer cells", "Cancer cells", "Tissue / other"]
ev_rows = []
for lab in labels:
    sub = ev[ev.Gene_ID.isin(sets[lab])]
    row = {"set": lab, "genes": len(sets[lab]), "genes_with_ev": sub.Gene_ID.nunique(),
           "ev_rows": len(sub), "ev_publications": sub.PubMed_ID.nunique()}
    for c in CATS:
        row[c] = sub[sub.category == c].Gene_ID.nunique() / len(sets[lab])
    ev_rows.append(row)
ev_cov = pd.DataFrame(ev_rows)

# ---- 3. pathways (manuscript method: BH across all tested pathways) ----
pw = pd.read_parquet(DATA / "gene_pathways.parquet")
gfull = pd.read_parquet(DATA / "genes.parquet", columns=["Gene_ID", "Gene_Symbol"])
pw_rows, pw_top = [], []
for lab in labels:
    syms = sorted({id2sym.get(g, g) for g in sets[lab]})
    res, info = enrich(pw, gfull, syms)
    sig = res[res.significant]
    pw_rows.append({"set": lab, "annotated": info["genes_annotated"], "tested": info["pathways_tested"],
                    "significant": len(sig), "membership_rows": info["membership_rows"]})
    for _, r in sig.head(5).iterrows():
        pw_top.append({"set": lab, "pathway": r.pathway, "source": r.source, "overlap": r.overlap_count,
                       "q_value": r.q_value, "overlap_genes": r.overlap_genes})
    res.assign(set=lab).to_csv(OUT / f"pathways_{lab.replace(' ', '_').replace('(', '').replace(')', '')}.csv",
                               index=False)
pw_sum, pw_top = pd.DataFrame(pw_rows), pd.DataFrame(pw_top)
# layers analysed separately, as the website now does: disease genes versus miRNA-target genes
layer_rows = []
for lab in labels:
    row = {"set": lab}
    for name, ids_ in [("disease", core[lab]), ("mirna_target", sets[lab] - core[lab])]:
        syms = sorted({id2sym.get(g, g) for g in ids_})
        res, info = enrich(pw, gfull, syms)
        sig = res[res.significant]
        row.update({f"{name}_genes": len(syms), f"{name}_significant": len(sig),
                    f"{name}_top": sig.pathway.iloc[0] if len(sig) else "",
                    f"{name}_top_source": sig.source.iloc[0] if len(sig) else "",
                    f"{name}_top_q": float(sig.q_value.iloc[0]) if len(sig) else None,
                    f"{name}_top3": "; ".join(sig.pathway.head(3))})
    layer_rows.append(row)
layers = pd.DataFrame(layer_rows)
# rank of the pathway named after the queried disease (keyword fixed from the disease name, before analysis)
KEYWORD = {"Alzheimer (curated)": "alzheimer", "Alzheimer (rule)": "alzheimer", "Alzheimer (broad term)": "alzheimer",
           "Parkinson": "parkinson", "ALS": "amyotrophic lateral sclerosis", "Colorectal cancer": "colorectal cancer",
           "Breast cancer": "breast cancer", "Lung cancer (NSCLC)": "non-small cell lung cancer",
           "Type 2 diabetes": "type ii diabetes", "Rheumatoid arthritis": "rheumatoid arthritis",
           "Atherosclerosis": "atherosclerosis"}
named_rows = []
for lab in labels:
    row = {"set": lab, "keyword": KEYWORD[lab]}
    for name, ids_ in [("disease", core[lab]), ("mirna_target", sets[lab] - core[lab]), ("pooled", sets[lab])]:
        res, _ = enrich(pw, gfull, sorted({id2sym.get(g, g) for g in ids_}))
        sig = res[res.significant].reset_index(drop=True)
        hit = sig[sig.pathway.str.lower().str.contains(KEYWORD[lab], regex=False)]
        row[f"{name}_named_rank"] = int(hit.index[0]) + 1 if len(hit) else None
        row[f"{name}_named_pathway"] = hit.pathway.iloc[0] if len(hit) else ""
        row[f"{name}_significant"] = len(sig)
    named_rows.append(row)
named = pd.DataFrame(named_rows)
# significant-pathway overlap between sets
sigsets = {}
for lab in labels:
    f = OUT / f"pathways_{lab.replace(' ', '_').replace('(', '').replace(')', '')}.csv"
    r = pd.read_csv(f)
    sigsets[lab] = set(zip(r[r.significant].pathway, r[r.significant].source))

# ---- 4. disease-area profile (share of distinct publications by MeSH class) ----
d = gda[gda.Gene_ID.isin(set().union(*sets.values()))].dropna(subset=["Publication_ID"]).copy()
d["mesh"] = d.MeSH_Disease_Classes.fillna("").str.split(";")
d = d.explode("mesh")
d["mesh"] = d.mesh.str.strip().str.replace(r"\s*\(C\d+\)|\s*\(F\d+\)", "", regex=True)
d = d[d.mesh != ""]
MESH = ["Nervous System Diseases", "Mental Disorders", "Neoplasms", "Nutritional and Metabolic Diseases",
        "Endocrine System Diseases", "Immune System Diseases", "Musculoskeletal Diseases", "Cardiovascular Diseases"]
# background: share of distinct publications per class across every gene-disease row
bg = gda.dropna(subset=["Publication_ID"])[["Publication_ID", "MeSH_Disease_Classes"]].copy()
bg["mesh"] = bg.MeSH_Disease_Classes.fillna("").str.split(";")
bg = bg.explode("mesh")
bg["mesh"] = bg.mesh.str.strip().str.replace(r"\s*\(C\d+\)|\s*\(F\d+\)", "", regex=True)
bg_tot = bg.Publication_ID.nunique()
background = {m: bg[bg.mesh == m].Publication_ID.nunique() / bg_tot for m in MESH}
prof = []
for lab in labels:
    sub = d[d.Gene_ID.isin(sets[lab])]
    tot = sub.Publication_ID.nunique()
    row = {"set": lab}
    for m in MESH:
        row[m] = sub[sub.mesh == m].Publication_ID.nunique() / tot if tot else 0
    prof.append(row)
prof = pd.DataFrame(prof)
prof_log2 = prof.copy()
for m in MESH:
    prof_log2[m] = np.log2((prof[m] + 1e-3) / background[m])
pd.DataFrame([background]).to_csv(OUT / "disease_area_background.csv", index=False)
# query-disease rank by distinct publications (website ranking unit); expected to be high by construction
rank_rows = []
for _, mrow in meta.iterrows():
    lab = mrow.label
    sub = gda[gda.Gene_ID.isin(sets[lab])].dropna(subset=["Publication_ID"])
    ranking = sub.groupby("Disease_ID").Publication_ID.nunique().sort_values(ascending=False)
    names = sub.drop_duplicates("Disease_ID").set_index("Disease_ID").Disease_Name
    target = mrow.matched_ids
    pos = list(ranking.index).index(target) + 1 if target in ranking.index else None
    rank_rows.append({"set": lab, "query_disease": mrow.matched_disease, "query_disease_id": target,
                      "rank_by_publications": pos, "diseases_ranked": len(ranking),
                      "top_disease": names[ranking.index[0]]})
ranks = pd.DataFrame(rank_rows)

# ---- 5. cell context (manuscript scoring; seed = starter genes, expanded = the rest) ----
ids, gtab, cells, surface, pairs = cc.load(DATA)
cell_rows = []
for _, mrow in meta.iterrows():
    lab = mrow.label
    seed_syms = CURATED[:1] if lab == "Alzheimer (curated)" else [s for s in mrow.starter_genes.split(";") if s]
    cc.GENES = [id2sym.get(g, g) for g in sets[lab] if id2sym.get(g, g).lower() in ids]
    seed_syms = [s for s in seed_syms if s.lower() in ids and s in cc.GENES]
    r = cc.rank_contexts_multi(ids, gtab, cells, surface, pairs, seed_syms)
    for _, x in r.head(5).iterrows():
        cell_rows.append({"set": lab, "rank": int(x.global_rank), "cell_type": x.Cell_Type, "system": x.System,
                          "score": round(float(x.composite_context_score), 1)})
cell_top = pd.DataFrame(cell_rows)

for name, df in [("sets", meta), ("membership", membership), ("jaccard", jac.reset_index()),
                 ("ev_coverage", ev_cov), ("pathway_summary", pw_sum), ("pathway_top", pw_top),
                 ("disease_area_profile", prof), ("disease_area_log2_vs_background", prof_log2),
                 ("pathway_layers", layers), ("named_pathway_rank", named), ("query_disease_rank", ranks), ("cell_context_top", cell_top)]:
    df.to_csv(OUT / f"{name}.csv", index=False)
pd.set_option("display.width", 250)
print(meta[["label", "matched_disease", "seed_genes", "starter_mirnas", "expanded_genes", "total_genes"]].to_string())
print(ev_cov.round(2).to_string())
print(pw_sum.to_string())
print(pw_top.groupby("set").head(2)[["set", "pathway", "source", "overlap", "q_value"]].to_string())
print(prof_log2.round(2).to_string())
print(layers[["set", "disease_genes", "disease_significant", "disease_top", "mirna_target_genes",
              "mirna_target_significant", "mirna_target_top"]].to_string())
print(named.to_string())
print(ranks.to_string())
print(cell_top.groupby("set").head(2).to_string())
print(jac.round(2).to_string())
