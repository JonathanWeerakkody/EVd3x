"""EV cargo evidence filters, joins, and summaries."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .common import clean_set, joined_unique


def ev_evidence_for_molecules(ev_evidence: pd.DataFrame, molecule_ids: Iterable[str]) -> pd.DataFrame:
    """Return EV cargo rows for canonical molecule IDs."""
    ids = clean_set(molecule_ids)
    return ev_evidence[ev_evidence["Molecule_Standard_ID"].astype(str).isin(ids)].copy()


def join_publication_details(ev_rows: pd.DataFrame, publication_details: pd.DataFrame) -> pd.DataFrame:
    """Add publication and EV TRACK metadata to EV evidence rows."""
    left = ev_rows.copy()
    right = publication_details.copy()
    left["PubMed_ID"] = left["PubMed_ID"].astype(str)
    right["PubMed_ID"] = right["PubMed_ID"].astype(str)
    return left.merge(right, on="PubMed_ID", how="left", suffixes=("", "_publication"))


def summarize_ev_evidence(ev_rows: pd.DataFrame) -> pd.DataFrame:
    """Summarize EV cargo evidence by molecule, source, sample, and protocol fields."""
    if ev_rows.empty:
        return pd.DataFrame()
    return (
        ev_rows.groupby(["Molecule_Standard_ID", "Molecule_Type"], dropna=False)
        .agg(
            evidence_rows=("Molecule_Standard_ID", "size"),
            pubmed_ids=("PubMed_ID", joined_unique),
            source_databases=("Source_Database", joined_unique),
            sample_types=("Sample_Type", joined_unique),
            isolation_methods=("Isolation_Method", joined_unique),
            detection_methods=("Detection_Method", joined_unique),
        )
        .reset_index()
        .sort_values("evidence_rows", ascending=False)
    )


def score_ev_evidence(ev_rows: pd.DataFrame) -> pd.DataFrame:
    """Create a transparent EV evidence priority score from row and source breadth."""
    summary = summarize_ev_evidence(ev_rows)
    if summary.empty:
        return summary
    summary["source_count"] = summary["source_databases"].str.replace(",", ";", regex=False).str.split(";").map(
        lambda values: len({value.strip() for value in values if value.strip()})
    )
    summary["pubmed_count"] = summary["pubmed_ids"].str.split(";").map(lambda values: len([value for value in values if value]))
    summary["ev_evidence_score"] = summary["evidence_rows"] + 2 * summary["source_count"] + summary["pubmed_count"].pow(0.5)
    return summary.sort_values("ev_evidence_score", ascending=False).reset_index(drop=True)
