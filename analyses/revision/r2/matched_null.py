"""Annotation-density-matched null for the case-study gene set (Reviewer 4, major 4).

Each random set replaces every case gene by a random gene from the same annotation-density stratum:
20 quantile bins of disease-literature publications per gene x 5 quantile bins of pathway memberships.
The gene matched to PSEN1 plays the query-gene role in the disease-priority score.
Metrics (gene rows only, same scoring code as the manuscript):
  - rank of the best Alzheimer disease term by the composite disease-priority score (Figure 3 method)
  - share of disease-association rows naming a neurodegenerative disease
  - number of significant pathways and rank of the best Alzheimer-named pathway (Figure 4 method)
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "case_study_scripts"))
import disease_priority as dp
from pathway_enrichment import enrich, GENES as CASE_SYMBOLS

DATA, OUT = HERE / "data", HERE.parent / "source_data" / "matched_null"
OUT.mkdir(parents=True, exist_ok=True)
NEURO = "alzheimer|dementia|parkinson|frontotemporal|pick|amyloid|tau|neurodegenerative|cognitive"
SEED, N_DISEASE, N_PATHWAY = 20261221, int(__import__("os").environ.get("ND", 1000)), int(__import__("os").environ.get("NP", 200))

gda = pd.read_parquet(DATA / "gene_disease_associations.parquet")
pw = pd.read_parquet(DATA / "gene_pathways.parquet")
genes = pd.read_parquet(DATA / "genes.parquet", columns=["Gene_ID", "Gene_Symbol"])
sym2id = dict(zip(genes.Gene_Symbol.str.upper(), genes.Gene_ID))
case_syms = list(CASE_SYMBOLS)
# same Ensembl IDs as random_sets.py / Table S2 (primary identifiers)
CASE_IDS = ["ENSG00000080815", "ENSG00000115977", "ENSG00000094916", "ENSG00000105810", "ENSG00000132964",
            "ENSG00000183723", "ENSG00000099942", "ENSG00000169118", "ENSG00000272886", "ENSG00000064393",
            "ENSG00000169047", "ENSG00000117139", "ENSG00000188906", "ENSG00000169967", "ENSG00000102908",
            "ENSG00000074181", "ENSG00000204301", "ENSG00000160991", "ENSG00000130203", "ENSG00000142192",
            "ENSG00000186318", "ENSG00000168036", "ENSG00000186868", "ENSG00000148400", "ENSG00000134250",
            "ENSG00000143801"]
id2sym = dict(zip(genes.Gene_ID, genes.Gene_Symbol))
PSEN1_ID = "ENSG00000080815"

pubs = gda.dropna(subset=["Publication_ID"]).groupby("Gene_ID").Publication_ID.nunique()
dis_rows = gda.Gene_ID.value_counts()
pw_rows = pw.Gene_ID.value_counts()
universe = sorted((set(dis_rows.index) | set(pw_rows.index) | set(CASE_IDS)) & set(genes.Gene_ID))
dens = pd.DataFrame(index=universe)
dens["pubs"] = pubs.reindex(universe).fillna(0)
dens["pw"] = pw_rows.reindex(universe).fillna(0)


def qbin(s, n):
    """0 for genes without records, otherwise 1..n quantile bins of the positive values."""
    out = pd.Series(0, index=s.index)
    pos = s[s > 0]
    out[pos.index] = pd.qcut(pos.rank(method="first"), n, labels=False) + 1
    return out


dens["pub_bin"] = qbin(dens.pubs, 20)
dens["pw_bin"] = qbin(dens.pw, 5)
case = list(CASE_IDS)
missing = []
pool = dens.drop(index=case)
strata = {k: v.index.to_numpy() for k, v in pool.groupby(["pub_bin", "pw_bin"])}


def stratum(g):
    k = (dens.at[g, "pub_bin"], dens.at[g, "pw_bin"])
    return strata[k]


def disease_metrics(ids, query_id):
    rows = gda[gda.Gene_ID.isin(ids)].copy()
    rows = rows.fillna("")
    rows["evidence_entity_type"] = "gene"; rows["miRNA_Name"] = ""
    sym_q = id2sym.get(query_id, query_id)
    old = dp.QUERY_GENE; dp.QUERY_GENE = sym_q.upper()
    try:
        ranked = dp.rank_diseases(rows.astype(str))
    finally:
        dp.QUERY_GENE = old
    ad = ranked[ranked.disease_name.str.contains("alzheimer", case=False)]
    neuro_share = rows.Disease_Name.str.contains(NEURO, case=False, regex=True).mean()
    return (int(ad["rank"].min()) if len(ad) else np.nan), float(neuro_share), len(ranked)


def pathway_metrics(ids):
    syms = sorted({id2sym.get(g, g) for g in ids})
    res, _ = enrich(pw, genes, syms)
    sig = res[res.significant].reset_index(drop=True)
    hit = sig[sig.pathway.str.contains("alzheimer", case=False)]
    return len(sig), (int(hit.index[0]) + 1 if len(hit) else np.nan)


obs_rank, obs_neuro, obs_n = disease_metrics(case, PSEN1_ID)
obs_sig, obs_pwrank = pathway_metrics(case)
rng = np.random.default_rng(SEED)
rows = []
for it in range(N_DISEASE):
    pick = {g: rng.choice(stratum(g)) for g in case}
    ids = list(dict.fromkeys(pick.values()))
    r, nshare, nd = disease_metrics(ids, pick[PSEN1_ID])
    rec = {"iteration": it, "ad_rank": r, "neuro_share": nshare, "disease_terms": nd,
           "genes": ";".join(id2sym.get(g, g) for g in ids)}
    if it < N_PATHWAY:
        rec["significant_pathways"], rec["ad_pathway_rank"] = pathway_metrics(ids)
    rows.append(rec)
null = pd.DataFrame(rows)
null.to_csv(OUT / "matched_null_sets.csv", index=False)
pp = null.dropna(subset=["significant_pathways"])
summary = {
    "case_genes_matched": len(case), "case_genes_without_both_annotations": missing,
    "strata": "no records, or 20 quantiles of disease-literature publications x no records, or 5 quantiles of pathway memberships",
    "iterations_disease": N_DISEASE, "iterations_pathway": N_PATHWAY,
    "case_median_pubs": float(dens.loc[case, "pubs"].median()),
    "null_median_pubs_of_sampled_genes": None,
    "observed": {"alzheimer_disease_rank": obs_rank, "neurodegenerative_row_share": round(obs_neuro, 4),
                 "significant_pathways": obs_sig, "alzheimer_pathway_rank": obs_pwrank},
    "null": {
        "sets_with_alzheimer_term_in_top10": float((null.ad_rank <= 10).mean()),
        "sets_with_alzheimer_rank_at_or_above_observed": float((null.ad_rank <= obs_rank).mean()),
        "alzheimer_rank_median": float(null.ad_rank.median()),
        "neuro_share_median": round(float(null.neuro_share.median()), 4),
        "neuro_share_95th": round(float(null.neuro_share.quantile(0.95)), 4),
        "sets_with_neuro_share_at_or_above_observed": float((null.neuro_share >= obs_neuro).mean()),
        "significant_pathways_median": float(pp.significant_pathways.median()),
        "sets_with_significant_pathways_at_or_above_observed": float((pp.significant_pathways >= obs_sig).mean()),
        "sets_with_any_significant_alzheimer_pathway": float(pp.ad_pathway_rank.notna().mean()),
    },
}
sampled = [g for s in null.genes for g in s.split(";")]
summary["null_median_pubs_of_sampled_genes"] = float(dens.pubs.reindex([sym2id.get(s.upper()) for s in sampled]).median())
(OUT / "matched_null_summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps(summary, indent=1))
