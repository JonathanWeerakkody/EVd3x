"""Reverse workflow helpers for disease, EV evidence, and cell communication."""
from __future__ import annotations

import pandas as pd

from .disease import disease_context
from .ev_evidence import score_ev_evidence
from .ligand_receptor import cell_cell_communication


def reverse_disease(gene_disease: pd.DataFrame, disease_query: str, score_floor: float = 0.3) -> pd.DataFrame:
    """Given a disease, return ranked candidate seed genes."""
    rows = disease_context(gene_disease, disease_query, score_floor=score_floor)
    if rows.empty:
        return pd.DataFrame()
    rows["Score"] = pd.to_numeric(rows["Score"], errors="coerce").fillna(0.0)
    return (
        rows.groupby(["Gene_ID", "Gene_Symbol"], dropna=False)
        .agg(max_score=("Score", "max"), evidence_rows=("Gene_ID", "size"), diseases=("Disease_Name", lambda s: ";".join(sorted(set(s.dropna().astype(str))))))
        .reset_index()
        .sort_values(["max_score", "evidence_rows"], ascending=[False, False])
    )


def reverse_evidence_by_context(ev_evidence: pd.DataFrame, sample_or_method_query: str) -> pd.DataFrame:
    """Given a sample, isolation, or detection term, return molecules with EV support."""
    query = sample_or_method_query.lower().strip()
    mask = (
        ev_evidence["Sample_Type"].astype(str).str.lower().str.contains(query, regex=False)
        | ev_evidence["Isolation_Method"].astype(str).str.lower().str.contains(query, regex=False)
        | ev_evidence["Detection_Method"].astype(str).str.lower().str.contains(query, regex=False)
    )
    return score_ev_evidence(ev_evidence[mask].copy())


def reverse_cell_communication(lr_pairs: pd.DataFrame, cell_specificity_rows: pd.DataFrame, source_cell: str, target_cell: str) -> pd.DataFrame:
    """Given two cell types, return candidate LR signals."""
    return cell_cell_communication(lr_pairs, cell_specificity_rows, source_cell, target_cell)
