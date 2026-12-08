"""Over-representation analysis of the 26-gene PSEN1 case-study set (Methods 5.5; Figures 4 and S9).

Hypergeometric upper tail; background = genes in the integrated pathway table; Benjamini-Hochberg
adjustment across every pathway tested (pathways without overlap have p = 1). Run beside gene_pathways
and genes tables: python pathway_enrichment.py DATA_DIR OUTPUT_DIR
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

GENES = ("PSEN1 APP BACE1 MAPT APOE PSEN2 NOTCH1 NOTCH2 NOTCH3 NOTCH4 CTNNB1 LRRK2 IRS1 HIPK2 KDM5B DCP1A "
         "CBX5 CDK6 CDK8 CRKL CSNK1G1 MAP3K2 AAK1 NFAT5 ORAI2 CMTM4").split()


def enrich(pathways: pd.DataFrame, genes: pd.DataFrame, symbols=GENES):
    """Count each gene once: Ensembl records sharing a symbol (alternate loci) are merged."""
    symbol = dict(zip(genes.Gene_ID, genes.Gene_Symbol.fillna(genes.Gene_ID)))
    pathways = pathways.dropna(subset=["Gene_ID"]).copy()
    pathways["Gene"] = pathways.Gene_ID.map(symbol).fillna(pathways.Gene_ID)
    pathways = pathways.drop_duplicates(["Gene", "Pathway_Name", "Pathway_Source"])
    ids = set(symbols)
    background = set(pathways.Gene)
    M, n = len(background), len(ids & background)
    keys = ["Pathway_Name", "Pathway_Source"]
    size = pathways.groupby(keys, dropna=False).Gene.nunique()
    category = pathways.drop_duplicates(keys).set_index(keys).Pathway_Category.fillna("Uncategorized")
    hits = pathways[pathways.Gene.isin(ids)].groupby(keys, dropna=False).Gene.unique()
    rows = []
    for key, K in size.items():
        overlap = sorted(hits.get(key, []))
        k = len(overlap)
        rows.append((key[0], key[1], category.get(key), int(K), k, ";".join(overlap),
                     float(hypergeom.sf(k - 1, M, K, n)) if k else 1.0))
    out = pd.DataFrame(rows, columns=["pathway", "source", "category", "pathway_size", "overlap_count",
                                      "overlap_genes", "p_value"]).sort_values("p_value", kind="stable")
    m = len(out)
    q = out.p_value.to_numpy() * m / np.arange(1, m + 1)
    out["q_value"] = np.minimum.accumulate(q[::-1])[::-1].clip(max=1)
    # the same overlapping pathways adjusted only among themselves (the web view does this for other queries), for reporting
    hit = out.overlap_count > 0
    q2 = out.p_value[hit].to_numpy() * hit.sum() / np.arange(1, hit.sum() + 1)
    out.loc[hit, "q_value_overlapping_only"] = np.minimum.accumulate(q2[::-1])[::-1].clip(max=1)
    out["significant"] = (out.p_value <= 0.05) & (out.q_value <= 0.10) & hit
    meta = {"genes_listed": len(symbols), "genes_annotated": n, "unannotated": sorted(ids - background),
            "background": M, "pathways_tested": m, "membership_rows": int(pathways.Gene.isin(ids).sum())}
    return out, meta


if __name__ == "__main__":
    data, dest = Path(sys.argv[1]), Path(sys.argv[2])
    out, meta = enrich(pd.read_parquet(data / "gene_pathways.parquet"), pd.read_parquet(data / "genes.parquet"))
    dest.mkdir(parents=True, exist_ok=True)
    hit = out[out.overlap_count > 0]
    hit.to_csv(dest / "pathway_enrichment_26genes.csv", index=False)
    sig = hit[hit.significant]
    tested = out.source.value_counts().to_dict()
    summary = {**meta, "tested_by_source": tested, "overlapping_pathways": len(hit), "significant": len(sig),
               "significant_2plus_genes": int((sig.overlap_count >= 2).sum()),
               "significant_by_source": sig.source.value_counts().to_dict(),
               "significant_if_adjusted_over_overlapping_only": int(((hit.p_value <= 0.05) & (hit.q_value_overlapping_only <= 0.10)).sum())}
    (dest / "summary.json").write_text(json.dumps(summary, indent=1, default=int))
    print(json.dumps(summary, default=int))
