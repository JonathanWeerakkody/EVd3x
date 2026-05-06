"""STRING PPI filtering and expansion helpers."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .common import clean_set


def high_confidence_string_edges(string_edges: pd.DataFrame, combined_score_min: int = 700) -> pd.DataFrame:
    """Filter STRING edges to the high confidence subset used in EVd3x."""
    df = string_edges.copy()
    df["combined_score"] = pd.to_numeric(df["combined_score"], errors="coerce").fillna(0).astype(int)
    return df[df["combined_score"] >= combined_score_min].copy()


def ppi_edges_for_proteins(
    string_edges: pd.DataFrame,
    ensp_ids: Iterable[str],
    combined_score_min: int = 700,
) -> pd.DataFrame:
    """Return STRING edges touching one of the query ENSP IDs."""
    ids = clean_set(ensp_ids)
    df = high_confidence_string_edges(string_edges, combined_score_min)
    return df[df["protein1"].astype(str).isin(ids) | df["protein2"].astype(str).isin(ids)].copy()


def expand_ppi_neighbors(edges: pd.DataFrame, seed_ensp_ids: Iterable[str], max_neighbors: int = 50) -> pd.DataFrame:
    """Rank one-hop PPI neighbors by best combined score."""
    seeds = clean_set(seed_ensp_ids)
    if edges.empty:
        return pd.DataFrame()
    df = edges.copy()
    df["neighbor"] = df.apply(lambda row: row["protein2"] if str(row["protein1"]) in seeds else row["protein1"], axis=1)
    df = df[~df["neighbor"].astype(str).isin(seeds)]
    return (
        df.groupby("neighbor", dropna=False)
        .agg(best_combined_score=("combined_score", "max"), edge_count=("neighbor", "size"))
        .reset_index()
        .sort_values(["best_combined_score", "edge_count"], ascending=[False, False])
        .head(max_neighbors)
    )
