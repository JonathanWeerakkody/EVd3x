"""Pathway enrichment analysis."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd
from scipy.stats import hypergeom

from .common import benjamini_hochberg, clean_set, joined_unique


def pathway_enrichment(
    gene_pathways: pd.DataFrame,
    query_gene_ids: Iterable[str],
    background_gene_ids: Iterable[str] | None = None,
    min_overlap: int = 2,
) -> pd.DataFrame:
    """Run pathway over representation analysis against gene_pathways."""
    query = clean_set(query_gene_ids)
    background = clean_set(background_gene_ids) if background_gene_ids is not None else clean_set(gene_pathways["Gene_ID"])
    query_in_background = query & background
    rows: list[dict[str, object]] = []
    for (source, pathway), group in gene_pathways.groupby(["Pathway_Source", "Pathway_Name"], dropna=False):
        pathway_genes = clean_set(group["Gene_ID"]) & background
        overlap = sorted(pathway_genes & query_in_background)
        if len(overlap) < min_overlap:
            continue
        p_value = float(hypergeom.sf(len(overlap) - 1, len(background), len(pathway_genes), len(query_in_background)))
        rows.append(
            {
                "Pathway_Source": source,
                "Pathway_Name": pathway,
                "Pathway_Category": joined_unique(group.get("Pathway_Category")),
                "Pathway_Description": joined_unique(group.get("Pathway_Description")),
                "background_genes": len(background),
                "query_genes": len(query_in_background),
                "pathway_size": len(pathway_genes),
                "overlap_count": len(overlap),
                "overlap_genes": ";".join(overlap),
                "p_value": p_value,
            }
        )
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    result["q_value"] = benjamini_hochberg(result["p_value"])
    return result.sort_values(["q_value", "p_value", "overlap_count"], ascending=[True, True, False]).reset_index(drop=True)
