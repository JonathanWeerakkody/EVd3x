"""Cell specificity and cell-context ranking."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .common import clean_set, joined_unique


def cell_rows_for_genes(cell_rows: pd.DataFrame, gene_ids: Iterable[str]) -> pd.DataFrame:
    """Filter cell specificity rows for query genes."""
    ids = clean_set(gene_ids)
    return cell_rows[cell_rows["Gene_ID"].astype(str).isin(ids)].copy()


def zscore_cell_specificity(cell_rows: pd.DataFrame, marker_bonus: float = 0.5) -> pd.DataFrame:
    """Compute per-gene cell-type z scores with an optional marker bonus."""
    if cell_rows.empty:
        return pd.DataFrame()
    df = cell_rows.copy()
    df["Expression_Value"] = pd.to_numeric(df["Expression_Value"], errors="coerce").fillna(0.0)
    stats = df.groupby("Gene_ID")["Expression_Value"].agg(["mean", "std"]).rename(columns={"mean": "gene_mean", "std": "gene_std"})
    df = df.merge(stats, left_on="Gene_ID", right_index=True, how="left")
    df["gene_std"] = df["gene_std"].replace(0, pd.NA).fillna(1.0)
    df["cell_z_score"] = (df["Expression_Value"] - df["gene_mean"]) / df["gene_std"]
    marker = df["Is_Marker"].astype(str).str.lower().isin({"true", "1", "yes"})
    df["cell_context_score"] = df["cell_z_score"] + marker.astype(float) * marker_bonus
    return df


def rank_cell_specificity(cell_rows: pd.DataFrame) -> pd.DataFrame:
    """Rank cell contexts from expression and marker evidence rows."""
    scored = zscore_cell_specificity(cell_rows)
    if scored.empty:
        return pd.DataFrame()
    return (
        scored.groupby(["Cell_Type", "System"], dropna=False)
        .agg(
            mean_expression=("Expression_Value", "mean"),
            max_expression=("Expression_Value", "max"),
            mean_z_score=("cell_z_score", "mean"),
            marker_rows=("Is_Marker", lambda s: s.astype(str).str.lower().isin({"true", "1", "yes"}).sum()),
            evidence_rows=("Gene_ID", "count"),
            sources=("Source", joined_unique),
            cell_context_score=("cell_context_score", "mean"),
        )
        .reset_index()
        .sort_values("cell_context_score", ascending=False)
        .reset_index(drop=True)
    )
