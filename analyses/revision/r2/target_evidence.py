"""Build miRNA_targets_scored with per-pair evidence classes from miRTarBase, DIANA-TarBase and TargetScan, using the
rules of data_sources/03_miRNA_targets/process_advanced_targets.py. TarBase identifiers are matched to the dictionary
spelling and TarBase assay names to the rubric names; the script reports how the result differs from the table in use."""
import sys, pandas as pd, numpy as np
SRC = "/home/evd3x/app/data_sources/03_miRNA_targets/"
DB = "/home/evd3x/app/sample_databases/"
genes = pd.read_csv(DB + "genes.csv"); mirnas = pd.read_csv(DB + "miRNAs.csv")
gid = next(c for c in genes.columns if "Gene_ID" in c); gsym = next(c for c in genes.columns if "Symbol" in c)
valid_g = set(genes[gid].astype(str).str.strip().str.lower())
gmap = pd.Series(genes[gid].values, index=genes[gsym].str.lower()).to_dict()
mid = next(c for c in mirnas.columns if "miRBase_ID" in c or "Accession" in c); mname = next(c for c in mirnas.columns if "Name" in c)
valid_m = set(mirnas[mid].astype(str).str.strip().str.lower())
mmap = {}
for a, n in zip(mirnas[mid], mirnas[mname].astype(str).str.strip().str.lower()):
    mmap[n] = a
    if n.startswith("hsa-"): mmap[n[4:]] = a
mt = pd.read_csv(SRC + "mirtarbase_human.csv"); mt.columns = mt.columns.str.strip()
mt["miRNA_ID"] = mt["miRNA"].str.lower().map(mmap); mt["Gene_ID"] = mt["Target Gene"].str.lower().map(gmap)
mt = mt.dropna(subset=["miRNA_ID", "Gene_ID"])
mt["pmid"] = mt["References (PMID)"].astype("Int64").astype(str)
mtp = mt.groupby(["miRNA_ID", "Gene_ID"]).agg(miRTarBase_Experiments=("Experiments", "//".join),
                                              miRTarBase_PMIDs=("pmid", lambda x: ";".join(sorted(set(x) - {"<NA>"})))).reset_index()
tb = pd.read_csv(SRC + "tarbase_human.tsv", sep="\t", on_bad_lines="warn", low_memory=False,
                 usecols=["mirna_id", "gene_id", "experimental_method", "confidence", "article_pubmed_id"])
tb["miRNA_ID"] = tb["mirna_id"].astype(str).str.strip().str.lower(); tb["Gene_ID"] = tb["gene_id"].astype(str).str.strip().str.lower()
# same assay, different spelling in TarBase: use the rubric's names
tb["experimental_method"] = tb.experimental_method.replace({"Luciferase Reporter Assay": "Luciferase reporter assay",
                                                           "Western Blot": "Western blot", "Microarrays": "Microarray"})
tb = tb[tb.miRNA_ID.isin(valid_m) & tb.Gene_ID.isin(valid_g)]
# restore the dictionary's ID case (the first pipeline kept TarBase IDs lowercased)
canon_m = {str(x).strip().lower(): str(x).strip() for x in mirnas[mid]}
canon_g = {str(x).strip().lower(): str(x).strip() for x in genes[gid]}
tb["miRNA_ID"] = tb.miRNA_ID.map(canon_m); tb["Gene_ID"] = tb.Gene_ID.map(canon_g)
print("tarbase methods", tb.experimental_method.value_counts().head(15).to_dict())
print("tarbase confidence", tb.confidence.astype(str).value_counts().head(8).to_dict())
tbp = tb.groupby(["miRNA_ID", "Gene_ID"]).agg(Tarbase_Experiments=("experimental_method", lambda x: "//".join(x.dropna().unique())),
                                             Tarbase_Confidence=("confidence", "max"),
                                             TarBase_PMIDs=("article_pubmed_id", lambda x: ";".join(sorted(set(x.dropna().astype(str)))[:50]))).reset_index()
del tb
ts = pd.read_csv(SRC + "targetscan_data.txt", sep="\t"); ts.columns = ts.columns.str.strip()
ts["Gene ID"] = ts["Gene ID"].astype(str).str.split(".").str[0]
ts = ts.rename(columns={"miR Family": "miRNA_Name", "Gene Symbol": "Gene_Symbol", "Gene ID": "Gene_ID_raw", "Seed match": "Site_Type", "PCT": "PCT_Score"})
ts["miRNA_ID"] = ts.miRNA_Name.str.lower().map(mmap)
ts["Gene_ID"] = ts.Gene_ID_raw.map(gmap).fillna(ts.Gene_Symbol.str.lower().map(gmap))
tsp = ts.dropna(subset=["miRNA_ID", "Gene_ID"]).drop_duplicates(subset=["miRNA_ID", "Gene_ID"], keep="first")[["miRNA_ID", "Gene_ID", "Site_Type", "PCT_Score"]]
m = mtp.merge(tbp, on=["miRNA_ID", "Gene_ID"], how="left")
new_tb = tbp[~tbp.set_index(["miRNA_ID", "Gene_ID"]).index.isin(m.set_index(["miRNA_ID", "Gene_ID"]).index)]
m = pd.concat([m, new_tb], ignore_index=True).merge(tsp, on=["miRNA_ID", "Gene_ID"], how="left")
new_ts = tsp[~tsp.set_index(["miRNA_ID", "Gene_ID"]).index.isin(m.set_index(["miRNA_ID", "Gene_ID"]).index)]
m = pd.concat([m, new_ts], ignore_index=True)
m = m.fillna({"miRTarBase_Experiments": "", "Tarbase_Experiments": "", "Tarbase_Confidence": 0, "miRTarBase_PMIDs": "", "TarBase_PMIDs": ""})
def score(r):
    s = 0
    ex = set(str(r.miRTarBase_Experiments).split("//")) | set(str(r.Tarbase_Experiments).split("//")); ex.discard("")
    if "Luciferase reporter assay" in ex: s += 4.0
    if "Western blot" in ex or "pSILAC" in ex: s += 2.5
    if "qRT-PCR" in ex or "Microarray" in ex: s += 1.5
    if any(e in ex for e in ["HITS-CLIP", "PAR-CLIP", "CLIP-seq"]): s += 3.0
    if str(r.Tarbase_Confidence).strip() == "1": s += 1.0
    if ex and s == 0: s = 1.0
    if s < 4.0 and pd.notna(r.Site_Type):
        s += {"8mer": 1.2, "7mer-m8": 0.8, "7mer-A1": 0.5}.get(r.Site_Type, 0)
        if pd.notna(r.PCT_Score) and r.PCT_Score >= 0.5: s += 0.8
    return min(s, 10.0)
m["score_rebuilt"] = m.apply(score, axis=1)
mtx = m.miRTarBase_Experiments != ""; tbx = m.Tarbase_Experiments != ""; tsx = m.Site_Type.notna()
m["Evidence_Class"] = np.where(mtx | tbx, "experimental", "predicted only")
srcs = np.where(mtx, "miRTarBase", "")
srcs = np.char.add(srcs.astype(str), np.where(tbx, np.where(mtx, ";TarBase", "TarBase"), ""))
srcs = np.char.add(srcs, np.where(tsx, np.where(mtx | tbx, ";TargetScan", "TargetScan"), ""))
m["Evidence_Sources"] = srcs
m["Assays"] = [";".join(sorted((set(a.split("//")) | set(b.split("//"))) - {""})) for a, b in zip(m.miRTarBase_Experiments, m.Tarbase_Experiments)]
m["PMIDs"] = [";".join(sorted(set((a + ";" + b).split(";")) - {""})) for a, b in zip(m.miRTarBase_PMIDs, m.TarBase_PMIDs)]
m["miRNA_ID"] = m.miRNA_ID.astype(str); m["Gene_ID"] = m.Gene_ID.astype(str)
cur = pd.read_parquet(DB + "miRNA_targets_scored.parquet")
print("columns", list(cur.columns))
print("duplicate keys", int(m.duplicated(["miRNA_ID","Gene_ID"]).sum()))
m["Confidence_Score"] = m.score_rebuilt; m["Source_Database"] = "Scored"
out = m[list(cur.columns)].copy()
for c in out.columns:
    out[c] = out[c].astype(cur[c].dtype)
old = cur[~cur.miRNA_ID.str.islower()]
j = old.merge(out, on=["miRNA_ID","Gene_ID"], how="left", suffixes=("_old",""))
d = j.Confidence_Score - j.Confidence_Score_old
print("old rows", len(cur), "old reachable", len(old), "new rows", len(out), "lost pairs", int(j.Confidence_Score.isna().sum()))
print("reachable pairs with changed score", int((d.abs()>1e-9).sum()), "up", int((d>1e-9).sum()), "down", int((d<-1e-9).sum()))
print(out.Evidence_Class.value_counts().to_dict(), out.Evidence_Sources.value_counts().to_dict())
out.to_parquet("/home/evd3x/r2test/miRNA_targets_scored_casefix.parquet", index=False)
