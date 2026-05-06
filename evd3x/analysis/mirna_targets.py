"""miRNA target expansion and support summaries."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .common import clean_set, joined_unique


def targets_for_mirnas(targets: pd.DataFrame, mirna_ids: Iterable[str], min_confidence: float = 0.0) -> pd.DataFrame:
    """Return target rows for query miRNAs."""
    ids = clean_set(mirna_ids)
    df = targets[targets["miRNA_ID"].astype(str).isin(ids)].copy()
    df["Confidence_Score"] = pd.to_numeric(df["Confidence_Score"], errors="coerce").fillna(0.0)
    return df[df["Confidence_Score"] >= min_confidence]


def upstream_mirnas_for_genes(targets: pd.DataFrame, gene_ids: Iterable[str], min_confidence: float = 0.0) -> pd.DataFrame:
    """Return miRNAs that target query genes."""
    ids = clean_set(gene_ids)
    df = targets[targets["Gene_ID"].astype(str).isin(ids)].copy()
    df["Confidence_Score"] = pd.to_numeric(df["Confidence_Score"], errors="coerce").fillna(0.0)
    return df[df["Confidence_Score"] >= min_confidence]


def summarize_target_support(target_rows: pd.DataFrame) -> pd.DataFrame:
    """Summarize target support by target gene while preserving source labels."""
    if target_rows.empty:
        return pd.DataFrame()
    df = target_rows.copy()
    df["Confidence_Score"] = pd.to_numeric(df["Confidence_Score"], errors="coerce").fillna(0.0)
    grouped = (
        df.groupby("Gene_ID", dropna=False)
        .agg(
            support_count=("miRNA_ID", "nunique"),
            mean_confidence=("Confidence_Score", "mean"),
            max_confidence=("Confidence_Score", "max"),
            supporting_mirnas=("miRNA_ID", joined_unique),
            source_databases=("Source_Database", joined_unique),
        )
        .reset_index()
    )
    grouped["target_expansion_score"] = grouped["support_count"] * grouped["mean_confidence"]
    return grouped.sort_values(["support_count", "mean_confidence"], ascending=[False, False]).reset_index(drop=True)


def label_target_evidence(source_databases: object) -> str:
    """Label whether support is experimental, predicted, or mixed."""
    sources = clean_set(str(source_databases).replace(",", ";").split(";"))
    experimental = bool(sources & {"miRTarBase", "TarBase"})
    predicted = "TargetScan" in sources
    if experimental and predicted:
        return "experimental_and_predicted"
    if experimental:
        return "experimental"
    if predicted:
        return "predicted"
    return "unknown"
