"""Hypothesis bridge scoring across target, PPI, and disease evidence."""
from __future__ import annotations

import pandas as pd


def bridge_score(evidence_count: int, source_count: int, ppi_score: float = 0.0, direct_overlap: bool = False) -> float:
    """Transparent bridge score used for hypothesis generation."""
    return evidence_count * 100 + source_count * 25 + float(ppi_score) + (500 if direct_overlap else 0)


def rank_bridge_candidates(target_summary: pd.DataFrame, disease_summary: pd.DataFrame | None = None) -> pd.DataFrame:
    """Rank miRNA target bridge candidates, optionally joined to disease support."""
    if target_summary.empty:
        return pd.DataFrame()
    out = target_summary.copy()
    if disease_summary is not None and not disease_summary.empty and "Gene_ID" in disease_summary.columns:
        out = out.merge(disease_summary, on="Gene_ID", how="left", suffixes=("", "_disease"))
    out["source_count"] = out.get("source_databases", "").astype(str).str.replace(",", ";", regex=False).str.split(";").map(
        lambda values: len({value.strip() for value in values if value.strip()})
    )
    out["bridge_score"] = out.apply(
        lambda row: bridge_score(
            int(row.get("support_count", 0)),
            int(row.get("source_count", 0)),
            float(row.get("max_confidence", 0.0)) * 100,
            bool(row.get("support_count", 0) >= 2),
        ),
        axis=1,
    )
    return out.sort_values("bridge_score", ascending=False).reset_index(drop=True)
