#!/usr/bin/env python3
"""Standalone EVd3x manuscript analysis helpers.

These functions are compact transparency implementations for the EVd3x paper
repository. They are not the production web app. They operate on pandas
DataFrames exported from the curated Parquet/TSV tables.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import pandas as pd
from scipy.stats import hypergeom


def benjamini_hochberg(p_values: Iterable[float]) -> list[float]:
    """Return Benjamini-Hochberg adjusted q-values in original order."""
    values = [float(p) for p in p_values]
    ranked = sorted(enumerate(values), key=lambda item: item[1])
    m = len(ranked)
    q_values = [1.0] * m
    running_min = 1.0
    for rank, (idx, p_value) in reversed(list(enumerate(ranked, start=1))):
        running_min = min(running_min, p_value * m / rank)
        q_values[idx] = min(running_min, 1.0)
    return q_values


def ev_evidence_for_molecules(ev_evidence: pd.DataFrame, molecule_ids: Iterable[str]) -> pd.DataFrame:
    """Filter EV evidence rows for canonical molecule IDs."""
    ids = {str(x) for x in molecule_ids}
    return ev_evidence[ev_evidence["Molecule_Standard_ID"].astype(str).isin(ids)].copy()


def pathway_enrichment(
    gene_pathways: pd.DataFrame,
    query_gene_ids: Iterable[str],
    background_gene_ids: Iterable[str] | None = None,
    min_overlap: int = 2,
) -> pd.DataFrame:
    """Run pathway over-representation on a gene-pathway membership table.

    Expected columns: Gene_ID, Pathway_Name, Pathway_Source, Pathway_Category.
    """
    query = {str(x) for x in query_gene_ids}
    if background_gene_ids is None:
        background = set(gene_pathways["Gene_ID"].dropna().astype(str))
    else:
        background = {str(x) for x in background_gene_ids}

    n_background = len(background)
    n_query = len(query & background)
    rows = []
    for (source, pathway), group in gene_pathways.groupby(["Pathway_Source", "Pathway_Name"], dropna=False):
        pathway_genes = set(group["Gene_ID"].dropna().astype(str)) & background
        overlap = sorted(pathway_genes & query)
        if len(overlap) < min_overlap:
            continue
        pathway_size = len(pathway_genes)
        p_value = float(hypergeom.sf(len(overlap) - 1, n_background, pathway_size, n_query))
        rows.append(
            {
                "Pathway_Source": source,
                "Pathway_Name": pathway,
                "Pathway_Category": "; ".join(sorted(set(group.get("Pathway_Category", pd.Series(dtype=str)).dropna().astype(str)))) or "NA",
                "background_genes": n_background,
                "query_genes": n_query,
                "pathway_size": pathway_size,
                "overlap_count": len(overlap),
                "overlap_genes": ";".join(overlap),
                "p_value": p_value,
            }
        )
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    result["q_value"] = benjamini_hochberg(result["p_value"])
    return result.sort_values(["q_value", "p_value", "Pathway_Source", "Pathway_Name"]).reset_index(drop=True)


def disease_group_key(row: pd.Series) -> str:
    """Return a stable disease grouping key."""
    disease_id = row.get("Disease_ID")
    if pd.notna(disease_id) and str(disease_id).strip():
        return str(disease_id).strip()
    return str(row.get("Disease_Name", "")).strip().lower()


def summarize_disease_evidence(disease_rows: pd.DataFrame) -> pd.DataFrame:
    """Group disease evidence while preserving source/evidence breadth."""
    if disease_rows.empty:
        return disease_rows.copy()
    df = disease_rows.copy()
    df["disease_group_key"] = df.apply(disease_group_key, axis=1)
    molecule_cols = [c for c in ["Gene_ID", "Gene_Symbol", "miRBase_ID", "miRNA_Name"] if c in df.columns]
    rows = []
    for key, group in df.groupby("disease_group_key", dropna=False):
        molecules = set()
        for col in molecule_cols:
            molecules.update(group[col].dropna().astype(str).tolist())
        rows.append(
            {
                "disease_group_key": key,
                "display_name": group.get("Disease_Name", pd.Series([key])).dropna().astype(str).iloc[0],
                "row_count": len(group),
                "molecule_count": len(molecules),
                "max_score": pd.to_numeric(group.get("Score", pd.Series(dtype=float)), errors="coerce").max(),
                "sources": ";".join(sorted(set(group.get("Source", pd.Series(dtype=str)).dropna().astype(str)))),
                "association_types": ";".join(sorted(set(group.get("Association_Type", pd.Series(dtype=str)).dropna().astype(str)))),
            }
        )
    return pd.DataFrame(rows).sort_values(["max_score", "row_count"], ascending=[False, False]).reset_index(drop=True)


def rank_cell_specificity(cell_rows: pd.DataFrame) -> pd.DataFrame:
    """Rank cell types from marker/expression rows.

    This is a compact scoring implementation for transparency. The hosted app
    includes additional UI-specific grouping and carryover logic.
    """
    if cell_rows.empty:
        return cell_rows.copy()
    df = cell_rows.copy()
    df["Expression_Value"] = pd.to_numeric(df.get("Expression_Value"), errors="coerce").fillna(0)
    df["marker_score"] = df.get("Is_Marker", False).astype(str).str.lower().isin({"true", "1", "yes"}).astype(float)
    grouped = (
        df.groupby(["Cell_Type", "System"], dropna=False)
        .agg(
            mean_expression=("Expression_Value", "mean"),
            max_expression=("Expression_Value", "max"),
            marker_rows=("marker_score", "sum"),
            evidence_rows=("Gene_ID", "count"),
            sources=("Source", lambda s: ";".join(sorted(set(s.dropna().astype(str))))),
        )
        .reset_index()
    )
    grouped["cell_context_score"] = grouped["mean_expression"] + grouped["marker_rows"] + grouped["evidence_rows"].pow(0.5)
    return grouped.sort_values("cell_context_score", ascending=False).reset_index(drop=True)


def ligand_receptor_matches(lr_pairs: pd.DataFrame, query_symbols: Iterable[str]) -> pd.DataFrame:
    """Return ligand-receptor rows where a query gene appears as ligand or receptor."""
    q = {str(x) for x in query_symbols}
    out = lr_pairs[
        lr_pairs["ligand_gene_symbol"].astype(str).isin(q)
        | lr_pairs["receptor_gene_symbol"].astype(str).isin(q)
    ].copy()
    out["query_role"] = out.apply(
        lambda r: "ligand" if str(r["ligand_gene_symbol"]) in q else "receptor",
        axis=1,
    )
    return out


def high_confidence_string_edges(string_edges: pd.DataFrame, combined_score_min: int = 700) -> pd.DataFrame:
    """Filter STRING edges by combined score."""
    df = string_edges.copy()
    df["combined_score"] = pd.to_numeric(df["combined_score"], errors="coerce").fillna(0)
    return df[df["combined_score"] >= combined_score_min].copy()


def bridge_score(evidence_count: int, source_count: int, ppi_score: float = 0.0, direct_overlap: bool = False) -> float:
    """Transparent bridge score used as reporting pseudocode."""
    return evidence_count * 100 + source_count * 25 + float(ppi_score) + (500 if direct_overlap else 0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a lightweight EVd3x analysis helper smoke test.")
    parser.add_argument("--tables-dir", default="data/supplementary_tables", help="Directory containing supplementary TSV exports")
    args = parser.parse_args()
    tables_dir = Path(args.tables_dir)
    disease_path = tables_dir / "Table_S4_disease_association_export.tsv"
    if disease_path.exists():
        disease = pd.read_csv(disease_path, sep="\t", low_memory=False)
        summary = summarize_disease_evidence(disease)
        print(summary.head(10).to_string(index=False))
    else:
        print("No supplementary disease table found; import functions from this module instead.")


if __name__ == "__main__":
    main()
