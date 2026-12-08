"""Cell-context ranking and curated ligand-receptor candidates (Methods 5.6; Figure 5).

    python cell_context.py DATA_DIR OUTPUT_DIR

DATA_DIR holds a local EVd3x snapshot: genes, gene_annotations, cell_specificity_unified and
ligand_receptor_pairs_review (the curated ligand-to-receptor pairs), as Parquet files.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import zscore

from pathway_enrichment import GENES

SEED = "PSEN1"
SOURCE_CELL = "Oligodendrocytes"


def safe(a, b):
    return a / b if b else 0.0


def load(data: Path):
    genes = pd.read_parquet(data / "genes.parquet", columns=["Gene_ID", "Gene_Symbol"]).dropna()
    ids = {str(s).lower(): i for i, s in zip(genes.Gene_ID, genes.Gene_Symbol)}
    cells = pd.read_parquet(data / "cell_specificity_unified.parquet",
                            columns=["Gene_ID", "Gene_Symbol", "Cell_Type", "System", "Expression_Value", "Is_Marker"])
    ann = pd.read_parquet(data / "gene_annotations.parquet")
    surface = set(ann[(ann.is_secreted == True) | (ann.is_membrane == True)].gene_symbol.astype(str).str.upper())  # noqa: E712
    pairs = pd.read_parquet(data / "ligand_receptor_pairs_review.parquet")
    return ids, genes, cells, surface, pairs


def rank_contexts(ids, genes, cells, surface, pairs) -> pd.DataFrame:
    wanted = {str(ids[g.lower()]) for g in GENES}
    seed = {str(ids[SEED.lower()])}
    expanded = wanted - seed
    df = cells[cells.Gene_ID.astype(str).isin(wanted)].copy()
    df["Expression_Value"] = pd.to_numeric(df.Expression_Value, errors="coerce").fillna(0.0)
    df["Is_Marker"] = pd.to_numeric(df.Is_Marker, errors="coerce").fillna(0.0)
    df["Cell_Type"] = df.Cell_Type.astype(object).fillna("Unknown")
    df["System"] = df.System.astype(object).fillna("Other")
    df["symbol"] = df.Gene_Symbol.astype(str).str.upper()
    z = df.groupby("Gene_ID", observed=True).Expression_Value.transform(lambda x: zscore(x, nan_policy="omit"))
    df["specificity"] = pd.to_numeric(z, errors="coerce").fillna(0.0).clip(0, 3) / 3

    symbols = set(genes[genes.Gene_ID.astype(str).isin(wanted)].Gene_Symbol.astype(str).str.upper())
    ligands = set(pairs.ligand_gene_symbol.astype(str).str.upper()) & symbols

    rows = []
    for (cell, system), g in df.groupby(["Cell_Type", "System"], dropna=False):
        direct = g[g.Gene_ID.astype(str).isin(seed)]
        other = g[g.Gene_ID.astype(str).isin(expanded)]
        positive = lambda t: t[(t.specificity > 0.05) | (t.Is_Marker > 0)].Gene_ID.nunique()
        coverage = safe(positive(direct), len(seed))
        specificity = float(direct.specificity.mean()) if len(direct) else 0.0
        marker = float(direct.Is_Marker.clip(0, 1).mean()) if len(direct) else 0.0
        expanded_support = 0.6 * safe(positive(other), len(expanded)) + 0.4 * (
            float(other.specificity.mean()) if len(other) else 0.0)
        expressed = set(g[g.Expression_Value > 0].symbol) & ligands
        ready = 100 * (0.65 * safe(len(expressed & surface), len(ligands)) + 0.35 * safe(len(expressed), len(ligands)))
        base = 100 * (0.42 * coverage + 0.33 * specificity + 0.13 * marker + 0.12 * expanded_support)
        rows.append({"Cell_Type": cell, "System": system, "context_score": base,
                     "seed_coverage": round(coverage, 4), "seed_specificity": round(specificity, 4),
                     "marker_support": round(marker, 4), "expanded_support": round(expanded_support, 4),
                     "communication_readiness_score": round(ready, 4)})
    out = pd.DataFrame(rows)

    signal = {}
    for system, g in out.groupby(out.System.astype(str).str.strip().replace("", "Other")):
        top = g.sort_values(["context_score", "seed_coverage", "expanded_support"], ascending=False).head(3)
        signal[system] = float(top.context_score.mean())
    ordered = sorted(signal.values(), reverse=True)
    dominant = ordered[0]
    confidence = round(max(0.0, min(1.0, (dominant - ordered[1]) / dominant)), 4) if dominant > 0 else 0.0
    scale = max(0.0, min(1.0, 2 * confidence))
    out["system_relevance_score"] = [100 * safe(signal.get(str(s), 0.0), dominant) for s in out.System]
    out["composite_context_score"] = (0.76 * out.context_score + 0.14 * out.system_relevance_score * scale
                                      + 0.10 * out.communication_readiness_score)
    out = out.sort_values(["composite_context_score", "context_score", "seed_coverage", "seed_specificity",
                           "expanded_support"], ascending=False).reset_index(drop=True)
    out.insert(0, "global_rank", range(1, len(out) + 1))
    return out


def cell_pairs(ids, genes, cells, surface, pairs) -> pd.DataFrame:
    wanted = {str(ids[g.lower()]) for g in GENES}
    symbols = set(genes[genes.Gene_ID.astype(str).isin(wanted)].Gene_Symbol.astype(str).str.upper())
    lr = pairs.assign(ligand=pairs.ligand_gene_symbol.astype(str).str.upper(),
                      receptor=pairs.receptor_gene_symbol.astype(str).str.upper())
    lr = lr[lr.ligand.isin(symbols & surface)][["ligand", "receptor", "references"]]
    expr = cells[["Gene_Symbol", "Cell_Type", "System", "Expression_Value"]].assign(
        symbol=cells.Gene_Symbol.astype(str).str.upper())
    source = expr[expr.Cell_Type == SOURCE_CELL].rename(
        columns={"Cell_Type": "source_cell", "Expression_Value": "ligand_expr"})
    target = expr.rename(columns={"Cell_Type": "target_cell", "System": "target_system",
                                  "Expression_Value": "receptor_expr"})
    out = lr.merge(source[["source_cell", "ligand_expr", "symbol"]], left_on="ligand", right_on="symbol")
    out = out.merge(target[["target_cell", "target_system", "receptor_expr", "symbol"]],
                    left_on="receptor", right_on="symbol", suffixes=("_l", ""))
    logs = lambda s: np.log1p(pd.to_numeric(s, errors="coerce").fillna(0))
    out["score"] = (logs(out.ligand_expr) + logs(out.receptor_expr)) / 2
    return out[["source_cell", "target_cell", "target_system", "ligand", "receptor", "ligand_expr", "receptor_expr",
                "score", "references"]].sort_values(["receptor", "score"], ascending=[True, False])


if __name__ == "__main__":
    data, dest = Path(sys.argv[1]), Path(sys.argv[2])
    loaded = load(data)
    ranking, candidates = rank_contexts(*loaded), cell_pairs(*loaded)
    dest.mkdir(parents=True, exist_ok=True)
    ranking.round(4).to_csv(dest / "cell_context_ranking.csv", index=False)
    candidates.round(4).to_csv(dest / "cell_pair_candidates.csv", index=False)
    print(len(ranking), "contexts;", len(candidates), "candidate rows")
    print(ranking[["global_rank", "Cell_Type", "composite_context_score"]].head(5).to_string(index=False))
