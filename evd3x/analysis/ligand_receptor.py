"""Ligand receptor and cell communication helpers."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from .cell_specificity import zscore_cell_specificity
from .common import clean_set, source_count


def ligand_receptor_matches(lr_pairs: pd.DataFrame, query_symbols: Iterable[str]) -> pd.DataFrame:
    """Return LR pairs where a query symbol appears as ligand or receptor."""
    query = clean_set(query_symbols)
    out = lr_pairs[
        lr_pairs["ligand_gene_symbol"].astype(str).isin(query)
        | lr_pairs["receptor_gene_symbol"].astype(str).isin(query)
    ].copy()
    out["query_role"] = out.apply(lambda row: "ligand" if str(row["ligand_gene_symbol"]) in query else "receptor", axis=1)
    out["source_count"] = out["sources"].map(source_count) if "sources" in out else 0
    return out.sort_values("source_count", ascending=False) if "source_count" in out else out


def cell_cell_communication(
    lr_pairs: pd.DataFrame,
    cell_specificity_rows: pd.DataFrame,
    source_cell: str,
    target_cell: str,
) -> pd.DataFrame:
    """Score candidate ligand receptor pairs between two cell types."""
    scored_cells = zscore_cell_specificity(cell_specificity_rows)
    if scored_cells.empty:
        return pd.DataFrame()
    ligand_scores = scored_cells[scored_cells["Cell_Type"].astype(str).str.lower() == source_cell.lower()][
        ["Gene_Symbol", "cell_context_score"]
    ].rename(columns={"Gene_Symbol": "ligand_gene_symbol", "cell_context_score": "ligand_cell_score"})
    receptor_scores = scored_cells[scored_cells["Cell_Type"].astype(str).str.lower() == target_cell.lower()][
        ["Gene_Symbol", "cell_context_score"]
    ].rename(columns={"Gene_Symbol": "receptor_gene_symbol", "cell_context_score": "receptor_cell_score"})
    out = lr_pairs.merge(ligand_scores, on="ligand_gene_symbol", how="inner").merge(
        receptor_scores, on="receptor_gene_symbol", how="inner"
    )
    if out.empty:
        return out
    out["source_count"] = out["sources"].map(source_count) if "sources" in out else 1
    direction = out.get("is_stimulation", pd.Series(False, index=out.index)).astype(bool).map({True: 1.0, False: 0.5})
    inhibition = out.get("is_inhibition", pd.Series(False, index=out.index)).astype(bool)
    direction = direction.mask(inhibition, -0.5)
    out["communication_score"] = out["ligand_cell_score"] * out["receptor_cell_score"] * out["source_count"] * direction
    return out.sort_values("communication_score", ascending=False).reset_index(drop=True)
