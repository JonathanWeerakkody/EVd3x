"""Disease evidence grouping and disease-context helpers."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .common import clean_set, first_nonempty, joined_unique


def summarize_disease_evidence(disease_rows: pd.DataFrame) -> pd.DataFrame:
    """Group disease evidence while keeping source and association breadth visible."""
    if disease_rows.empty:
        return pd.DataFrame()
    df = disease_rows.copy()
    df["disease_group_key"] = df["Disease_ID"].where(df["Disease_ID"].notna(), df["Disease_Name"].astype(str).str.lower())
    molecule_cols = [column for column in ["Gene_ID", "Gene_Symbol", "miRBase_ID", "miRNA_Name"] if column in df.columns]
    rows = []
    for key, group in df.groupby("disease_group_key", dropna=False):
        molecules: set[str] = set()
        for column in molecule_cols:
            molecules.update(clean_set(group[column]))
        score = pd.to_numeric(group.get("Score"), errors="coerce") if "Score" in group else pd.Series(dtype=float)
        rows.append(
            {
                "disease_group_key": key,
                "display_name": first_nonempty(group.get("Disease_Name"), str(key)),
                "row_count": len(group),
                "molecule_count": len(molecules),
                "max_score": score.max() if not score.empty else None,
                "sources": joined_unique(group.get("Source")),
                "association_types": joined_unique(group.get("Association_Type")),
            }
        )
    return pd.DataFrame(rows).sort_values(["max_score", "row_count"], ascending=[False, False]).reset_index(drop=True)


def disease_context(disease_rows: pd.DataFrame, disease_query: str, score_floor: float = 0.3) -> pd.DataFrame:
    """Return evidence rows for one disease ID or name."""
    query = str(disease_query).lower().strip()
    df = disease_rows.copy()
    score = pd.to_numeric(df.get("Score"), errors="coerce") if "Score" in df else pd.Series(1.0, index=df.index)
    mask = df.get("Disease_ID", pd.Series("", index=df.index)).astype(str).str.lower().eq(query) | df.get(
        "Disease_Name", pd.Series("", index=df.index)
    ).astype(str).str.lower().str.contains(query, regex=False)
    return df[mask & (score >= score_floor)].copy()


def collective_disease_analysis(gene_disease: pd.DataFrame, gene_ids: Iterable[str]) -> pd.DataFrame:
    """Summarize disease support for a query gene collection."""
    ids = clean_set(gene_ids)
    rows = gene_disease[gene_disease["Gene_ID"].astype(str).isin(ids)].copy()
    return summarize_disease_evidence(rows)
