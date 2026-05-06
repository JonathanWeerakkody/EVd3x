"""Compact network construction helpers."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .common import clean_set


def molecule_nodes(molecule_summary: pd.DataFrame, molecule_ids: Iterable[str]) -> pd.DataFrame:
    """Return node records for canonical molecule IDs."""
    ids = clean_set(molecule_ids)
    return molecule_summary[molecule_summary["id"].astype(str).isin(ids)].copy()


def mirna_target_edges(target_rows: pd.DataFrame, min_confidence: float = 0.0) -> pd.DataFrame:
    """Create transparent miRNA to gene edge rows from target evidence."""
    if target_rows.empty:
        return pd.DataFrame()
    df = target_rows.copy()
    df["Confidence_Score"] = pd.to_numeric(df["Confidence_Score"], errors="coerce").fillna(0.0)
    df = df[df["Confidence_Score"] >= min_confidence]
    return df.rename(columns={"miRNA_ID": "source", "Gene_ID": "target", "Confidence_Score": "weight"})[
        ["source", "target", "weight", "Source_Database"]
    ]


def cytoscape_records(nodes: pd.DataFrame, edges: pd.DataFrame) -> dict[str, list[dict[str, object]]]:
    """Format node and edge tables as simple Cytoscape-compatible records."""
    node_records = [{"data": row.dropna().to_dict()} for _, row in nodes.iterrows()]
    edge_records = [{"data": row.dropna().to_dict()} for _, row in edges.iterrows()]
    return {"nodes": node_records, "edges": edge_records}
